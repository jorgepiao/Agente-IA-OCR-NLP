from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.services.ocr_pipeline import OcrPipelineResult
from src.validators.image_validator import ImageInfo


HARNESS = Path(__file__).parent / "support" / "app_flow_harness.py"


def _run_scenario(
    monkeypatch: pytest.MonkeyPatch,
    scenario: str,
) -> AppTest:
    monkeypatch.setenv("OCR_APP_TEST_SCENARIO", scenario)
    app_test = AppTest.from_file(str(HARNESS), default_timeout=30).run()
    assert not app_test.exception
    return app_test


def _button(app_test: AppTest, label: str):
    return next(button for button in app_test.button if button.label == label)


def _messages(elements) -> list[str]:
    return [element.value for element in elements]


def test_flujo_exitoso_muestra_codigo_y_permite_limpiar(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    app_test = _run_scenario(monkeypatch, "success")

    assert "Imagen lista para procesar." in _messages(app_test.success)
    assert not app_test.code

    app_test = _button(app_test, "Extraer texto").click().run()

    assert not app_test.exception
    assert "Extracción completada." in _messages(app_test.success)
    assert len(app_test.code) == 1
    assert app_test.code[0].value == "Hola mundo desde OCR."

    app_test = _button(app_test, "Limpiar").click().run()

    assert not app_test.exception
    assert not app_test.code
    assert "Carga una imagen para comenzar." in _messages(app_test.info)


def test_resultado_vacio_muestra_informacion_sin_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    app_test = _run_scenario(monkeypatch, "empty")

    app_test = _button(app_test, "Extraer texto").click().run()

    assert not app_test.exception
    assert "No se detectó texto en la imagen." in _messages(app_test.info)
    assert not app_test.code
    assert not app_test.error


def test_error_de_validacion_se_muestra_y_se_limpia(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    app_test = _run_scenario(monkeypatch, "invalid")

    assert any("dañada" in message for message in _messages(app_test.error))
    assert not app_test.code

    app_test = _button(app_test, "Limpiar").click().run()

    assert not app_test.exception
    assert not app_test.error
    assert "Carga una imagen para comenzar." in _messages(app_test.info)


def test_error_ocr_se_muestra_y_se_limpia(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    app_test = _run_scenario(monkeypatch, "ocr_error")

    app_test = _button(app_test, "Extraer texto").click().run()

    assert not app_test.exception
    assert "Tesseract no pudo reconocer el texto." in _messages(app_test.error)
    assert not app_test.code

    app_test = _button(app_test, "Limpiar").click().run()

    assert not app_test.exception
    assert not app_test.error
    assert "Carga una imagen para comenzar." in _messages(app_test.info)


def test_error_inesperado_se_muestra_sin_traza(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    app_test = _run_scenario(monkeypatch, "unexpected_error")

    app_test = _button(app_test, "Extraer texto").click().run()

    assert not app_test.exception
    assert any(
        "error inesperado" in message.lower()
        for message in _messages(app_test.error)
    )
    assert not app_test.code


def test_tesseract_no_disponible_deshabilita_extraccion(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    app_test = _run_scenario(monkeypatch, "unavailable")

    assert any(
        "Tesseract no está instalado" in message
        for message in _messages(app_test.error)
    )
    assert "Imagen lista para procesar." not in _messages(app_test.success)
    assert _button(app_test, "Extraer texto").disabled


def test_cambio_de_imagen_descarta_resultado_anterior(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    app_test = _run_scenario(monkeypatch, "success")
    app_test.session_state["ocr_result"] = OcrPipelineResult(
        text="texto viejo",
        image_info=ImageInfo(
            format="PNG",
            width=120,
            height=80,
            size_bytes=100,
        ),
    )
    app_test.session_state["ocr_source"] = ("otra.png", 1, "otro-id")

    app_test = app_test.run()

    assert not app_test.exception
    assert not app_test.code
    assert "ocr_result" not in app_test.session_state
    assert "texto viejo" not in _messages(app_test.info)

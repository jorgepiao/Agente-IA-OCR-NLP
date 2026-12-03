import numpy as np
import pytest
import pytesseract
from PIL import Image, ImageDraw, ImageFont

from src.core.config import OcrConfig
from src.services.ocr_service import OcrErrorCode, OcrService, OcrServiceError


def grayscale_image() -> np.ndarray:
    return np.full((20, 30), 255, dtype=np.uint8)


def bgr_image() -> np.ndarray:
    return np.full((20, 30, 3), 255, dtype=np.uint8)


def test_ocr_correcto(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        pytesseract,
        "image_to_string",
        lambda image, lang=None, config="", timeout=0: "texto reconocido",
    )

    result = OcrService().extract_text(grayscale_image())

    assert result == "texto reconocido"


def test_idioma_predeterminado_espanol(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict[str, object] = {}

    def fake(image, lang=None, config="", timeout=0):
        captured["lang"] = lang
        return "ok"

    monkeypatch.setattr(pytesseract, "image_to_string", fake)

    OcrService().extract_text(grayscale_image())

    assert captured["lang"] == "spa"


def test_idioma_configurable_y_parametros(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict[str, object] = {}

    def fake(image, lang=None, config="", timeout=0):
        captured.update(lang=lang, config=config, timeout=timeout)
        return "ok"

    monkeypatch.setattr(pytesseract, "image_to_string", fake)
    service = OcrService(
        OcrConfig(lang="eng", tesseract_config="--psm 6", timeout_seconds=5)
    )

    service.extract_text(bgr_image())

    assert captured == {"lang": "eng", "config": "--psm 6", "timeout": 5}


def test_acepta_bgr_y_escala_de_grises(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[np.ndarray] = []

    def fake(image, lang=None, config="", timeout=0):
        calls.append(image)
        return "ok"

    monkeypatch.setattr(pytesseract, "image_to_string", fake)
    service = OcrService()

    service.extract_text(grayscale_image())
    service.extract_text(bgr_image())

    assert len(calls) == 2


def test_texto_vacio(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        pytesseract,
        "image_to_string",
        lambda image, lang=None, config="", timeout=0: "",
    )

    result = OcrService().extract_text(grayscale_image())

    assert result == ""


def test_error_de_tesseract(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake(image, lang=None, config="", timeout=0):
        raise pytesseract.TesseractError(1, "error interno")

    monkeypatch.setattr(pytesseract, "image_to_string", fake)

    with pytest.raises(OcrServiceError) as excinfo:
        OcrService().extract_text(grayscale_image())

    assert excinfo.value.code is OcrErrorCode.RECOGNITION_FAILED


def test_idioma_no_disponible_durante_reconocimiento(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fake(image, lang=None, config="", timeout=0):
        raise pytesseract.TesseractError(1, "Failed loading language 'spa'")

    monkeypatch.setattr(pytesseract, "image_to_string", fake)

    with pytest.raises(OcrServiceError) as excinfo:
        OcrService().extract_text(grayscale_image())

    assert excinfo.value.code is OcrErrorCode.LANGUAGE_NOT_AVAILABLE


def test_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake(image, lang=None, config="", timeout=0):
        raise RuntimeError("Tesseract process timeout")

    monkeypatch.setattr(pytesseract, "image_to_string", fake)

    with pytest.raises(OcrServiceError) as excinfo:
        OcrService().extract_text(grayscale_image())

    assert excinfo.value.code is OcrErrorCode.TIMEOUT


def test_tesseract_no_encontrado_durante_reconocimiento(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fake(image, lang=None, config="", timeout=0):
        raise pytesseract.TesseractNotFoundError()

    monkeypatch.setattr(pytesseract, "image_to_string", fake)

    with pytest.raises(OcrServiceError) as excinfo:
        OcrService().extract_text(grayscale_image())

    assert excinfo.value.code is OcrErrorCode.TESSERACT_NOT_FOUND


@pytest.mark.parametrize(
    "image",
    [
        np.zeros(10, dtype=np.uint8),
        np.zeros((10, 10, 4), dtype=np.uint8),
        np.zeros((10, 10), dtype=np.float32),
        np.zeros((0, 0), dtype=np.uint8),
    ],
)
def test_imagen_invalida(
    monkeypatch: pytest.MonkeyPatch, image: np.ndarray
) -> None:
    def fake(image, lang=None, config="", timeout=0):
        raise AssertionError("No se debe llamar a Tesseract con una imagen inválida")

    monkeypatch.setattr(pytesseract, "image_to_string", fake)

    with pytest.raises(OcrServiceError) as excinfo:
        OcrService().extract_text(image)

    assert excinfo.value.code is OcrErrorCode.INVALID_IMAGE


def test_tipo_de_imagen_invalido() -> None:
    with pytest.raises(TypeError):
        OcrService().extract_text("no es un arreglo")  # type: ignore[arg-type]


def test_check_availability_correcto(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(pytesseract, "get_tesseract_version", lambda: "5.0.0")
    monkeypatch.setattr(
        pytesseract, "get_languages", lambda config="": ["eng", "spa"]
    )

    OcrService().check_availability()


def test_check_availability_tesseract_no_instalado(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fake_version():
        raise pytesseract.TesseractNotFoundError()

    monkeypatch.setattr(pytesseract, "get_tesseract_version", fake_version)

    with pytest.raises(OcrServiceError) as excinfo:
        OcrService().check_availability()

    assert excinfo.value.code is OcrErrorCode.TESSERACT_NOT_FOUND


def test_check_availability_idioma_no_instalado(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(pytesseract, "get_tesseract_version", lambda: "5.0.0")
    monkeypatch.setattr(pytesseract, "get_languages", lambda config="": ["eng"])

    with pytest.raises(OcrServiceError) as excinfo:
        OcrService().check_availability()

    assert excinfo.value.code is OcrErrorCode.LANGUAGE_NOT_AVAILABLE


def test_configura_ruta_opcional_del_ejecutable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(pytesseract.pytesseract, "tesseract_cmd", "tesseract")
    custom_path = r"C:\ruta\personalizada\tesseract.exe"

    service = OcrService(OcrConfig(tesseract_cmd=custom_path))

    assert service.config.tesseract_cmd == custom_path
    assert pytesseract.pytesseract.tesseract_cmd == custom_path


def _tesseract_available() -> bool:
    try:
        pytesseract.get_tesseract_version()
        return "spa" in pytesseract.get_languages(config="")
    except Exception:
        return False


@pytest.mark.skipif(
    not _tesseract_available(),
    reason="Tesseract o el idioma spa no están disponibles",
)
def test_integracion_ocr_espanol() -> None:
    image = Image.new("L", (800, 200), 255)
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype("arial.ttf", 60)
    except OSError:
        font = ImageFont.load_default()
    draw.text((30, 50), "Hola mundo", fill=0, font=font)

    service = OcrService()
    service.check_availability()

    text = service.extract_text(np.array(image))

    assert "hola" in text.lower()

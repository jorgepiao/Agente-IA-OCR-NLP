import io

import pytest
from PIL import Image

from src.core.config import ImageLimits
from src.services.ocr_pipeline import run_ocr_pipeline
from src.services.ocr_service import OcrErrorCode, OcrServiceError
from src.validators.image_validator import (
    ImageValidationError,
    ValidationErrorCode,
)


def make_image_bytes(
    image_format: str = "PNG",
    size: tuple[int, int] = (120, 80),
    color: tuple[int, int, int] = (255, 0, 0),
) -> bytes:
    image = Image.new("RGB", size, color)
    buffer = io.BytesIO()
    image.save(buffer, format=image_format)
    return buffer.getvalue()


class FakeOcrService:
    def __init__(
        self,
        text: str = "texto reconocido",
        error: Exception | None = None,
    ) -> None:
        self.text = text
        self.error = error
        self.calls = 0
        self.received = None

    def extract_text(self, image):
        self.calls += 1
        self.received = image
        if self.error is not None:
            raise self.error
        return self.text


def test_pipeline_png() -> None:
    data = make_image_bytes("PNG", color=(255, 0, 0))
    service = FakeOcrService("texto reconocido")

    result = run_ocr_pipeline(data, "documento.png", service=service)

    assert result.text == "texto reconocido"
    assert result.image_info.format == "PNG"
    assert result.image_info.width == 120
    assert result.image_info.height == 80
    assert result.image_info.size_bytes == len(data)
    assert service.received.shape == (80, 120, 3)
    assert tuple(service.received[0, 0]) == (0, 0, 255)


def test_pipeline_jpeg() -> None:
    data = make_image_bytes("JPEG", size=(64, 48))
    service = FakeOcrService("otro texto")

    result = run_ocr_pipeline(data, "fotografia.jpg", service=service)

    assert result.text == "otro texto"
    assert result.image_info.format == "JPEG"
    assert result.image_info.width == 64
    assert result.image_info.height == 48
    assert service.received.shape == (48, 64, 3)


def test_pipeline_texto_vacio() -> None:
    service = FakeOcrService("")

    result = run_ocr_pipeline(
        make_image_bytes("PNG"),
        "vacia.png",
        service=service,
    )

    assert result.text == ""


def test_pipeline_archivo_vacio_no_llama_al_ocr() -> None:
    service = FakeOcrService()

    with pytest.raises(ImageValidationError) as excinfo:
        run_ocr_pipeline(b"", "vacia.png", service=service)

    assert excinfo.value.code is ValidationErrorCode.EMPTY_FILE
    assert service.calls == 0


def test_pipeline_archivo_corrupto_no_llama_al_ocr() -> None:
    data = make_image_bytes("PNG")
    service = FakeOcrService()

    with pytest.raises(ImageValidationError) as excinfo:
        run_ocr_pipeline(data[: len(data) // 2], "danada.png", service=service)

    assert excinfo.value.code is ValidationErrorCode.CORRUPT_IMAGE
    assert service.calls == 0


def test_pipeline_reenvia_limites() -> None:
    service = FakeOcrService()

    with pytest.raises(ImageValidationError) as excinfo:
        run_ocr_pipeline(
            make_image_bytes("PNG"),
            "documento.png",
            service=service,
            limits=ImageLimits(max_file_size_bytes=10),
        )

    assert excinfo.value.code is ValidationErrorCode.FILE_TOO_LARGE
    assert service.calls == 0


def test_pipeline_propaga_error_ocr() -> None:
    error = OcrServiceError(
        OcrErrorCode.RECOGNITION_FAILED,
        "Tesseract no pudo reconocer el texto.",
    )
    service = FakeOcrService(error=error)

    with pytest.raises(OcrServiceError) as excinfo:
        run_ocr_pipeline(
            make_image_bytes("PNG"),
            "documento.png",
            service=service,
        )

    assert excinfo.value.code is OcrErrorCode.RECOGNITION_FAILED
    assert service.calls == 1


def test_pipeline_valida_antes_de_decodificar(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_decode(data):
        raise AssertionError("No se debe decodificar una imagen inválida")

    monkeypatch.setattr("src.services.ocr_pipeline.decode_image", fake_decode)
    service = FakeOcrService()

    with pytest.raises(ImageValidationError):
        run_ocr_pipeline(b"esto no es una imagen", "invalida.png", service=service)

    assert service.calls == 0

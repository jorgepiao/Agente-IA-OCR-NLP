from __future__ import annotations

import io
import os

from PIL import Image

import app
from src.services.ocr_service import OcrErrorCode, OcrServiceError


SCENARIO = os.environ.get("OCR_APP_TEST_SCENARIO", "success")
UPLOADER_KEY = "image_uploader_0"


def _make_png() -> bytes:
    image = Image.new("RGB", (120, 80), (255, 255, 255))
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


class FakeUploadedFile:
    def __init__(self, name: str, data: bytes, file_id: str = "file-1") -> None:
        self.name = name
        self.file_id = file_id
        self._data = data

    def getvalue(self) -> bytes:
        return self._data


class FakeOcrService:
    def extract_text(self, image) -> str:
        if SCENARIO == "ocr_error":
            raise OcrServiceError(
                OcrErrorCode.RECOGNITION_FAILED,
                "Tesseract no pudo reconocer el texto.",
            )
        if SCENARIO == "unexpected_error":
            raise RuntimeError("fallo inesperado")
        if SCENARIO == "empty":
            return ""
        return "Hola mundo desde OCR."


def fake_file_uploader(label, type=None, help=None, key=None, **kwargs):
    if key != UPLOADER_KEY:
        return None
    if SCENARIO == "invalid":
        return FakeUploadedFile("invalida.png", b"esto no es una imagen")
    return FakeUploadedFile("documento.png", _make_png())


def fake_availability() -> tuple[bool, str]:
    if SCENARIO == "unavailable":
        return False, "Tesseract no está instalado o no está disponible."
    return True, ""


app.st.file_uploader = fake_file_uploader
app.st.image = lambda *args, **kwargs: None
app._get_ocr_availability = fake_availability
app._get_ocr_service = lambda: FakeOcrService()

app.main()

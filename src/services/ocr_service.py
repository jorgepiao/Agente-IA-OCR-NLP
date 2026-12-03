from __future__ import annotations

from enum import Enum

import numpy as np
import pytesseract
from numpy.typing import NDArray

from src.core.config import DEFAULT_OCR_CONFIG, OcrConfig


class OcrErrorCode(str, Enum):
    TESSERACT_NOT_FOUND = "tesseract_not_found"
    LANGUAGE_NOT_AVAILABLE = "language_not_available"
    INVALID_IMAGE = "invalid_image"
    RECOGNITION_FAILED = "recognition_failed"
    TIMEOUT = "timeout"


class OcrServiceError(Exception):
    def __init__(self, code: OcrErrorCode, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def _split_languages(lang: str) -> list[str]:
    return [part.strip() for part in lang.split("+") if part.strip()]


def _is_valid_image(image: object) -> bool:
    if not isinstance(image, np.ndarray):
        return False
    if image.dtype != np.uint8 or image.size == 0:
        return False
    if image.ndim == 2:
        return True
    return image.ndim == 3 and image.shape[2] == 3


class OcrService:
    """Servicio de reconocimiento de texto basado en PyTesseract.

    Acepta imágenes en escala de grises, binarizadas (2D) o en color BGR
    (3 canales). No depende del procesador de imágenes ni de Streamlit.

    Si ``config.tesseract_cmd`` está definido, se aplica a la configuración
    global de PyTesseract para localizar el ejecutable.
    """

    def __init__(self, config: OcrConfig = DEFAULT_OCR_CONFIG) -> None:
        self.config = config
        if config.tesseract_cmd is not None:
            pytesseract.pytesseract.tesseract_cmd = config.tesseract_cmd

    def check_availability(self) -> None:
        """Comprueba que Tesseract y los idiomas solicitados estén disponibles.

        Raises:
            OcrServiceError: ``TESSERACT_NOT_FOUND`` si el ejecutable no está
                disponible o ``LANGUAGE_NOT_AVAILABLE`` si falta algún idioma.
        """

        try:
            pytesseract.get_tesseract_version()
        except OSError as exc:
            raise OcrServiceError(
                OcrErrorCode.TESSERACT_NOT_FOUND,
                "Tesseract no está instalado o no se encontró el ejecutable.",
            ) from exc

        try:
            available_languages = set(pytesseract.get_languages(config=""))
        except OSError as exc:
            raise OcrServiceError(
                OcrErrorCode.TESSERACT_NOT_FOUND,
                "Tesseract no está instalado o no se encontró el ejecutable.",
            ) from exc

        missing = [
            language
            for language in _split_languages(self.config.lang)
            if language not in available_languages
        ]

        if missing:
            raise OcrServiceError(
                OcrErrorCode.LANGUAGE_NOT_AVAILABLE,
                "El idioma de OCR no está instalado en Tesseract: "
                f"{', '.join(missing)}.",
            )

    def extract_text(self, image: NDArray[np.uint8]) -> str:
        """Reconoce el texto de una imagen con el idioma configurado.

        Args:
            image: Arreglo ``uint8`` 2D (gris o binario) o 3D BGR
                ``(alto, ancho, 3)``.

        Returns:
            Texto reconocido tal cual lo devuelve Tesseract. Puede ser una
            cadena vacía si no se detecta texto.

        Raises:
            TypeError: Si ``image`` no es un arreglo de NumPy.
            OcrServiceError: ``INVALID_IMAGE`` si el arreglo no es compatible;
                ``TESSERACT_NOT_FOUND`` si falta el ejecutable;
                ``LANGUAGE_NOT_AVAILABLE`` si falta el idioma;
                ``TIMEOUT`` si se supera el tiempo máximo;
                ``RECOGNITION_FAILED`` ante otros errores de Tesseract.
        """

        if not isinstance(image, np.ndarray):
            raise TypeError("image debe ser un arreglo de NumPy.")

        if not _is_valid_image(image):
            raise OcrServiceError(
                OcrErrorCode.INVALID_IMAGE,
                "La imagen no es compatible. Se esperaba un arreglo uint8 en "
                "escala de grises o BGR de 3 canales.",
            )

        try:
            text = pytesseract.image_to_string(
                image,
                lang=self.config.lang,
                config=self.config.tesseract_config,
                timeout=self.config.timeout_seconds,
            )
        except pytesseract.TesseractNotFoundError as exc:
            raise OcrServiceError(
                OcrErrorCode.TESSERACT_NOT_FOUND,
                "Tesseract no está instalado o no se encontró el ejecutable.",
            ) from exc
        except pytesseract.TesseractError as exc:
            message = str(exc).lower()
            if "failed loading language" in message or "couldn't load any languages" in message:
                raise OcrServiceError(
                    OcrErrorCode.LANGUAGE_NOT_AVAILABLE,
                    "El idioma de OCR no está instalado en Tesseract: "
                    f"{self.config.lang}.",
                ) from exc
            raise OcrServiceError(
                OcrErrorCode.RECOGNITION_FAILED,
                "Tesseract no pudo reconocer el texto de la imagen.",
            ) from exc
        except RuntimeError as exc:
            if "timeout" in str(exc).lower():
                raise OcrServiceError(
                    OcrErrorCode.TIMEOUT,
                    "El reconocimiento OCR superó el tiempo máximo de "
                    f"{self.config.timeout_seconds:g} segundos.",
                ) from exc
            raise OcrServiceError(
                OcrErrorCode.RECOGNITION_FAILED,
                "Tesseract no pudo reconocer el texto de la imagen.",
            ) from exc

        return text

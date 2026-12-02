from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from io import BytesIO

from PIL import Image, UnidentifiedImageError

from src.core.config import DEFAULT_IMAGE_LIMITS, ImageLimits


class ValidationErrorCode(str, Enum):
    EMPTY_FILE = "empty_file"
    FILE_TOO_LARGE = "file_too_large"
    UNSUPPORTED_FORMAT = "unsupported_format"
    CORRUPT_IMAGE = "corrupt_image"
    DIMENSIONS_TOO_LARGE = "dimensions_too_large"


class ImageValidationError(Exception):
    def __init__(self, code: ValidationErrorCode, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class ImageInfo:
    format: str
    width: int
    height: int
    size_bytes: int


_OPEN_ERRORS = (UnidentifiedImageError, OSError, SyntaxError, ValueError)


def _format_megabytes(value: int) -> str:
    return f"{value / (1024 * 1024):g} MB"


def _read_header(data: bytes) -> tuple[str, int, int]:
    try:
        with Image.open(BytesIO(data)) as image:
            return image.format or "", image.width, image.height
    except Image.DecompressionBombError as exc:
        raise ImageValidationError(
            ValidationErrorCode.DIMENSIONS_TOO_LARGE,
            "La imagen supera el límite de píxeles permitido.",
        ) from exc
    except _OPEN_ERRORS as exc:
        raise ImageValidationError(
            ValidationErrorCode.CORRUPT_IMAGE,
            "La imagen está dañada o no se puede leer.",
        ) from exc


def _verify_decodable(data: bytes) -> None:
    try:
        with Image.open(BytesIO(data)) as image:
            image.verify()
        with Image.open(BytesIO(data)) as image:
            image.load()
    except Image.DecompressionBombError as exc:
        raise ImageValidationError(
            ValidationErrorCode.DIMENSIONS_TOO_LARGE,
            "La imagen supera el límite de píxeles permitido.",
        ) from exc
    except _OPEN_ERRORS as exc:
        raise ImageValidationError(
            ValidationErrorCode.CORRUPT_IMAGE,
            "La imagen está dañada o no se puede leer.",
        ) from exc


def validate_image(
    data: bytes,
    filename: str | None = None,
    *,
    limits: ImageLimits = DEFAULT_IMAGE_LIMITS,
) -> ImageInfo:
    """Valida una imagen y devuelve sus metadatos reales.

    El formato se determina por el contenido, no por la extensión del nombre.
    ``filename`` se acepta para trazabilidad y mensajes futuros, pero no
    determina si el archivo es válido.
    """

    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise TypeError("data debe ser de tipo bytes.")

    raw = bytes(data)

    if not raw:
        raise ImageValidationError(
            ValidationErrorCode.EMPTY_FILE,
            "El archivo está vacío.",
        )

    if len(raw) > limits.max_file_size_bytes:
        raise ImageValidationError(
            ValidationErrorCode.FILE_TOO_LARGE,
            "El archivo supera el tamaño máximo permitido de "
            f"{_format_megabytes(limits.max_file_size_bytes)}.",
        )

    image_format, width, height = _read_header(raw)

    if image_format not in limits.allowed_formats:
        raise ImageValidationError(
            ValidationErrorCode.UNSUPPORTED_FORMAT,
            "Formato no permitido. Use PNG, JPG o JPEG.",
        )

    if (
        width > limits.max_width
        or height > limits.max_height
        or width * height > limits.max_pixels
    ):
        raise ImageValidationError(
            ValidationErrorCode.DIMENSIONS_TOO_LARGE,
            f"La imagen mide {width}×{height} px y supera el máximo permitido "
            f"({limits.max_width}×{limits.max_height} px, "
            f"{limits.max_pixels / 1_000_000:g} MP).",
        )

    _verify_decodable(raw)

    return ImageInfo(
        format=image_format,
        width=width,
        height=height,
        size_bytes=len(raw),
    )

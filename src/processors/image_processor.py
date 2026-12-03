from __future__ import annotations

from enum import Enum

import cv2
import numpy as np
from numpy.typing import NDArray


class ProcessingErrorCode(str, Enum):
    EMPTY_INPUT = "empty_input"
    DECODE_FAILED = "decode_failed"
    INVALID_INPUT = "invalid_input"
    PROCESSING_FAILED = "processing_failed"


class ImageProcessingError(Exception):
    def __init__(self, code: ProcessingErrorCode, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


def decode_image(data: bytes) -> NDArray[np.uint8]:
    """Decodifica una imagen desde bytes a un arreglo BGR de 3 canales.

    Args:
        data: Contenido binario de la imagen (PNG o JPEG).

    Returns:
        Arreglo ``numpy`` de tipo ``uint8`` con forma ``(alto, ancho, 3)`` en
        orden de canales BGR, convención de OpenCV. El canal alfa se descarta.

    Raises:
        TypeError: Si ``data`` no es de tipo bytes.
        ImageProcessingError: Si la entrada está vacía (``EMPTY_INPUT``) o no
            se puede decodificar (``DECODE_FAILED``).
    """

    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise TypeError("data debe ser de tipo bytes.")

    raw = bytes(data)

    if not raw:
        raise ImageProcessingError(
            ProcessingErrorCode.EMPTY_INPUT,
            "La imagen está vacía.",
        )

    buffer = np.frombuffer(raw, dtype=np.uint8)

    try:
        image = cv2.imdecode(buffer, cv2.IMREAD_COLOR)
    except cv2.error as exc:
        raise ImageProcessingError(
            ProcessingErrorCode.DECODE_FAILED,
            "No se pudo decodificar la imagen.",
        ) from exc

    if image is None:
        raise ImageProcessingError(
            ProcessingErrorCode.DECODE_FAILED,
            "No se pudo decodificar la imagen. Verifique que sea un archivo de "
            "imagen válido.",
        )

    return image


def to_grayscale(image: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Convierte una imagen BGR de 3 canales a escala de grises.

    Args:
        image: Arreglo ``uint8`` con forma ``(alto, ancho, 3)`` en orden BGR.

    Returns:
        Nuevo arreglo ``uint8`` de 2 dimensiones ``(alto, ancho)``. No modifica
        la imagen de entrada.

    Raises:
        ImageProcessingError: Si la entrada no es una imagen BGR uint8
            (``INVALID_INPUT``) o si OpenCV no puede procesarla
            (``PROCESSING_FAILED``).
    """

    if (
        not isinstance(image, np.ndarray)
        or image.dtype != np.uint8
        or image.ndim != 3
        or image.shape[2] != 3
    ):
        raise ImageProcessingError(
            ProcessingErrorCode.INVALID_INPUT,
            "Se esperaba una imagen BGR de 3 canales con tipo uint8.",
        )

    try:
        return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    except cv2.error as exc:
        raise ImageProcessingError(
            ProcessingErrorCode.PROCESSING_FAILED,
            "No se pudo convertir la imagen a escala de grises.",
        ) from exc


def binarize(image: NDArray[np.uint8]) -> NDArray[np.uint8]:
    """Binariza una imagen usando el umbral automático de Otsu.

    Args:
        image: Arreglo ``uint8`` en color BGR ``(alto, ancho, 3)`` o en escala
            de grises ``(alto, ancho)``.

    Returns:
        Nuevo arreglo ``uint8`` de 2 dimensiones con valores 0 o 255. No
        modifica la imagen de entrada.

    Raises:
        ImageProcessingError: Si la entrada no es una imagen uint8 válida
            (``INVALID_INPUT``) o si OpenCV no puede procesarla
            (``PROCESSING_FAILED``).
    """

    if not isinstance(image, np.ndarray) or image.dtype != np.uint8:
        raise ImageProcessingError(
            ProcessingErrorCode.INVALID_INPUT,
            "Se esperaba una imagen con tipo uint8.",
        )

    if image.ndim == 3 and image.shape[2] == 3:
        grayscale = to_grayscale(image)
    elif image.ndim == 2:
        grayscale = image
    else:
        raise ImageProcessingError(
            ProcessingErrorCode.INVALID_INPUT,
            "Se esperaba una imagen BGR de 3 canales o una imagen en escala de "
            "grises.",
        )

    try:
        _, binary = cv2.threshold(
            grayscale,
            0,
            255,
            cv2.THRESH_BINARY | cv2.THRESH_OTSU,
        )
    except cv2.error as exc:
        raise ImageProcessingError(
            ProcessingErrorCode.PROCESSING_FAILED,
            "No se pudo binarizar la imagen.",
        ) from exc

    return binary

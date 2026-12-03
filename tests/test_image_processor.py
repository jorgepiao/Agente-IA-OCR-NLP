import io

import numpy as np
import pytest
from PIL import Image

from src.processors.image_processor import (
    ImageProcessingError,
    ProcessingErrorCode,
    binarize,
    decode_image,
    to_grayscale,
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


def test_decode_png() -> None:
    data = make_image_bytes("PNG", color=(255, 0, 0))

    image = decode_image(data)

    assert isinstance(image, np.ndarray)
    assert image.shape == (80, 120, 3)
    assert image.dtype == np.uint8
    assert tuple(image[0, 0]) == (0, 0, 255)


def test_decode_jpeg() -> None:
    data = make_image_bytes("JPEG", size=(64, 48))

    image = decode_image(data)

    assert image.shape == (48, 64, 3)
    assert image.dtype == np.uint8


def test_to_grayscale() -> None:
    image = np.zeros((4, 4, 3), dtype=np.uint8)
    image[:, :, 2] = 255

    grayscale = to_grayscale(image)

    assert grayscale.shape == (4, 4)
    assert grayscale.dtype == np.uint8
    assert np.all(grayscale == 76)


def test_binarize() -> None:
    image = np.zeros((10, 20, 3), dtype=np.uint8)
    image[:, 10:] = 255

    binary = binarize(image)

    assert binary.shape == (10, 20)
    assert binary.dtype == np.uint8
    assert set(np.unique(binary)).issubset({0, 255})


def test_binarize_acepta_escala_de_grises() -> None:
    grayscale = np.array([[0, 128], [192, 255]], dtype=np.uint8)

    binary = binarize(grayscale)

    assert binary.shape == grayscale.shape
    assert set(np.unique(binary)).issubset({0, 255})


def test_dimensiones_conservadas() -> None:
    image = decode_image(make_image_bytes("PNG", size=(64, 48)))

    assert to_grayscale(image).shape == (48, 64)
    assert binarize(image).shape == (48, 64)


def test_entrada_vacia() -> None:
    with pytest.raises(ImageProcessingError) as excinfo:
        decode_image(b"")

    assert excinfo.value.code is ProcessingErrorCode.EMPTY_INPUT


def test_datos_no_validos() -> None:
    with pytest.raises(ImageProcessingError) as excinfo:
        decode_image(b"esto no es una imagen")

    assert excinfo.value.code is ProcessingErrorCode.DECODE_FAILED


def test_error_de_procesamiento() -> None:
    grayscale = np.zeros((10, 10), dtype=np.uint8)

    with pytest.raises(ImageProcessingError) as excinfo:
        to_grayscale(grayscale)

    assert excinfo.value.code is ProcessingErrorCode.INVALID_INPUT


def test_forma_invalida_en_binarize() -> None:
    image = np.zeros((10, 10, 4), dtype=np.uint8)

    with pytest.raises(ImageProcessingError) as excinfo:
        binarize(image)

    assert excinfo.value.code is ProcessingErrorCode.INVALID_INPUT


def test_tipo_de_dato_invalido() -> None:
    with pytest.raises(TypeError):
        decode_image("no es bytes")  # type: ignore[arg-type]


def test_operaciones_no_alteran_la_imagen_original() -> None:
    original = decode_image(make_image_bytes("PNG", size=(64, 48)))
    snapshot = original.copy()

    grayscale = to_grayscale(original)
    binary = binarize(original)

    assert np.array_equal(original, snapshot)
    assert not np.shares_memory(original, grayscale)
    assert not np.shares_memory(original, binary)

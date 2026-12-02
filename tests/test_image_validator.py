import io

import pytest
from PIL import Image

from src.core.config import ImageLimits
from src.validators.image_validator import (
    ImageValidationError,
    ValidationErrorCode,
    validate_image,
)


def make_image_bytes(
    image_format: str = "PNG",
    size: tuple[int, int] = (120, 80),
    color: str = "white",
) -> bytes:
    image = Image.new("RGB", size, color)
    buffer = io.BytesIO()
    image.save(buffer, format=image_format)
    return buffer.getvalue()


def test_png_valido() -> None:
    data = make_image_bytes("PNG")

    info = validate_image(data, filename="documento.png")

    assert info.format == "PNG"
    assert info.width == 120
    assert info.height == 80
    assert info.size_bytes == len(data)


def test_jpg_valido() -> None:
    data = make_image_bytes("JPEG")

    info = validate_image(data, filename="fotografia.jpg")

    assert info.format == "JPEG"
    assert info.width == 120
    assert info.height == 80


def test_formato_no_permitido() -> None:
    data = make_image_bytes("BMP")

    with pytest.raises(ImageValidationError) as excinfo:
        validate_image(data)

    assert excinfo.value.code is ValidationErrorCode.UNSUPPORTED_FORMAT
    assert "Formato no permitido" in excinfo.value.message


def test_archivo_vacio() -> None:
    with pytest.raises(ImageValidationError) as excinfo:
        validate_image(b"")

    assert excinfo.value.code is ValidationErrorCode.EMPTY_FILE


def test_archivo_corrupto() -> None:
    data = make_image_bytes("PNG")
    corrupt = data[: len(data) // 2]

    with pytest.raises(ImageValidationError) as excinfo:
        validate_image(corrupt)

    assert excinfo.value.code is ValidationErrorCode.CORRUPT_IMAGE


def test_tamano_excesivo() -> None:
    data = make_image_bytes("PNG")
    limits = ImageLimits(max_file_size_bytes=len(data) - 1)

    with pytest.raises(ImageValidationError) as excinfo:
        validate_image(data, limits=limits)

    assert excinfo.value.code is ValidationErrorCode.FILE_TOO_LARGE


def test_dimensiones_excesivas() -> None:
    data = make_image_bytes("PNG", size=(200, 120))
    limits = ImageLimits(max_width=100, max_height=100)

    with pytest.raises(ImageValidationError) as excinfo:
        validate_image(data, limits=limits)

    assert excinfo.value.code is ValidationErrorCode.DIMENSIONS_TOO_LARGE


def test_pixeles_excesivos() -> None:
    data = make_image_bytes("PNG", size=(120, 80))
    limits = ImageLimits(max_pixels=1_000)

    with pytest.raises(ImageValidationError) as excinfo:
        validate_image(data, limits=limits)

    assert excinfo.value.code is ValidationErrorCode.DIMENSIONS_TOO_LARGE


def test_png_valido_con_extension_incorrecta() -> None:
    data = make_image_bytes("PNG")

    info = validate_image(data, filename="documento.jpg")

    assert info.format == "PNG"


def test_tipo_de_dato_invalido() -> None:
    with pytest.raises(TypeError):
        validate_image("no es bytes")  # type: ignore[arg-type]

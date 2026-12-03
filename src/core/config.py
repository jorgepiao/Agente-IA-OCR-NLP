from dataclasses import dataclass


@dataclass(frozen=True)
class ImageLimits:
    """Límites de validación de imágenes, centralizados y ajustables."""

    max_file_size_bytes: int = 15 * 1024 * 1024
    max_width: int = 10_000
    max_height: int = 10_000
    max_pixels: int = 50_000_000
    allowed_formats: tuple[str, ...] = ("PNG", "JPEG")

    def __post_init__(self) -> None:
        if self.max_file_size_bytes <= 0:
            raise ValueError("max_file_size_bytes debe ser mayor que cero.")
        if self.max_width <= 0 or self.max_height <= 0:
            raise ValueError("Las dimensiones máximas deben ser mayores que cero.")
        if self.max_pixels <= 0:
            raise ValueError("max_pixels debe ser mayor que cero.")
        if not self.allowed_formats:
            raise ValueError("Debe permitirse al menos un formato de imagen.")


DEFAULT_IMAGE_LIMITS = ImageLimits()


@dataclass(frozen=True)
class OcrConfig:
    """Configuración del servicio OCR."""

    lang: str = "spa"
    tesseract_cmd: str | None = None
    timeout_seconds: float = 60.0
    tesseract_config: str = ""

    def __post_init__(self) -> None:
        if not self.lang or not self.lang.strip():
            raise ValueError("lang debe contener al menos un idioma.")
        if self.timeout_seconds <= 0:
            raise ValueError("timeout_seconds debe ser mayor que cero.")


DEFAULT_OCR_CONFIG = OcrConfig()

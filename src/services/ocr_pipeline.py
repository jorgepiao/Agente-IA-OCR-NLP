from __future__ import annotations

from dataclasses import dataclass

from src.core.config import DEFAULT_IMAGE_LIMITS, ImageLimits
from src.processors.image_processor import decode_image
from src.services.ocr_service import OcrService
from src.validators.image_validator import ImageInfo, validate_image


@dataclass(frozen=True)
class OcrPipelineResult:
    """Resultado de la composición validar, decodificar y reconocer."""

    text: str
    image_info: ImageInfo


def run_ocr_pipeline(
    data: bytes,
    filename: str | None = None,
    *,
    service: OcrService,
    limits: ImageLimits = DEFAULT_IMAGE_LIMITS,
) -> OcrPipelineResult:
    """Ejecuta el flujo completo de OCR sobre los bytes de una imagen.

    Valida el contenido real del archivo, lo decodifica en orden BGR y delega
    el reconocimiento en el servicio inyectado. No depende de Streamlit ni
    persiste datos.

    Raises:
        ImageValidationError: Si el archivo no es válido.
        ImageProcessingError: Si no se puede decodificar la imagen.
        OcrServiceError: Si falla la configuración o el reconocimiento OCR.
    """

    image_info = validate_image(data, filename, limits=limits)
    image = decode_image(data)
    text = service.extract_text(image)

    return OcrPipelineResult(text=text, image_info=image_info)

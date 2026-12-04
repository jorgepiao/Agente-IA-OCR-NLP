from __future__ import annotations

import streamlit as st

from src.core.config import DEFAULT_OCR_CONFIG
from src.processors.image_processor import ImageProcessingError
from src.services.ocr_pipeline import OcrPipelineResult, run_ocr_pipeline
from src.services.ocr_service import OcrService, OcrServiceError
from src.validators.image_validator import ImageValidationError, validate_image


@st.cache_resource
def _get_ocr_service() -> OcrService:
    return OcrService(DEFAULT_OCR_CONFIG)


@st.cache_data(show_spinner=False)
def _get_ocr_availability() -> tuple[bool, str]:
    try:
        _get_ocr_service().check_availability()
    except OcrServiceError as exc:
        return False, exc.message
    except Exception:
        return False, "No se pudo comprobar la disponibilidad de Tesseract."
    return True, ""


def _clear_result() -> None:
    st.session_state.pop("ocr_result", None)
    st.session_state.pop("ocr_text", None)
    st.session_state.pop("ocr_source", None)


def main() -> None:
    st.set_page_config(
        page_title="OCR Image Text Extractor",
        layout="centered",
    )

    st.title("OCR Image Text Extractor")
    st.write(
        "Extrae texto impreso en español de una imagen PNG, JPG o JPEG. "
        "El procesamiento se realiza localmente."
    )

    available, availability_message = _get_ocr_availability()
    if not available:
        st.error(availability_message)
        st.info(
            "Instala Tesseract OCR y el idioma español (`spa`) para habilitar "
            "el reconocimiento."
        )

    uploaded = st.file_uploader(
        "Selecciona una imagen",
        type=["png", "jpg", "jpeg"],
        help="Se procesa una imagen por operación.",
    )

    if uploaded is None:
        _clear_result()
        st.info("Carga una imagen para comenzar.")
        return

    data = uploaded.getvalue()
    source = (uploaded.name, len(data), getattr(uploaded, "file_id", None))

    try:
        image_info = validate_image(data, uploaded.name)
    except ImageValidationError as exc:
        _clear_result()
        st.error(exc.message)
        return
    except Exception:
        _clear_result()
        st.error("No se pudo validar la imagen.")
        return

    if st.session_state.get("ocr_source") != source:
        _clear_result()

    st.image(
        uploaded,
        caption=(
            f"{uploaded.name} · {image_info.format} · "
            f"{image_info.width}×{image_info.height} px"
        ),
        width="stretch",
    )

    if st.button("Extraer texto", type="primary", disabled=not available):
        with st.spinner("Reconociendo texto..."):
            try:
                result = run_ocr_pipeline(
                    data,
                    uploaded.name,
                    service=_get_ocr_service(),
                )
            except (
                ImageValidationError,
                ImageProcessingError,
                OcrServiceError,
            ) as exc:
                _clear_result()
                st.error(exc.message)
            except Exception:
                _clear_result()
                st.error(
                    "Ocurrió un error inesperado durante el reconocimiento. "
                    "Inténtalo de nuevo."
                )
            else:
                st.session_state["ocr_result"] = result
                st.session_state["ocr_text"] = result.text
                st.session_state["ocr_source"] = source

    result = st.session_state.get("ocr_result")
    if isinstance(result, OcrPipelineResult):
        st.subheader("Texto reconocido")
        if result.text.strip():
            st.text_area("Resultado", key="ocr_text", height=300)
        else:
            st.info("No se detectó texto en la imagen.")


if __name__ == "__main__":
    main()

# Product Backlog

Estados permitidos: `Pendiente`, `En progreso`, `Bloqueada`, `Hecha`. No marcar tareas como hechas sin evidencia.

| ID | Tarea | Prioridad | Estado | Criterio de salida |
|---|---|---|---|---|
| T-001 | Inspeccionar entorno y verificar Python/Git | Alta | Hecha | Versiones y estado documentados |
| T-002 | Documentar instalación de Tesseract y `spa` en Windows | Alta | Hecha | Instrucciones verificadas |
| T-003 | Crear estructura Python y entorno virtual | Alta | Hecha | Proyecto ejecutable |
| T-004 | Implementar validador de imágenes | Alta | Hecha | Pruebas unitarias pasan |
| T-005 | Implementar procesador básico | Alta | Hecha | Pruebas unitarias pasan |
| T-006 | Implementar servicio PyTesseract en español | Alta | Pendiente | Prueba de integración OCR pasa |
| T-007 | Crear interfaz Streamlit | Alta | Pendiente | Flujo principal funciona |
| T-008 | Añadir copiar, limpiar y errores visibles | Alta | Pendiente | Criterios RF-07 a RF-09 satisfechos |
| T-009 | Crear conjunto de evaluación y medir CER | Media | Pendiente | Métricas reproducibles documentadas |
| T-010 | Completar README y estabilizar MVP | Alta | Pendiente | Definition of Done satisfecha |

## Regla de ejecución
Trabajar en una tarea a la vez salvo que el usuario autorice explícitamente paralelismo. Antes de empezar, confirmar alcance y criterios. Actualizar estado y evidencia al terminar.

## Evidencia
- T-001 (2026-12-01): Python 3.12.10, Git 2.21.0.windows.1, pip 25.0.1, winget 1.29.380; SO Windows 10 (10.0.19045). `.venv` existente reutilizable. Tesseract no instalado (`spa` no disponible). Repositorio Git no inicializado. Inspección de solo lectura, sin instalaciones. Detalle en `docs/ENVIRONMENT.md`.
- T-002 (2026-12-01): Tesseract v5.5.3.20260724 en `C:\Program Files\Tesseract-OCR` (en PATH). Idiomas `eng`, `equ`, `osd`, `por`, `spa`. Pasos verificados en `docs/INSTALL_WINDOWS.md`.
- T-003 (2026-12-01): `.gitignore`, estructura `src/`, `tests/`, `assets/samples/` y `requirements.txt`. Instaladas streamlit 1.68.0, pytesseract 0.3.13, opencv-python 5.1.0.95, Pillow 13.0.0 y pytest 9.2.0. Importaciones correctas y smoke test OCR con `spa` correcto. Rama `main` y remoto `origin` configurados. Detalle en `docs/ENVIRONMENT.md`.
- T-004 (2026-12-01): `src/core/config.py` (`ImageLimits`: 15 MiB, 10 000×10 000 px, 50 MP, PNG/JPEG) y `src/validators/image_validator.py` (validación por contenido, excepciones con código). `tests/test_image_validator.py`: 10 pruebas pasan (`pytest tests/test_image_validator.py -v`, 10 passed). Decisión en `docs/DECISIONS.md` (ADR-006).
- T-005 (2026-12-01): `src/processors/image_processor.py` con `decode_image`, `to_grayscale` y `binarize` (BGR uint8, grises 2D, Otsu, sin mutar la entrada). `tests/test_image_processor.py`: 12 pruebas pasan. Suite completa: 22 passed. `numpy>=1.26` declarado en `requirements.txt`. Decisión en `docs/DECISIONS.md` (ADR-007).

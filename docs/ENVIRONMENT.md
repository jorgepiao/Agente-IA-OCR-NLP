# Entorno verificado (T-001, T-002, T-003)

Fecha de actualización: 2026-12-01.
Método: inspección y verificación local; instalación de dependencias dentro de `.venv`.

## Sistema operativo
- Windows 10 Home Single Language (10.0.19045).
- Shell: PowerShell 5.1.
- ExecutionPolicy: CurrentUser = RemoteSigned.

## Herramientas y versiones
| Elemento | Valor |
|---|---|
| Python (sistema) | 3.12.10 (`%LOCALAPPDATA%\Programs\Python\Python312`) |
| Entorno virtual | `.venv` (Python 3.12.10) |
| pip (venv) | 25.0.1 |
| Git | 2.21.0.windows.1 |
| winget | 1.29.380 |
| Tesseract OCR | 5.5.3.20260724 (Leptonica 1.87.0) |

## Tesseract y datos de idioma
- Ejecutable: `C:\Program Files\Tesseract-OCR\tesseract.exe` (en `PATH`).
- `TESSDATA_PREFIX` vacío; se usa la ruta por defecto `C:\Program Files\Tesseract-OCR\tessdata`.
- Idiomas disponibles: `eng`, `equ`, `osd`, `por`, **`spa`**.
- Instrucciones en `docs/INSTALL_WINDOWS.md`.

## Dependencias Python instaladas
| Paquete | Versión instalada |
|---|---|
| streamlit | 1.68.0 |
| pytesseract | 0.3.13 |
| opencv-python | 5.1.0.95 |
| Pillow | 13.0.0 |
| pytest | 9.2.0 |

Declaradas con rangos mínimos en `requirements.txt` e instaladas dentro de `.venv`.
Dependencias transitivas relevantes: numpy 2.5.5, pandas 3.1.2.

## Repositorio
- Repositorio Git local inicializado.
- Rama de trabajo: `main`.
- Remoto: `origin` → https://github.com/jorgepiao/Agente-IA-OCR-NLP
- `.gitignore` excluye `.venv/`, cachés de Python y configuración local.

## Estructura del proyecto
- `app.py` (placeholder mínimo de Streamlit).
- `src/{validators,processors,services,core,utils}` con `__init__.py`.
- `tests/` y `assets/samples/` preparados.

## Verificaciones realizadas
- `tesseract --version` y `tesseract --list-langs` confirman el motor y `spa`.
- Importación correcta de `streamlit`, `pytesseract`, `cv2`, `PIL` y `pytest`.
- `pytesseract.get_languages()` devuelve `['eng', 'equ', 'osd', 'por', 'spa']`.
- Smoke test con imagen sintética y `lang="spa"` reconoció "Hola mundo, prueba de OCR en espa…".

## Limitaciones
- No hay pruebas automatizadas todavía (T-004 en adelante).
- La calidad OCR no se ha medido formalmente; CER/WER pendiente de T-009.
- El smoke test usó una imagen sintética, no documentos reales.

# OCR Image Text Extractor

Aplicación web local para extraer texto impreso en español de imágenes escaneadas o fotografías de documentos.

El procesamiento se realiza en el equipo del usuario mediante Streamlit, OpenCV y Tesseract OCR. No se envían imágenes a servicios externos ni se guardan de forma permanente.

## Estado

El flujo principal del MVP está implementado y probado:

- Carga de imágenes PNG, JPG y JPEG.
- Validación del contenido real del archivo.
- Vista previa de la imagen aceptada.
- Extracción de texto con Tesseract en español (`spa`).
- Visualización del texto reconocido en un bloque de solo lectura.
- Copia del texto con el botón nativo del bloque de resultado.
- Botón **Limpiar** para reiniciar la operación.
- Mensajes de estado y error comprensibles.
- Limpieza automática del resultado al cambiar o quitar la imagen.

Pendiente para completar el MVP:

- Evaluación formal de calidad OCR con CER/WER.
- Revisión final de documentación y estabilización.

## Capturas de pantalla

Las capturas deben guardarse en `assets/screenshots/` con estos nombres:

- `01-inicio.jpg`: pantalla inicial.
- `02-vista-previa.jpg`: imagen cargada y vista previa.
- `03-resultado.jpg`: texto reconocido.

### Pantalla inicial

![Pantalla inicial de la aplicación](assets/screenshots/01-inicio.jpg)

### Imagen cargada

![Vista previa de la imagen cargada](assets/screenshots/02-vista-previa.jpg)

### Texto reconocido

![Resultado del reconocimiento OCR](assets/screenshots/03-resultado.jpg)

## Stack

- Python 3.12
- Streamlit
- Tesseract OCR
- PyTesseract
- Pillow
- OpenCV
- NumPy
- pytest

## Requisitos externos

- Windows como plataforma objetivo inicial.
- Python 3.12.
- Git.
- Ejecutable Tesseract OCR instalado.
- Datos de idioma español de Tesseract (`spa.traineddata`).

Instalar PyTesseract **no** instala el motor Tesseract. Consulta [docs/INSTALL_WINDOWS.md](docs/INSTALL_WINDOWS.md) para la instalación detallada.

Verificación rápida de Tesseract:

```powershell
tesseract --version
tesseract --list-langs
```

Debe aparecer `spa` entre los idiomas disponibles.

## Instalación

Desde la raíz del proyecto:

```powershell
python -m venv .venv
& ".venv\Scripts\python.exe" -m pip install --upgrade pip
& ".venv\Scripts\python.exe" -m pip install -r requirements.txt
```

## Ejecución

```powershell
& ".venv\Scripts\python.exe" -m streamlit run app.py
```

También puedes activar el entorno virtual y ejecutar Streamlit:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

Abre en el navegador la URL que muestra la terminal, normalmente:

```text
http://localhost:8501
```

Si el puerto está ocupado:

```powershell
& ".venv\Scripts\python.exe" -m streamlit run app.py --server.port 8502
```

Para detener la aplicación, pulsa `Ctrl+C` en la terminal.

## Uso

1. Carga una imagen PNG, JPG o JPEG.
2. Revisa la vista previa y los datos del archivo.
3. Pulsa **Extraer texto**.
4. Espera a que termine el reconocimiento.
5. Usa el botón de copiar de la esquina superior derecha del bloque de resultado.
6. Pulsa **Limpiar** o carga otra imagen para reiniciar la operación.

La aplicación procesa una sola imagen por operación.

## Validación y límites

- Tamaño máximo de archivo: **15 MiB**.
- Dimensiones máximas: **10 000 × 10 000 px**.
- Píxeles totales máximos: **50 MP**.
- Formatos permitidos: **PNG** y **JPEG** (extensiones `.png`, `.jpg`, `.jpeg`).
- El formato se determina por el contenido real, no solo por la extensión.
- Se rechazan archivos vacíos, corruptos, no compatibles o que superen los límites.
- El OCR usa español (`spa`) con un timeout de **60 segundos**.

## Estructura del proyecto

```text
app.py                              Interfaz Streamlit y estado de sesión
src/
  core/config.py                    Límites y configuración OCR
  validators/image_validator.py     Validación de imágenes
  processors/image_processor.py     Decodificación y preprocesamiento
  services/ocr_service.py           Integración con PyTesseract
  services/ocr_pipeline.py          Composición validar → decodificar → OCR
tests/                              Pruebas automatizadas
docs/                               Arquitectura, requisitos y decisiones
assets/samples/                     Espacio para imágenes de ejemplo
assets/screenshots/                 Capturas usadas en este README
```

## Pruebas

Ejecutar la suite completa:

```powershell
& ".venv\Scripts\python.exe" -m pytest -q
```

Estado actual: **56 pruebas superadas**. Incluye pruebas unitarias del validador, procesador, servicio OCR y pipeline, pruebas de la interfaz Streamlit con `AppTest` y una prueba de integración con Tesseract cuando el motor y `spa` están disponibles.

`pytest.ini` desactiva el plugin de anyio, no usado por el proyecto, para evitar un bloqueo de recolección observado en Windows.

Comprobar dependencias:

```powershell
& ".venv\Scripts\python.exe" -m pip check
```

## Alcance y limitaciones

Incluido en el MVP:

- Una imagen por operación.
- Imágenes escaneadas y fotografías de documentos.
- Texto impreso en español.
- Procesamiento local, sin almacenamiento persistente.
- Aplicación web local con Streamlit.

Fuera del alcance actual:

- PDF.
- Procesamiento por lotes.
- Manuscritos como objetivo de calidad.
- Tablas complejas.
- NLP, traducción o clasificación.
- Base de datos, cuentas o autenticación.
- APIs OCR externas.
- Entrenamiento de modelos propios.
- Edición o corrección del texto reconocido dentro de la aplicación; el resultado es de solo lectura.
- Selección de preprocesamiento (original, gris o binario).

La calidad del OCR depende de la nitidez, el contraste, la iluminación y la orientación de la imagen. Esta versión no corrige perspectiva ni rotación automáticamente.

## Privacidad

- Las imágenes se procesan localmente.
- No se envían documentos a servicios externos.
- No se guardan imágenes ni resultados de forma permanente.
- El resultado permanece en la sesión de Streamlit hasta que se limpia, cambia o elimina la imagen.

## Documentación

- [Descripción del proyecto](docs/PROJECT_OVERVIEW.md)
- [Requisitos](docs/REQUIREMENTS.md)
- [Arquitectura](docs/ARCHITECTURE.md)
- [Decisiones de arquitectura](docs/DECISIONS.md)
- [Plan de desarrollo](docs/DEVELOPMENT_PLAN.md)
- [Instalación en Windows](docs/INSTALL_WINDOWS.md)
- [Entorno verificado](docs/ENVIRONMENT.md)

## Solución de problemas

- **`tesseract` no se reconoce:** confirma que `C:\Program Files\Tesseract-OCR` está en el `PATH` y reabre la terminal.
- **Falta el idioma español:** verifica que `spa.traineddata` existe en `tessdata` y que `tesseract --list-langs` muestra `spa`.
- **La aplicación no arranca:** ejecuta desde la raíz del proyecto y usa el Python de `.venv`.
- **El puerto está ocupado:** inicia con `--server.port` en otro puerto.
- **Error de formato:** comprueba que el archivo sea realmente PNG o JPEG, aunque tenga otra extensión.
- **No se reconoce texto:** prueba con una imagen más nítida, con mayor contraste y sin inclinación.

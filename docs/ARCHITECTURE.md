# Architecture — MVP

## 1. Estilo
Aplicación monolítica modular de ejecución local. Streamlit sirve como interfaz y coordina los servicios Python. No se introduce API independiente, base de datos ni infraestructura distribuida.

## 2. Componentes
- `app.py`: composición de interfaz Streamlit, estados de la operación y flujo de usuario.
- `src/validators/image_validator.py`: validación de formato, contenido, tamaño y dimensiones.
- `src/processors/image_processor.py`: lectura y preprocesamiento opcional con Pillow/OpenCV.
- `src/services/ocr_service.py`: encapsula PyTesseract y configuración del motor.
- `src/services/ocr_pipeline.py`: compone validación, decodificación y OCR sin depender de Streamlit.
- `src/core/config.py`: configuración y límites centralizados.
- `src/utils/`: utilidades pequeñas reutilizables.

## 3. Flujo
Streamlit uploader → validación → vista previa → acción OCR → `run_ocr_pipeline` (validación → decodificación BGR → OCR) → resultado de texto → interfaz. El resultado se muestra en un bloque `st.code` de solo lectura con copia nativa. El botón **Limpiar** reinicia la operación mediante una nueva clave del uploader y la limpieza del estado asociado. El preprocesamiento opcional con escala de grises o binarización queda disponible en el procesador, pero no se activa por defecto.

## 4. Principios de diseño
- La interfaz no contiene lógica de OCR.
- La composición validar → decodificar → OCR vive en `ocr_pipeline` y se prueba sin Streamlit.
- El servicio OCR no depende de Streamlit ni del pipeline.
- Validación y procesamiento se prueban de forma independiente.
- Las funciones de procesamiento reciben objetos/bytes de imagen y devuelven resultados explícitos.
- Errores de configuración (ejecutable o idioma ausente) se distinguen de errores de archivo.
- La copia del resultado usa el control nativo de Streamlit; no se añaden componentes ni JavaScript personalizado.
- El reinicio de la operación usa una clave dinámica del uploader y limpia el resultado y el origen asociado.
- No persistir imágenes ni texto en disco salvo archivos temporales estrictamente necesarios y gestionados de forma segura.

## 5. Preprocesamiento
Implementar primero una ruta base que pueda enviar la imagen original a Tesseract. Añadir escala de grises y, si la evaluación lo justifica, binarización sencilla como opciones comparables. No aplicar transformaciones agresivas por defecto sin evidencia de mejora.

## 6. OCR
Tesseract es el motor; PyTesseract es el wrapper Python. El ejecutable Tesseract y `spa.traineddata` son prerrequisitos externos que deben documentarse y verificarse al iniciar o antes de procesar.

## 7. Manejo de resultados
El resultado inicial es texto plano. Se presenta en un bloque de solo lectura para facilitar la copia nativa sin introducir edición ni corrección semántica. No inferir estructura documental ni corregir el texto en esta versión.

## 8. Evolución
Posibles extensiones futuras, fuera del MVP: PDF, lotes, orientación automática, corrección de perspectiva, detección de regiones, manuscritos, exportación, OCR alternativo y métricas avanzadas. Cada extensión requiere aprobación y actualización de requisitos.

# Project Overview

## Nombre
OCR Image Text Extractor (nombre provisional).

## Problema
Transcribir manualmente texto impreso contenido en imágenes de documentos es lento y propenso a errores.

## Objetivo
Crear una aplicación web local que permita cargar una imagen escaneada o una fotografía de un documento y obtener el texto impreso reconocido en español.

## Usuarios
Usuario individual que ejecuta la aplicación localmente desde su equipo.

## Plataforma y stack aprobado
- Sistema operativo inicial: Windows.
- Lenguaje: Python 3.12.
- Interfaz: Streamlit.
- Motor: Tesseract OCR.
- Integración Python: PyTesseract.
- Imágenes: Pillow y OpenCV.
- Pruebas: pytest.
- Control de versiones: Git.

## Flujo principal
1. El usuario carga una imagen.
2. La aplicación valida el archivo.
3. La interfaz muestra una vista previa.
4. El usuario solicita el reconocimiento.
5. La aplicación prepara la imagen cuando corresponda y ejecuta Tesseract con idioma español.
6. La interfaz muestra el texto reconocido y permite copiarlo.
7. El usuario puede limpiar el resultado y cargar otra imagen.

## Principios
- MVP pequeño y funcional.
- Procesamiento local, sin servicios OCR externos.
- No guardar permanentemente imágenes ni resultados.
- Arquitectura modular sin microservicios ni API independiente.
- Medir la calidad con ejemplos y transcripciones de referencia; no prometer precisión no medida.

## Éxito del MVP
La aplicación se ejecuta localmente, acepta PNG/JPG/JPEG, reconoce texto impreso en español, presenta el resultado, permite copiarlo y maneja errores de entrada y procesamiento sin cerrarse.

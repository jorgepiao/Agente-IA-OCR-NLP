# Development Plan

## Método
Flujo ágil inspirado en Scrum, adaptado a un proyecto individual asistido por agente. Trabajar en incrementos pequeños con objetivo, criterios de aceptación, pruebas y revisión al cierre.

## Sprint 0 — Definición y preparación
Entregables: documentación aprobada, repositorio inicial y entorno definido.
- Revisar los documentos del proyecto.
- Confirmar prerrequisitos de Windows y Tesseract.
- Crear repositorio Git y entorno virtual.
- Definir dependencias y estructura mínima.

## Sprint 1 — Fundamentos y validación
Entregable: carga/validación de imágenes y pruebas.
- Crear módulos base.
- Implementar validación de PNG/JPG/JPEG.
- Establecer límites configurables de tamaño y dimensiones.
- Añadir pruebas unitarias.

## Sprint 2 — Integración OCR
Entregable: servicio Python que reconoce texto en español.
- Verificar Tesseract y `spa`.
- Implementar servicio PyTesseract independiente de Streamlit.
- Probar con imágenes de muestra.
- Manejar errores de configuración y reconocimiento.

## Sprint 3 — Interfaz web
Entregable: flujo de usuario completo en Streamlit.
- Carga y vista previa.
- Botón de extracción.
- Presentación y copia del resultado.
- Limpiar y volver a procesar.
- Mensajes de error y estado de procesamiento.

## Sprint 4 — Evaluación y estabilización
Entregable: MVP probado y documentado.
- Preparar un conjunto inicial de evaluación de alrededor de 20 imágenes autorizadas.
- Guardar transcripciones de referencia sin datos personales sensibles.
- Medir CER y, opcionalmente, WER.
- Comparar imagen original frente a preprocesamiento básico.
- Corregir defectos y completar README.

## Definition of Done
Una tarea está terminada cuando:
1. Cumple sus criterios de aceptación.
2. Tiene pruebas pertinentes.
3. Las pruebas ejecutadas pasan, o las limitaciones están documentadas.
4. La documentación afectada está actualizada.
5. El diff ha sido revisado.
6. El agente informa con precisión los cambios y resultados.

No fijar duración ni objetivo numérico de precisión sin medir primero el trabajo real.

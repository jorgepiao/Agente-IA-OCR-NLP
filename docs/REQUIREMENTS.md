# Software Requirements — MVP

## 1. Alcance
Aplicación web local para extraer texto impreso en español de una imagen por operación.

## 2. Requisitos funcionales

| ID | Requisito | Criterio de aceptación |
|---|---|---|
| RF-01 | Cargar imagen | El usuario puede seleccionar un archivo PNG, JPG o JPEG. |
| RF-02 | Validar archivo | Se rechazan archivos corruptos, vacíos, no compatibles o que excedan los límites configurados. |
| RF-03 | Vista previa | Se muestra una vista previa de la imagen aceptada. |
| RF-04 | Procesar imagen | El usuario puede iniciar el reconocimiento mediante una acción explícita. |
| RF-05 | Reconocer español | Tesseract se ejecuta con el paquete de idioma español (`spa`). |
| RF-06 | Mostrar resultado | El texto reconocido se muestra de forma seleccionable. |
| RF-07 | Copiar resultado | El usuario dispone de una forma clara de copiar el texto. |
| RF-08 | Manejar errores | Los errores de carga, configuración OCR o procesamiento se comunican sin finalizar inesperadamente la aplicación. |
| RF-09 | Reiniciar operación | El usuario puede limpiar el resultado y cargar otra imagen. |

## 3. Requisitos no funcionales
- RNF-01 Usabilidad: interfaz sencilla y comprensible.
- RNF-02 Rendimiento: procesar una imagen individual en un tiempo razonable; medir antes de fijar SLA.
- RNF-03 Compatibilidad: Windows como primer sistema operativo.
- RNF-04 Mantenibilidad: módulos separados y código testeable.
- RNF-05 Seguridad: validar contenido, dimensiones y tamaño de los archivos.
- RNF-06 Confiabilidad: gestionar errores esperables sin cerrar la aplicación.
- RNF-07 Privacidad: procesar localmente y no enviar imágenes a servicios externos.
- RNF-08 Portabilidad: evitar rutas absolutas y configuraciones ligadas a una sola máquina.

## 4. Restricciones
- Una imagen por operación.
- Idioma OCR inicial: español.
- Formatos iniciales: PNG, JPG y JPEG.
- No se procesan PDF en el MVP.
- No se admiten manuscritos como objetivo de calidad.
- No hay almacenamiento persistente, base de datos, cuentas ni procesamiento por lotes.

## 5. Casos de uso

### CU-01 Extraer texto de una imagen
Actor: Usuario.
Precondición: aplicación iniciada y Tesseract disponible con idioma español.
Flujo:
1. El usuario selecciona una imagen.
2. El sistema valida el archivo.
3. El sistema presenta una vista previa.
4. El usuario inicia OCR.
5. El sistema procesa la imagen con Tesseract en español.
6. El sistema presenta el texto reconocido.
7. El usuario copia el resultado si lo desea.
Alternativas:
- Si el archivo no es válido, se informa el motivo y no se ejecuta OCR.
- Si Tesseract o `spa` no están disponibles, se presenta un mensaje de configuración claro.
- Si no se reconoce texto, se muestra un resultado vacío con una explicación útil.

## 6. Criterios de aceptación globales
- Instalación documentada y reproducible en Windows.
- Aplicación ejecutable localmente.
- Flujo CU-01 funcional.
- Pruebas automatizadas para validación y lógica principal.
- Pruebas de integración OCR cuando Tesseract esté instalado.
- README actualizado con prerrequisitos y solución de problemas.

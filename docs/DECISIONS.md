# Architecture Decision Records

Registro inicial de decisiones. Añadir nuevas decisiones con fecha, contexto, decisión, alternativas y consecuencias.

## ADR-001 — Aplicación web local
- Estado: Aprobada.
- Decisión: Streamlit para la interfaz web local.
- Motivo: reducir complejidad y acelerar el MVP.
- Consecuencia: no se requiere frontend separado ni API propia.

## ADR-002 — Motor OCR
- Estado: Aprobada.
- Decisión: Tesseract OCR integrado mediante PyTesseract.
- Motivo: motor abierto, local y con soporte de español.
- Consecuencia: instalar por separado el ejecutable Tesseract y los datos `spa`.

## ADR-003 — Idioma inicial
- Estado: Aprobada.
- Decisión: español (`spa`).
- Consecuencia: validar la presencia del modelo de idioma antes del OCR.

## ADR-004 — Plataformas y formatos
- Estado: Aprobada.
- Decisión: Windows inicialmente; PNG, JPG y JPEG; escaneos y fotografías.
- Consecuencia: probar ambos tipos de imágenes desde el MVP.

## ADR-005 — Procesamiento y almacenamiento
- Estado: Aprobada.
- Decisión: una imagen por operación, ejecución local, sin almacenamiento persistente ni servicios externos.
- Consecuencia: mantener el flujo en memoria siempre que sea posible.

## ADR-006 — Límites y criterios de validación de imágenes
- Estado: Aprobada.
- Fecha: 2026-12-01.
- Contexto: la aplicación recibe imágenes locales y debe rechazar entradas vacías, corruptas, de formato no permitido o abusivas antes de invocar OCR, usando el contenido real del archivo como fuente de verdad.
- Decisión:
  - Tamaño máximo de archivo: 15 MiB.
  - Dimensiones máximas: 10 000 × 10 000 px.
  - Píxeles totales máximos: 50 MP.
  - Formatos permitidos: PNG y JPEG (extensiones .png, .jpg, .jpeg).
  - El formato se determina por el contenido; una imagen válida se acepta aunque la extensión no coincida.
  - Los límites se centralizan en `src/core/config.py` (`ImageLimits`) y son inyectables.
- Motivo:
  - 15 MiB cubre fotografías de móvil habituales y escaneos A4 sin permitir archivos desproporcionados.
  - 10 000 px de lado cubre un A4 a 600 dpi (≈4 960 × 7 016 px) con margen.
  - 50 MP cubre cámaras de 12–48 MP y escaneos de alta resolución, acotando la memoria de decodificación a ≈150 MB en RGB.
- Alternativas descartadas:
  - Confiar en extensión o MIME declarado: no detecta contenido engañoso.
  - Sin límite de píxeles: expone a descompresión abusiva y consumo excesivo de memoria.
- Consecuencia: los valores son ajustables; el rechazo devuelve códigos de error claros y no se procesa OCR de entradas inválidas.

## ADR-007 — Procesamiento de imágenes con OpenCV
- Estado: Aprobada.
- Fecha: 2026-12-01.
- Contexto: se necesita preparar imágenes para OCR de forma independiente, comparable y sin persistencia, manteniendo coherencia con la validación existente que trabaja sobre bytes.
- Decisión:
  - Entrada del procesador: `bytes`, igual que la entrada del validador.
  - Decodificación con `cv2.imdecode` y `cv2.IMREAD_COLOR`.
  - Representación de color: `numpy.ndarray` `uint8` de 3 canales en orden **BGR** (convención OpenCV); el canal alfa se descarta.
  - Escala de grises con `cv2.COLOR_BGR2GRAY`; salida 2D `uint8`.
  - Binarización con umbral automático de Otsu (`THRESH_BINARY | THRESH_OTSU`); salida 2D `uint8` con valores 0/255.
  - Operaciones independientes que devuelven nuevos arreglos y no modifican la entrada.
  - Sin OCR, sin Tesseract, sin Streamlit y sin escritura en disco.
- Motivo:
  - BGR es el formato nativo de OpenCV y evita conversiones adicionales.
  - Otsu se adapta al contraste global sin fijar un umbral arbitrario.
  - Devolver arreglos nuevos permite comparar original, gris y binario sin efectos colaterales.
- Alternativas descartadas:
  - Umbral fijo: sensible a iluminación y contraste.
  - `IMREAD_UNCHANGED`: preserva alfa y profundidad, pero produce formatos de salida variables.
  - Umbral adaptativo: útil con sombras, pero más complejo y sin evaluación que lo justifique en el MVP.
- Consecuencia: la interfaz debe respetar el orden BGR; el alfa no se usa para OCR; Otsu puede requerir revisión si la evaluación con imágenes reales muestra problemas de iluminación.

## ADR-008 — Servicio OCR con PyTesseract
- Estado: Aprobada.
- Fecha: 2026-12-01.
- Contexto: se necesita un servicio desacoplado de la interfaz y del procesador que ejecute Tesseract en español, admita imágenes 2D o BGR, permita configurar idioma, parámetros y timeout, y distinga errores de configuración de errores de reconocimiento.
- Decisión:
  - Servicio `OcrService` en `src/services/ocr_service.py`, independiente de Streamlit y del procesador.
  - Entrada: `numpy.ndarray` `uint8` 2D (gris o binario) o 3D BGR.
  - Idioma predeterminado `spa`; idiomas y parámetros de Tesseract configurables mediante `OcrConfig`.
  - Ruta opcional al ejecutable centralizada en `OcrConfig.tesseract_cmd`; si es `None`, se usa el ejecutable del `PATH`.
  - Timeout configurable con valor inicial de 60 segundos.
  - Comprobación explícita de disponibilidad mediante `check_availability()`; la extracción no repite la comprobación.
  - Errores tipados con `OcrServiceError`: ejecutable ausente, idioma ausente, imagen inválida, fallo de reconocimiento y timeout.
  - Resultado vacío se devuelve como cadena vacía, sin tratarse como error.
  - Sin descarga de modelos, instalación automática, persistencia ni procesamiento por lotes.
- Motivo:
  - PyTesseract es la integración aprobada y evita invocar el ejecutable manualmente.
  - La comprobación separada permite validar el entorno al iniciar sin coste adicional por operación.
  - Un timeout evita bloqueos indefinidos y mantiene la aplicación receptiva.
- Alternativas descartadas:
  - Comprobar disponibilidad en cada extracción: coste innecesario y pruebas más acopladas.
  - Ruta de ejecutable fija en el código: no portable.
  - Invocar Tesseract directamente por subprocess: duplica la integración aprobada y aumenta el mantenimiento.
- Consecuencia: cambiar `tesseract_cmd` afecta globalmente al proceso; PyTesseract no ofrece una excepción dedicada de timeout y se detecta por mensaje; la calidad OCR se medirá en T-009.

## ADR-009 — Interfaz Streamlit y pipeline de OCR
- Estado: Aprobada.
- Fecha: 2026-12-03.
- Contexto: la interfaz debe integrar validador, procesador y servicio OCR sin duplicar lógica, manteniendo la UI separada de la composición y permitiendo probar el flujo sin Tesseract ni Streamlit.
- Decisión:
  - `app.py` contiene únicamente la interfaz Streamlit y el manejo de estado de la sesión.
  - `src/services/ocr_pipeline.py` expone `run_ocr_pipeline(data, filename, *, service, limits)` y devuelve `OcrPipelineResult(text, image_info)`.
  - El pipeline ejecuta `validate_image` → `decode_image` → `service.extract_text` y recibe el servicio por inyección.
  - La interfaz comprueba Tesseract/`spa` con `@st.cache_data` y reutiliza `OcrService` con `@st.cache_resource`.
  - En T-007 se envía al OCR la imagen original decodificada en BGR; no se añade selector de preprocesamiento.
  - `st.session_state` se usa solo para conservar el último resultado y detectar el cambio de archivo.
  - Los errores tipados se capturan en la UI y se muestran como mensajes comprensibles, sin trazas.
- Motivo:
  - Extraer la composición permite pruebas unitarias con un servicio OCR simulado y sin dependencia de la interfaz.
  - La inyección del servicio evita crear conexiones globales y facilita futuras variantes de OCR.
  - La caché evita repetir comprobaciones de entorno en cada rerun de Streamlit.
- Alternativas descartadas:
  - Componer validación, decodificación y OCR directamente en `app.py`: menor separación y pruebas más acopladas a Streamlit.
  - Añadir ya un selector Original/Gris/Binario: funcionalidad no solicitada y sin evaluación que la justifique.
  - Probar la subida de archivos con `AppTest`: la versión instalada no soporta automatizar `file_uploader`.
- Consecuencia: `app.py` depende de `ocr_pipeline`; la disponibilidad de Tesseract se cachea y requiere reiniciar la app si el entorno cambia; la interacción visual completa se verifica manualmente y la lógica del pipeline con pruebas automatizadas.

## ADR-010 — Copia, limpieza y estados de la interfaz
- Estado: Aprobada.
- Fecha: 2026-12-04.
- Contexto: T-008 requiere copiar el resultado, reiniciar la operación y comunicar estados y errores sin añadir dependencias ni lógica de OCR a la interfaz.
- Decisión:
  - El resultado se muestra con `st.code` de solo lectura, sin resaltado de lenguaje, con ajuste de líneas y altura acotada; se usa el botón nativo de copiar.
  - El botón **Limpiar** incrementa una clave dinámica del `st.file_uploader` y elimina `ocr_result`, `ocr_source` y la clave heredada `ocr_text`.
  - Al cambiar o quitar la imagen se descarta el resultado anterior antes de validar.
  - La interfaz usa `st.info`, `st.success`, `st.warning` o `st.error` según corresponda; los errores tipados se muestran sin trazas.
  - La extracción se deshabilita cuando Tesseract o `spa` no están disponibles.
- Motivo:
  - La copia nativa evita JavaScript, componentes personalizados y dependencias adicionales.
  - Cambiar la clave del uploader es la forma segura de reiniciar un widget cuyo valor no debe modificarse directamente.
  - El bloque de solo lectura evita presentar el resultado como un documento editable.
- Alternativas descartadas:
  - Mantener `st.text_area`: editable, pero sin botón nativo de copiar.
  - Añadir un botón de copia con JavaScript o un componente externo: más complejidad, dependencia de frontend y superficie de mantenimiento.
  - Limpiar con `st.session_state.clear()`: alcance excesivo y posible conflicto con el estado de widgets.
- Consecuencia: el resultado no se puede editar en la app; la copia se apoya en Streamlit; `AppTest` no automatiza `file_uploader` ni el botón nativo de copiar, por lo que el flujo se prueba con un harness y la copia se verifica manualmente.

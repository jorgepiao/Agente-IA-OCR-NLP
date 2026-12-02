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

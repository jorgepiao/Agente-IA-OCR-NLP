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

# Instalación en Windows

Guía de prerrequisitos externos para ejecutar la aplicación en Windows.
Verificada el 2026-12-01 en Windows 10 (10.0.19045).

## 1. Python 3.12
- Instalar Python 3.12 desde https://www.python.org/downloads/windows/.
- Marcar "Add python.exe to PATH" durante la instalación.
- Verificar:
  ```powershell
  python --version
  # Python 3.12.10 (verificado)
  ```

## 2. Git
- Instalar Git para Windows desde https://git-scm.com/download/win.
- Verificar:
  ```powershell
  git --version
  # git version 2.21.0.windows.1 (verificado)
  ```

## 3. Tesseract OCR y datos de español (`spa`)
Tesseract es un prerrequisito **externo**: instalar PyTesseract no instala el motor.

1. Descargar el instalador oficial de Windows (UB-Mannheim):
   https://github.com/UB-Mannheim/tesseract/wiki
2. Ejecutar el instalador. En el apartado de idiomas adicionales, seleccionar
   **Spanish** (o instalar después `spa.traineddata` en la carpeta `tessdata`).
3. Instalar en la ruta por defecto: `C:\Program Files\Tesseract-OCR`.
4. Añadir `C:\Program Files\Tesseract-OCR` al `PATH` del usuario.
5. `TESSDATA_PREFIX` no es necesario si `spa.traineddata` está en
   `C:\Program Files\Tesseract-OCR\tessdata` (ruta por defecto).
6. Cerrar y reabrir la terminal para que tome el `PATH` actualizado.

Verificar:
```powershell
tesseract --version
# tesseract v5.5.3.20260724 (verificado)

where.exe tesseract
# C:\Program Files\Tesseract-OCR\tesseract.exe (verificado)

tesseract --list-langs
# List of available languages in "C:\Program Files\Tesseract-OCR/tessdata/" (5):
# eng
# equ
# osd
# por
# spa   <- español disponible (verificado)
```

## 4. Dependencias Python
Se declaran en `requirements.txt` y se instalan dentro de `.venv`:
```powershell
& ".venv\Scripts\python.exe" -m pip install -r requirements.txt
```

## 5. Comprobación rápida de OCR
```powershell
& ".venv\Scripts\python.exe" -c "import pytesseract; print(pytesseract.get_languages(config=''))"
```

## Solución de problemas
- **`tesseract` no se reconoce:** reabrir la terminal tras modificar el `PATH`;
  comprobar `where.exe tesseract`.
- **`Failed loading language 'spa'`:** confirmar que `spa.traineddata` existe en
  `tessdata`; si se usa una ruta personalizada, definir `TESSDATA_PREFIX` a esa carpeta.
- **Permisos:** la instalación en `C:\Program Files` requiere permisos de administrador.

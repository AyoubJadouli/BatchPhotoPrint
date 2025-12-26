# BatchPhotoPrint macOS App (Minimal)

A minimal Tkinter-based macOS GUI that wraps the core BatchPhotoPrint engine (batchprint.py). It exposes the same professional printing principles via a simple UI:
- Color management (ICC profiles, rendering intent, black point compensation)
- RGB/CMYK/Grayscale conversion
- A4 layout grid with images per page and borders
- High-DPI sizing and compression quality
- PDF or DOCX export
- Batch splitting and EXIF preservation

This app reuses the exact processing pipeline from batchprint.py by importing the module and setting its configuration before generating documents.

## Prerequisites

- macOS with Python 3.9+ recommended
- Tkinter must be available (default with python.org macOS installer; also works with Homebrew Python that includes Tk)
- The project structure must be:
  - Project root contains batchprint.py
  - This app is under macosx/app.py

## Setup

Use a virtual environment and install requirements:

```bash
cd /Users/ayoubjadouli/Project/BatchPhotoPrint

python3 -m venv .venv
source .venv/bin/activate

pip install -r macosx/requirements.txt
```

If you expect HEIC/HEIF photos, optionally:

```bash
pip install pillow-heif
```

Note: If Tk fails to start, use the official python.org macOS installer or:
```bash
brew install python-tk@3
```

## Run

```bash
python macosx/app.py
```

- Choose your image folder.
- Set an output base name (no extension).
- Select format (PDF/DOCX), splits, images per page, border, DPI, quality.
- Advanced options let you adjust ICC profile, CMYK profile, rendering intent, black point compensation, and PDF/X target.
- Click “Create Document(s)”.
- When done, the app attempts to open the first output file automatically (toggle via “Open preview after build”).

Outputs are written next to the selected image folder:
- Single file: `<image_folder>/<output_base>.pdf|.docx`
- Multiple splits: `<image_folder>/<output_base>_partNN.pdf|.docx`

## Packaging (Optional)

Create a standalone macOS app bundle using PyInstaller:

```bash
pip install pyinstaller
pyinstaller --windowed --name "BatchPhotoPrint" macosx/app.py
```

This will produce `dist/BatchPhotoPrint.app`.

Tips:
- If the app can’t locate batchprint.py at runtime, ensure the working directory layout is preserved (macosx next to batchprint.py) or bundle batchprint.py as a data file with PyInstaller spec customization.

## Mapping UI → Engine

These UI fields map directly to batchprint.py constants:
- Format → FORMAT
- Splits → SPLITS
- Images/Page → IMAGES_PER_PAGE (grid inferred as in batchprint.py)
- Border (pt) → BORDER_SIZE
- DPI → TARGET_DPI
- Quality → QUALITY
- Random Order → RANDOM_ORDER
- Use ICC → USE_ICC_PROFILE
- ICC Profile → ICC_PROFILE (sRGB/AdobeRGB/ProPhotoRGB)
- Color Space → COLOR_SPACE (rgb/cmyk/grayscale)
- CMYK Profile → CMYK_PROFILE (GRACoL/SWOP/FOGRA39/FOGRA51)
- Rendering Intent → RENDERING_INTENT (perceptual/relative/saturation/absolute)
- Black Point → BLACK_POINT_COMPENSATION
- PDF/X → PDF_X_STANDARD (None/PDF/X-4/PDF/X-1a)

The app imports batchprint.py and sets these variables before calling:
```python
batchprint.images_to_document(image_dir, output_base)
```

## Troubleshooting

- “Failed to import batchprint.py”: ensure macosx/ is directly under the project root and batchprint.py exists at the root.
- Tk window does not show or crashes: verify Python installation has Tk. Install from python.org or Homebrew with Tk support.
- ICC/CMYK profiles: system paths vary. If advanced profiles aren’t found, the engine falls back gracefully (sRGB or simple conversions).
- Very large inputs: increase Splits or reduce DPI/Quality to manage file sizes.

## License

Same license as the main project.

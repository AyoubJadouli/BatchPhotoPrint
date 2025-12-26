# Packaging the macOS App (.app bundle)

This project includes a minimal Tkinter GUI (macosx/app.py) that wraps batchprint.py. To ship a real macOS app, package it into a native .app bundle.

Important: Tkinter must be available in your Python interpreter. Tkinter is not a pip package; it ships with specific Python builds.

## 1) Verify Tkinter

Use an interpreter that has Tk:

```bash
python3 -c "import tkinter; print('Tk OK')"
```

If you see `ModuleNotFoundError: No module named '_tkinter'`, your Python lacks Tk. Use one of the options below.

## 2) Use a Tk-enabled Python (choose ONE)

Option A — Python.org (recommended)
- Install the latest Python 3.12.x from https://www.python.org/downloads/macos/
- Create a venv with that interpreter:
  ```bash
  /Library/Frameworks/Python.framework/Versions/3.12/bin/python3 -m venv .venv
  source .venv/bin/activate
  python -c "import tkinter; print('Tk OK')"
  ```

Option B — Homebrew python@3.12 + python-tk@3.12
- Install via Homebrew (3.13 Tk is often not available yet):
  ```bash
  brew install python@3.12 python-tk@3.12
  ```
- Create a venv with Python 3.12 and verify Tk:
  ```bash
  /opt/homebrew/opt/python@3.12/bin/python3 -m venv .venv
  source .venv/bin/activate
  python -c "import tkinter; print('Tk OK')"
  ```

If `Tk OK` prints, continue.

## 3) Install dependencies

From the project root (BatchPhotoPrint):

```bash
source .venv/bin/activate
pip install -r macosx/requirements.txt
```

## 4) Build a native .app bundle (py2app)

Install py2app and build:

```bash
pip install py2app
python macosx/setup.py py2app
```

Your app bundle will be created at:

```
dist/BatchPhotoPrint.app
```

Run it:

```bash
open dist/BatchPhotoPrint.app
```

Notes:
- setup.py already includes the necessary includes/packages and app metadata.
- If the app fails to launch and logs mention Tk, your interpreter likely didn’t include Tk. Revisit step 2.

## 5) Alternative packager (PyInstaller)

PyInstaller can also produce a .app:

```bash
pip install pyinstaller
pyinstaller --windowed --name "BatchPhotoPrint" macosx/app.py
open dist/BatchPhotoPrint.app
```

Py2app is generally more reliable for Tk applications on macOS, but PyInstaller works for many setups.

## 6) Troubleshooting

- Error: `No module named '_tkinter'`
  - Cause: Interpreter lacks Tk. Use Python.org 3.12 or Homebrew python@3.12 + python-tk@3.12, then recreate your venv.

- Running with Python 3.13:
  - On macOS, Tk wheels/bindings for 3.13 can lag. Prefer 3.12 for now.

- “The app is not an application”:
  - The `.py` script is a GUI; the actual macOS application is the `.app` bundle under `dist/`. Build with py2app (steps above).

- Fonts and ICC profiles:
  - Advanced profiles may vary per system. The engine falls back gracefully (sRGB/simple conversion) if a profile is missing.

- Gatekeeper/Notarization:
  - Local unsigned apps may show a warning. Use System Settings → Privacy & Security to allow, or sign/notarize for distribution.

## 7) Development sanity check

You can run the GUI directly (without packaging) once Tk is available:

```bash
python macosx/app.py
```

Pick an image folder, choose options, click “Create Document(s)”. On completion the first output is opened automatically if enabled.

## 8) Batch sample images (optional)

Generate a sample set for quick testing:

```bash
python macosx/dev_generate_samples.py
# Then, in the GUI, choose macosx/samples as the input folder
```

## Summary

- Tkinter cannot be installed via pip; choose a Python build that bundles Tk (3.12 recommended).
- Use py2app to build a macOS .app: `python macosx/setup.py py2app`, then open `dist/BatchPhotoPrint.app`.
- The app preserves all professional printing features from batchprint.py.

#!/usr/bin/env bash
# Package BatchPhotoPrint into a native macOS .app bundle using py2app.
# This script ensures a Tk-enabled Python 3.12 is used, builds a dedicated venv,
# installs dependencies, and produces dist/BatchPhotoPrint.app.
#
# Usage:
#   bash macosx/package.sh
# Optional env:
#   PY312=/full/path/to/python3.12   # override auto-detection

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "==> BatchPhotoPrint packager"
echo "    Root: $ROOT"

# 1) Find or install a Tk-enabled Python 3.12
PY312="${PY312:-}"
if [[ -z "${PY312}" ]]; then
  # Try common locations (python.org and Homebrew)
  CANDIDATES=(
    "/Library/Frameworks/Python.framework/Versions/3.12/bin/python3"
    "/opt/homebrew/bin/python3.12"
    "/opt/homebrew/opt/python@3.12/libexec/bin/python3.12"
    "/opt/homebrew/opt/python@3.12/bin/python3"
    "/usr/local/opt/python@3.12/bin/python3"
  )
  for p in "${CANDIDATES[@]}"; do
    if [[ -x "$p" ]]; then
      PY312="$p"
      break
    fi
  done
fi

if [[ -z "${PY312}" ]]; then
  echo "!! Could not find Python 3.12. Attempting Homebrew install..."
  if ! command -v brew >/dev/null 2>&1; then
    echo "!! Homebrew not found. Install Python 3.12 manually from python.org and re-run."
    echo "   https://www.python.org/downloads/macos/"
    exit 1
  fi
  brew install python@3.12 || true
  # Optional Tk bindings package (may not exist on some taps; non-fatal)
  brew install python-tk@3.12 || true

  # Re-detect (check multiple common locations)
  if [[ -x "/opt/homebrew/bin/python3.12" ]]; then
    PY312="/opt/homebrew/bin/python3.12"
  elif [[ -x "/opt/homebrew/opt/python@3.12/libexec/bin/python3.12" ]]; then
    PY312="/opt/homebrew/opt/python@3.12/libexec/bin/python3.12"
  elif [[ -x "/opt/homebrew/opt/python@3.12/bin/python3" ]]; then
    PY312="/opt/homebrew/opt/python@3.12/bin/python3"
  elif [[ -x "/usr/local/opt/python@3.12/bin/python3" ]]; then
    PY312="/usr/local/opt/python@3.12/bin/python3"
  fi
fi

if [[ -z "${PY312}" ]]; then
  echo "!! Python 3.12 still not found. Install from python.org or Homebrew and set PY312 env var."
  exit 1
fi

echo "==> Using Python: $PY312"
"$PY312" -V

# 2) Verify Tkinter availability
if ! "$PY312" - <<'PYCODE'
import sys
try:
    import tkinter  # noqa
    print("Tk OK")
except Exception as e:
    print(f"Tk check failed: {e}", file=sys.stderr)
    sys.exit(2)
PYCODE
then
  echo "!! This Python does not have Tkinter. Use python.org 3.12 or Homebrew python@3.12 + python-tk@3.12."
  exit 2
fi

# 3) Create isolated build venv
VENV_DIR=".venv-macosx-312"
if [[ -d "$VENV_DIR" ]]; then
  echo "==> Reusing existing venv: $VENV_DIR"
else
  echo "==> Creating venv at: $VENV_DIR"
  "$PY312" -m venv "$VENV_DIR"
fi

# shellcheck disable=SC1091
source "$VENV_DIR/bin/activate"

# 4) Install deps and packager
python -m pip install -U pip setuptools wheel
python -m pip install -r macosx/requirements.txt
python -m pip install py2app

# 5) Sanity check GUI
python - <<'PYCODE'
import sys
try:
    import tkinter
    print("Tkinter import OK in venv")
except Exception as e:
    print(f"Tk in venv failed: {e}", file=sys.stderr)
    sys.exit(3)
PYCODE

# 6) Build the app bundle
echo "==> Building .app bundle with py2app..."
python macosx/setup.py py2app

APP_PATH="dist/BatchPhotoPrint.app"
if [[ -d "$APP_PATH" ]]; then
  echo "==> Build complete: $APP_PATH"
  echo "Opening app..."
  open "$APP_PATH" || true
else
  echo "!! Build did not produce $APP_PATH"
  exit 4
fi

echo "Done."

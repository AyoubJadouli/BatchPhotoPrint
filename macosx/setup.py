#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Py2App setup for building a native macOS .app bundle for BatchPhotoPrint.

Usage (from project root):
  1) Use a Python that includes Tk (python.org 3.12.x or Homebrew python@3.12 + python-tk@3.12)
  2) Create/activate venv with that interpreter
  3) pip install -r macosx/requirements.txt
  4) pip install py2app
  5) python macosx/setup.py py2app
  6) Open the app: open dist/BatchPhotoPrint.app

Notes:
- This bundles macosx/app.py (Tkinter GUI) and ensures batchprint.py is included.
- If Tk is missing in your interpreter, building/running the app will fail. Use a Tk-enabled Python.
"""

from pathlib import Path
from setuptools import setup

ROOT = Path(__file__).resolve().parent.parent

APP = [str(ROOT / "macosx" / "app.py")]

OPTIONS = {
    # Emulate argv handling on macOS so file open events work if needed
    "argv_emulation": True,

    # Ensure key modules are discovered
    "includes": [
        "batchprint",           # our engine module at project root
        "PIL",
        "reportlab",
        "docx",
        "docx.shared",
        "docx.enum.text",
    ],
    "packages": [
        "PIL",
        "reportlab",
        "docx",
    ],

    # Bundle metadata
    "plist": {
        "CFBundleName": "BatchPhotoPrint",
        "CFBundleDisplayName": "BatchPhotoPrint",
        "CFBundleIdentifier": "com.batchphotoprint.app",
        "CFBundleShortVersionString": "1.0.0",
        "CFBundleVersion": "1.0.0",
        "LSMinimumSystemVersion": "10.15",
        "LSApplicationCategoryType": "public.app-category.photography",
        "NSHighResolutionCapable": True,
    },

    # You can add an icon.icns here if you have one:
    # "iconfile": str(ROOT / "macosx" / "icon.icns"),
}

# Resources to include in the app bundle (optionally include README, etc.)
DATA_FILES = [
    # (destination, [files...])
    # ("Resources", [str(ROOT / "macosx" / "README.md")]),
]

setup(
    app=APP,
    options={"py2app": OPTIONS},
    data_files=DATA_FILES,
)

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BatchPhotoPrint - macOS App (Modernized Minimal UI)
A modernized, minimal Tkinter/ttk UI wrapper around batchprint.py using professional printing principles:
- Color management (ICC profiles, rendering intent, black point compensation)
- Layout/grid on A4 with configurable images/page, borders, DPI
- JPEG compression quality
- PDF or DOCX export
- Splitting into multiple files
- EXIF preservation and processing pipeline identical to CLI

Notes:
- This app imports ../batchprint.py and sets its configuration variables before calling images_to_document().
- Output files are created next to the selected image folder by default (using the provided output base name).
- UI is enhanced with ttk styles and optional ttkbootstrap theming if available.

Requirements:
  pip install pillow reportlab python-docx
  Optional (recommended for modern look): pip install ttkbootstrap

Run (dev):
  python macosx/app.py
"""

import os
import sys
import threading
import queue
import time
import traceback
from pathlib import Path
from contextlib import redirect_stdout, redirect_stderr

# Tk / ttk imports with helpful error
try:
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox
except Exception:
    print("ERROR: Tkinter is not available in this Python interpreter.\n"
          "Use a Tk-enabled Python (python.org 3.12 or Homebrew python@3.12 + python-tk@3.12) and re-run.\n"
          "See macosx/PACKAGING.md for setup instructions.", file=sys.stderr)
    sys.exit(1)

# Optional ttkbootstrap for modern themes
_HAS_TTKB = False
try:
    import ttkbootstrap as tb
    _HAS_TTKB = True
except Exception:
    _HAS_TTKB = False

# Ensure parent directory is importable to load batchprint.py
APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

try:
    import batchprint  # noqa: E402
except Exception as e:
    message = (
        "Failed to import batchprint.py from project root.\n\n"
        f"Root: {PROJECT_ROOT}\nError: {e}\n\n"
        "Ensure this app is placed in 'macosx' directory inside the project, and batchprint.py exists one level up."
    )
    print(message, file=sys.stderr)
    raise


class TkQueueWriter:
    """
    A writer-like object that pushes written text into a queue.
    The UI thread consumes the queue and appends to a Text widget.
    """
    def __init__(self, q: queue.Queue, prefix: str = ""):
        self.q = q
        self.prefix = prefix

    def write(self, s: str):
        if s:
            self.q.put(self.prefix + s)

    def flush(self):
        pass


class MinimalApp(tk.Tk):
    def __init__(self):
        super().__init__()

        # Theming: prefer ttkbootstrap theme if present; otherwise a polished ttk theme
        self.title("BatchPhotoPrint")
        self.geometry("900x700")
        self.minsize(860, 640)

        # Install theme
        self.style = None
        self.current_theme = None
        if _HAS_TTKB:
            # Light, clean themes: "flatly", "cosmo", "litera", "pulse"
            # Dark examples: "darkly", "superhero"
            self.available_themes = ["flatly", "cosmo", "litera", "pulse", "darkly", "superhero"]
            default_theme = "flatly"
            self.style = tb.Style(theme=default_theme)
            self.current_theme = default_theme
        else:
            self.available_themes = []
            self.style = ttk.Style()
            # 'aqua' on macOS is native; customizing colors is limited.
            # Use 'clam' to allow more styling control.
            try:
                self.style.theme_use("clam")
            except Exception:
                pass

        # Base fonts (best-effort macOS system font, graceful fallback)
        base_font = ("SF Pro Text", 12)
        title_font = ("SF Pro Display", 20, "bold")
        subtitle_font = ("SF Pro Text", 11)
        # Fallbacks when SF fonts are not available
        self.option_add("*Font", base_font)
        self.style.configure("TLabel", font=base_font)
        self.style.configure("TButton", font=("SF Pro Text", 12, "bold"))
        self.style.configure("Header.TLabel", font=title_font)
        self.style.configure("Subheader.TLabel", font=subtitle_font, foreground="#666666")
        self.style.configure("Card.TLabelframe", padding=(12, 8, 12, 8))
        self.style.configure("Card.TLabelframe.Label", font=("SF Pro Text", 12, "bold"))
        # Accent button style (more effective with ttkbootstrap)
        self.style.configure("Accent.TButton")
        self.style.map("Accent.TButton", foreground=[("active", "!disabled", "white")])

        # State
        self.log_queue = queue.Queue()
        self.worker_thread = None
        self.stop_requested = False

        # Variables (defaults aligned with batchprint.py)
        self.var_image_dir = tk.StringVar(value="")
        self.var_output_base = tk.StringVar(value="output")
        self.var_format = tk.StringVar(value=batchprint.FORMAT.lower())  # "pdf" or "docx"
        self.var_splits = tk.IntVar(value=batchprint.SPLITS)
        self.var_images_per_page = tk.IntVar(value=batchprint.IMAGES_PER_PAGE)
        self.var_border_pts = tk.IntVar(value=batchprint.BORDER_SIZE)
        self.var_dpi = tk.IntVar(value=batchprint.TARGET_DPI)
        self.var_quality = tk.IntVar(value=batchprint.QUALITY)
        self.var_random = tk.BooleanVar(value=batchprint.RANDOM_ORDER)

        # Advanced (color/PDF/X)
        self.var_use_icc = tk.BooleanVar(value=batchprint.USE_ICC_PROFILE)
        self.var_icc_profile = tk.StringVar(value=batchprint.ICC_PROFILE)
        self.var_color_space = tk.StringVar(value=batchprint.COLOR_SPACE)
        self.var_cmyk_profile = tk.StringVar(value=batchprint.CMYK_PROFILE)
        self.var_rendering_intent = tk.StringVar(value=batchprint.RENDERING_INTENT)
        self.var_black_point = tk.BooleanVar(value=batchprint.BLACK_POINT_COMPENSATION)
        self.var_pdfx = tk.StringVar(value=batchprint.PDF_X_STANDARD or "None")
        self.var_preview = tk.BooleanVar(value=True)  # Open first output after completion

        self._build_ui()
        self._build_menubar()

        # macOS key bindings
        self.bind_all("<Command-o>", lambda e: self._choose_folder())
        self.bind_all("<Command-q>", lambda e: self.destroy())

        self.after(100, self._drain_log_queue)

    # -------------------------- UI CONSTRUCTION -------------------------- #

    def _build_ui(self):
        root = self

        # Header area
        header = ttk.Frame(root, padding=(16, 16, 16, 8))
        header.pack(side=tk.TOP, fill=tk.X)

        title = ttk.Label(header, text="BatchPhotoPrint", style="Header.TLabel")
        title.pack(side=tk.TOP, anchor="w")
        subtitle = ttk.Label(
            header,
            text="Professional photo/document batch printing — modern, color-managed, and production-ready.",
            style="Subheader.TLabel"
        )
        subtitle.pack(side=tk.TOP, anchor="w", pady=(2, 0))

        # Notebook with two tabs: Basic and Advanced
        nb = ttk.Notebook(root)
        nb.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=16, pady=(8, 8))

        tab_basic = ttk.Frame(nb)
        tab_advanced = ttk.Frame(nb)
        nb.add(tab_basic, text="Basic")
        nb.add(tab_advanced, text="Advanced")

        # Basic Tab
        self._build_basic_tab(tab_basic)

        # Advanced Tab
        self._build_advanced_tab(tab_advanced)

        # Actions
        actions = ttk.Frame(root, padding=(16, 8, 16, 8))
        actions.pack(side=tk.TOP, fill=tk.X)

        btn_run = ttk.Button(actions, text="Create Document(s)", style="Accent.TButton", command=self._on_run)
        btn_run.pack(side=tk.LEFT)

        btn_stop = ttk.Button(actions, text="Stop", command=self._on_stop)
        btn_stop.pack(side=tk.LEFT, padx=(8, 0))

        btn_open = ttk.Button(actions, text="Open Output Folder", command=self._open_output_folder)
        btn_open.pack(side=tk.LEFT, padx=(8, 0))

        # Logs
        log_frame = ttk.LabelFrame(root, text="Log", style="Card.TLabelframe", padding=(8, 6, 8, 8))
        log_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=16, pady=(0, 16))

        self.txt_log = tk.Text(log_frame, height=14, wrap="word", relief="flat", borderwidth=0)
        self.txt_log.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.txt_log.configure(state="disabled")

        vsb = ttk.Scrollbar(log_frame, orient="vertical", command=self.txt_log.yview)
        vsb.pack(side=tk.RIGHT, fill="y")
        self.txt_log.configure(yscrollcommand=vsb.set)

        # Subtle status bar
        status = ttk.Frame(root)
        status.pack(side=tk.BOTTOM, fill=tk.X)
        self.status_label = ttk.Label(status, text="Ready", padding=(12, 4, 12, 8), style="Subheader.TLabel")
        self.status_label.pack(side=tk.LEFT)

    def _build_basic_tab(self, parent: ttk.Frame):
        # Folder & Output
        frm_top = ttk.LabelFrame(parent, text="Source & Output", style="Card.TLabelframe")
        frm_top.pack(side=tk.TOP, fill=tk.X, padx=8, pady=(8, 8))

        grid = ttk.Frame(frm_top, padding=(8, 8, 8, 0))
        grid.pack(fill=tk.X)

        ttk.Label(grid, text="Image Folder:").grid(row=0, column=0, sticky="w")
        ent_folder = ttk.Entry(grid, textvariable=self.var_image_dir)
        ent_folder.grid(row=0, column=1, sticky="ew", padx=(8, 8))
        btn_browse = ttk.Button(grid, text="Browse…", command=self._choose_folder)
        btn_browse.grid(row=0, column=2, sticky="ew")
        grid.columnconfigure(1, weight=1)

        ttk.Label(grid, text="Output Base Name:").grid(row=1, column=0, sticky="w", pady=(8, 0))
        ent_output = ttk.Entry(grid, textvariable=self.var_output_base)
        ent_output.grid(row=1, column=1, sticky="ew", padx=(8, 8), pady=(8, 0))
        ttk.Label(grid, text="(without extension)").grid(row=1, column=2, sticky="w", pady=(8, 0))

        # Layout & Quality
        frm_mid = ttk.LabelFrame(parent, text="Layout & Quality", style="Card.TLabelframe")
        frm_mid.pack(side=tk.TOP, fill=tk.X, padx=8, pady=(0, 8))

        grid2 = ttk.Frame(frm_mid, padding=(8, 6, 8, 8))
        grid2.pack(fill=tk.X)

        # Row 0
        ttk.Label(grid2, text="Format:").grid(row=0, column=0, sticky="w")
        ttk.OptionMenu(grid2, self.var_format, self.var_format.get(), "pdf", "docx").grid(
            row=0, column=1, sticky="ew", padx=(6, 18)
        )

        ttk.Label(grid2, text="Splits:").grid(row=0, column=2, sticky="w")
        ttk.Spinbox(grid2, from_=1, to=100, textvariable=self.var_splits, width=8).grid(
            row=0, column=3, sticky="w", padx=(6, 18)
        )

        ttk.Label(grid2, text="Images/Page:").grid(row=0, column=4, sticky="w")
        ttk.OptionMenu(grid2, self.var_images_per_page, self.var_images_per_page.get(), 1, 2, 4, 6, 8, 9, 12).grid(
            row=0, column=5, sticky="ew", padx=(6, 0)
        )

        # Row 1
        ttk.Label(grid2, text="Border (pt):").grid(row=1, column=0, sticky="w", pady=(8, 0))
        ttk.Spinbox(grid2, from_=0, to=72, textvariable=self.var_border_pts, width=8).grid(
            row=1, column=1, sticky="w", padx=(6, 18), pady=(8, 0)
        )

        ttk.Label(grid2, text="DPI:").grid(row=1, column=2, sticky="w", pady=(8, 0))
        ttk.Spinbox(grid2, from_=150, to=600, increment=50, textvariable=self.var_dpi, width=8).grid(
            row=1, column=3, sticky="w", padx=(6, 18), pady=(8, 0)
        )

        ttk.Label(grid2, text="Quality:").grid(row=1, column=4, sticky="w", pady=(8, 0))
        ttk.Spinbox(grid2, from_=50, to=100, textvariable=self.var_quality, width=8).grid(
            row=1, column=5, sticky="w", padx=(6, 0), pady=(8, 0)
        )

        # Row 2
        ttk.Checkbutton(grid2, text="Random Order", variable=self.var_random).grid(
            row=2, column=0, columnspan=2, sticky="w", pady=(8, 0)
        )
        ttk.Checkbutton(grid2, text="Open preview after build", variable=self.var_preview).grid(
            row=2, column=2, columnspan=3, sticky="w", pady=(8, 0)
        )

        for c in (0, 1, 2, 3, 4, 5):
            grid2.columnconfigure(c, weight=1)

    def _build_advanced_tab(self, parent: ttk.Frame):
        frm_adv = ttk.LabelFrame(parent, text="Advanced Color & PDF Options", style="Card.TLabelframe")
        frm_adv.pack(side=tk.TOP, fill=tk.X, padx=8, pady=(8, 8))

        grid = ttk.Frame(frm_adv, padding=(8, 6, 8, 8))
        grid.pack(fill=tk.X)

        # Row 0
        ttk.Checkbutton(grid, text="Use ICC Profile", variable=self.var_use_icc).grid(row=0, column=0, sticky="w")
        ttk.Label(grid, text="ICC:").grid(row=0, column=1, sticky="e")
        ttk.OptionMenu(grid, self.var_icc_profile, self.var_icc_profile.get(), "sRGB", "AdobeRGB", "ProPhotoRGB").grid(
            row=0, column=2, sticky="ew", padx=(6, 18)
        )

        ttk.Label(grid, text="Color Space:").grid(row=0, column=3, sticky="e")
        ttk.OptionMenu(grid, self.var_color_space, self.var_color_space.get(), "rgb", "cmyk", "grayscale").grid(
            row=0, column=4, sticky="ew", padx=(6, 0)
        )

        # Row 1
        ttk.Label(grid, text="CMYK Profile:").grid(row=1, column=0, sticky="e", pady=(8, 0))
        ttk.OptionMenu(grid, self.var_cmyk_profile, self.var_cmyk_profile.get(), "GRACoL", "SWOP", "FOGRA39", "FOGRA51").grid(
            row=1, column=1, sticky="ew", padx=(6, 18), pady=(8, 0)
        )

        ttk.Label(grid, text="Rendering Intent:").grid(row=1, column=2, sticky="e", pady=(8, 0))
        ttk.OptionMenu(grid, self.var_rendering_intent, self.var_rendering_intent.get(), "perceptual", "relative", "saturation", "absolute").grid(
            row=1, column=3, sticky="ew", padx=(6, 18), pady=(8, 0)
        )

        ttk.Checkbutton(grid, text="Black Point Compensation", variable=self.var_black_point).grid(
            row=1, column=4, sticky="w", pady=(8, 0)
        )

        # Row 2
        ttk.Label(grid, text="PDF/X:").grid(row=2, column=0, sticky="e", pady=(8, 0))
        ttk.OptionMenu(grid, self.var_pdfx, self.var_pdfx.get(), "None", "PDF/X-4", "PDF/X-1a").grid(
            row=2, column=1, sticky="w", padx=(6, 18), pady=(8, 0)
        )

        for c in range(0, 5):
            grid.columnconfigure(c, weight=1)

    # ------------------------------ Menu & Actions ------------------------------ #

    def _build_menubar(self):
        menubar = tk.Menu(self)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Open Images Folder…", accelerator="⌘O", command=self._choose_folder)
        file_menu.add_command(label="Open Output Folder", command=self._open_output_folder)
        file_menu.add_separator()
        file_menu.add_command(label="Quit", accelerator="⌘Q", command=self.destroy)
        menubar.add_cascade(label="File", menu=file_menu)

        # View menu (themes)
        view_menu = tk.Menu(menubar, tearoff=0)
        if _HAS_TTKB and self.available_themes:
            theme_menu = tk.Menu(view_menu, tearoff=0)
            for theme in self.available_themes:
                theme_menu.add_radiobutton(
                    label=theme,
                    value=theme,
                    variable=tk.StringVar(value=self.current_theme),
                    command=lambda t=theme: self._set_theme(t)
                )
            view_menu.add_cascade(label="Theme", menu=theme_menu)
        else:
            view_menu.add_command(label="Theme (ttkbootstrap not installed)", state="disabled")
        menubar.add_cascade(label="View", menu=view_menu)

        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="About", command=self._show_about)
        menubar.add_cascade(label="Help", menu=help_menu)

        # Apply to root
        self.config(menu=menubar)

    def _set_theme(self, theme_name: str):
        if not _HAS_TTKB:
            return
        try:
            self.style.theme_use(theme_name)
            self.current_theme = theme_name
            self.status_label.configure(text=f"Theme: {theme_name}")
        except Exception as e:
            messagebox.showerror("Theme Error", f"Failed to apply theme '{theme_name}':\n{e}")

    def _show_about(self):
        message = (
            "BatchPhotoPrint\n\n"
            "Modernized minimal macOS UI wrapper for professional batch photo/document printing.\n"
            "Features: Color-managed pipeline, A4 grid layout, PDF/DOCX, EXIF, splits, compression."
        )
        messagebox.showinfo("About", message)

    def _choose_folder(self):
        path = filedialog.askdirectory(title="Select image folder")
        if path:
            self.var_image_dir.set(path)

    def _on_run(self):
        if self.worker_thread and self.worker_thread.is_alive():
            messagebox.showwarning("Busy", "A build is already in progress.")
            return

        image_dir = self.var_image_dir.get().strip()
        if not image_dir:
            messagebox.showerror("Missing Folder", "Please choose an image folder.")
            return
        if not Path(image_dir).exists():
            messagebox.showerror("Invalid Folder", "Selected folder does not exist.")
            return

        output_base = self.var_output_base.get().strip() or "output"
        output_path = str(Path(image_dir) / output_base)

        # Apply settings into batchprint module
        try:
            batchprint.FORMAT = self.var_format.get().lower()
            batchprint.SPLITS = max(1, int(self.var_splits.get()))
            batchprint.QUALITY = max(50, min(100, int(self.var_quality.get())))
            batchprint.IMAGES_PER_PAGE = int(self.var_images_per_page.get())
            batchprint.BORDER_SIZE = max(0, int(self.var_border_pts.get()))
            batchprint.RANDOM_ORDER = bool(self.var_random.get())
            batchprint.TARGET_DPI = max(72, int(self.var_dpi.get()))

            # Advanced
            batchprint.USE_ICC_PROFILE = bool(self.var_use_icc.get())
            batchprint.ICC_PROFILE = self.var_icc_profile.get()
            batchprint.COLOR_SPACE = self.var_color_space.get()
            batchprint.CMYK_PROFILE = self.var_cmyk_profile.get()
            batchprint.RENDERING_INTENT = self.var_rendering_intent.get()
            batchprint.BLACK_POINT_COMPENSATION = bool(self.var_black_point.get())
            _pdfx = self.var_pdfx.get()
            batchprint.PDF_X_STANDARD = None if _pdfx == "None" else _pdfx
        except Exception as e:
            messagebox.showerror("Invalid Settings", f"Error applying settings:\n{e}")
            return

        # Start worker
        self.stop_requested = False
        self._log("\n=== Starting build ===")
        self._log(f"Folder: {image_dir}")
        self._log(f"Output base: {output_path}")
        self._log(f"Format: {batchprint.FORMAT.upper()}  |  Splits: {batchprint.SPLITS}  |  Images/Page: {batchprint.IMAGES_PER_PAGE}")
        self._log(f"Border: {batchprint.BORDER_SIZE} pt  |  DPI: {batchprint.TARGET_DPI}  |  Quality: {batchprint.QUALITY}")
        self._log(f"Random: {batchprint.RANDOM_ORDER}")
        self._log(f"Color: space={batchprint.COLOR_SPACE} icc={batchprint.ICC_PROFILE if batchprint.USE_ICC_PROFILE else 'Disabled'} intent={batchprint.RENDERING_INTENT} blackpoint={batchprint.BLACK_POINT_COMPENSATION}")
        self._log(f"PDF/X: {batchprint.PDF_X_STANDARD or 'None'}")
        self.status_label.configure(text="Building...")

        self.worker_thread = threading.Thread(
            target=self._run_build,
            args=(image_dir, output_path, bool(self.var_preview.get())),
            daemon=True
        )
        self.worker_thread.start()

    def _on_stop(self):
        if self.worker_thread and self.worker_thread.is_alive():
            self._log("Stop requested. Will stop after current page.")
            self.stop_requested = True
        else:
            self._log("No active build to stop.")

    def _open_output_folder(self):
        image_dir = self.var_image_dir.get().strip()
        if not image_dir or not Path(image_dir).exists():
            messagebox.showerror("Invalid Folder", "No valid image folder selected.")
            return
        try:
            os.system(f'open "{image_dir}"')
        except Exception as e:
            messagebox.showerror("Open Folder", f"Failed to open folder:\n{e}")

    def _run_build(self, image_dir: str, output_path: str, preview: bool):
        """
        Runs the batch build while redirecting stdout/stderr to the log panel.
        """
        stdout_writer = TkQueueWriter(self.log_queue, "")
        stderr_writer = TkQueueWriter(self.log_queue, "")

        start = time.time()
        try:
            with redirect_stdout(stdout_writer), redirect_stderr(stderr_writer):
                batchprint.images_to_document(image_dir, output_path)
        except Exception as e:
            tb = traceback.format_exc()
            self._log(f"\nERROR: {e}\n{tb}")
            self._log("Build failed.")
            self.status_label.configure(text="Build failed")
            return
        finally:
            duration = time.time() - start
            self._log(f"\nDone in {duration:.1f}s.")

        # Open preview if requested
        if preview:
            try:
                first_file = self._compute_first_output_file(output_path)
                if first_file and Path(first_file).exists():
                    os.system(f'open "{first_file}"')
                    self._log(f"Preview: {first_file}")
                else:
                    self._log("Preview file not found.")
            except Exception as e:
                self._log(f"Preview open failed: {e}")

        self.status_label.configure(text="Ready")

    def _compute_first_output_file(self, output_base: str) -> str:
        """
        Given an output base (no extension), compute the first produced file path.
        Respects FORMAT and SPLITS.
        """
        ext = "." + batchprint.FORMAT.lower()
        if batchprint.SPLITS <= 1:
            return str(Path(output_base).with_suffix(ext))
        name = Path(output_base).name
        parent = Path(output_base).parent
        return str(parent / f"{name}_part01{ext}")

    def _drain_log_queue(self):
        while True:
            try:
                line = self.log_queue.get_nowait()
            except queue.Empty:
                break
            else:
                self._append_log(line)
        self.after(100, self._drain_log_queue)

    def _append_log(self, text: str):
        self.txt_log.configure(state="normal")
        self.txt_log.insert("end", text)
        self.txt_log.see("end")
        self.txt_log.configure(state="disabled")

    def _log(self, text: str):
        self._append_log(text + ("\n" if not text.endswith("\n") else ""))


if __name__ == "__main__":
    app = MinimalApp()
    app.mainloop()

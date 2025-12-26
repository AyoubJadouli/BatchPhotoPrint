#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate sample images for quick local testing.

Creates a 'samples' folder under macosx/ with a variety of
portrait, landscape, square, and panoramic images, labeled and
colored to exercise the pipeline (rotation, cropping, compression).

Usage:
  python macosx/dev_generate_samples.py
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import random


def _pick_size() -> tuple[int, int]:
    # Diverse set of aspect ratios and sizes (approx 300 DPI @ ~A4 cell sizes)
    choices = [
        (2000, 3000),  # portrait
        (3000, 2000),  # landscape
        (2500, 2500),  # square
        (3500, 2000),  # panoramic wide
        (2000, 3500),  # tall panoramic
    ]
    return random.choice(choices)


def _random_color() -> tuple[int, int, int]:
    # Pleasant-ish random pastel-like color
    base = [random.randint(80, 200) for _ in range(3)]
    return tuple(base)


def _draw_label(draw: ImageDraw.ImageDraw, text: str, W: int, H: int):
    # Try to get a decent font size relative to image height
    font_size = max(24, H // 14)
    try:
        # Use a common macOS font if available; fallback to default
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Unicode.ttf", font_size)
    except Exception:
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
        except Exception:
            font = ImageFont.load_default()

    tw, th = draw.textbbox((0, 0), text, font=font)[2:]
    x = (W - tw) // 2
    y = (H - th) // 2

    # Draw shadow for contrast
    shadow = (0, 0, 0)
    draw.text((x + 2, y + 2), text, font=font, fill=shadow)

    # Main text
    fill = (255, 255, 255)
    draw.text((x, y), text, font=font, fill=fill)


def _add_overlay_shapes(draw: ImageDraw.ImageDraw, W: int, H: int):
    # Add a few semi-transparent shapes to increase visual variety
    for _ in range(6):
        x1 = random.randint(0, W // 2)
        y1 = random.randint(0, H // 2)
        x2 = random.randint(W // 2, W)
        y2 = random.randint(H // 2, H)
        color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255), 90)
        draw.rectangle([x1, y1, x2, y2], fill=color, outline=None)


def generate_samples(dst_dir: Path, count: int = 36):
    dst_dir.mkdir(parents=True, exist_ok=True)

    for i in range(1, count + 1):
        W, H = _pick_size()
        bg = _random_color()
        img = Image.new("RGBA", (W, H), bg + (255,))

        draw = ImageDraw.Draw(img, "RGBA")
        _add_overlay_shapes(draw, W, H)
        _draw_label(draw, f"IMG {i:03d}  {W}x{H}", W, H)

        # Slight vignette effect
        for _ in range(2):
            x1 = random.randint(0, W // 6)
            y1 = random.randint(0, H // 6)
            x2 = W - random.randint(0, W // 6)
            y2 = H - random.randint(0, H // 6)
            draw.ellipse([x1, y1, x2, y2], outline=(0, 0, 0, 35), width=6)

        # Save as PNG to preserve alpha, engine handles transparency
        out_path = dst_dir / f"sample_{i:03d}.png"
        img.convert("RGBA").save(out_path, format="PNG", optimize=True)


if __name__ == "__main__":
    out_dir = Path(__file__).resolve().parent / "samples"
    generate_samples(out_dir, count=36)
    print(f"✅ Generated {len(list(out_dir.glob('*.png')))} sample images in: {out_dir}")
    print("\nNext steps:")
    print("1) Run the mac app:")
    print("   python macosx/app.py")
    print("2) In the app, choose the 'macosx/samples' folder, set an output base (e.g., 'output'), and click Create Document(s).")

# ⚙️ BatchPrint Configuration Reference Card

Quick reference for all configuration options.

---

## 🎯 MOST COMMON CONFIGURATIONS

### 1. Home Photo Printing (Recommended for 90% of users)
```python
FORMAT = "pdf"
SPLITS = 1
QUALITY = 85
TARGET_DPI = 300
COLOR_SPACE = "rgb"
USE_ICC_PROFILE = True
ICC_PROFILE = "sRGB"
ENHANCE_SATURATION = 1.3
PDF_X_STANDARD = None
```

### 2. Professional Photography
```python
FORMAT = "pdf"
SPLITS = 5
QUALITY = 95
TARGET_DPI = 300
COLOR_SPACE = "rgb"
USE_ICC_PROFILE = True
ICC_PROFILE = "AdobeRGB"
PRESERVE_EXIF = True
PDF_X_STANDARD = None
```

### 3. Commercial Printing (Print Shop)
```python
FORMAT = "pdf"
SPLITS = 1
QUALITY = 95
TARGET_DPI = 300
COLOR_SPACE = "cmyk"
CMYK_PROFILE = "GRACoL"
PDF_X_STANDARD = "PDF/X-4"
USE_ICC_PROFILE = True
```

### 4. Black & White Printing
```python
FORMAT = "pdf"
COLOR_SPACE = "grayscale"
ENHANCE_CONTRAST = 1.2
ENHANCE_SATURATION = 1.0
QUALITY = 85
```

### 5. Draft/Preview (Fast & Small)
```python
FORMAT = "pdf"
QUALITY = 60
TARGET_DPI = 150
SPLITS = 20
ENHANCE_SATURATION = 1.0
```

---

## 📋 ALL CONFIGURATION OPTIONS

### Basic Settings

| Variable | Options | Default | Description |
|----------|---------|---------|-------------|
| `FORMAT` | `"pdf"`, `"docx"` | `"pdf"` | Output format |
| `SPLITS` | 1-100 | 10 | Number of output files |
| `QUALITY` | 50-100 | 85 | JPEG quality (higher = better) |
| `TARGET_DPI` | 150/300/600 | 300 | Print resolution |
| `IMAGES_PER_PAGE` | 1, 2, 4, 6, 8, 9, 12 | 1 | Images per page |
| `BORDER_SIZE` | 0-100 | 0 | Border in points (0 = full-bleed) |
| `RANDOM_ORDER` | `True`/`False` | `True` | Randomize image order |

### Color Enhancement

| Variable | Range | Default | Description |
|----------|-------|---------|-------------|
| `ENHANCE_SATURATION` | 0.5-2.0 | 1.3 | Color vibrancy (1.0 = normal) |
| `ENHANCE_CONTRAST` | 0.5-2.0 | 1.1 | Contrast (1.0 = normal) |
| `ENHANCE_SHARPNESS` | 0.5-2.0 | 1.2 | Sharpness (1.0 = normal) |

### Professional Color Management

| Variable | Options | Default | Description |
|----------|---------|---------|-------------|
| `USE_ICC_PROFILE` | `True`/`False` | `True` | Embed ICC color profile |
| `ICC_PROFILE` | `"sRGB"`, `"AdobeRGB"`, `"ProPhotoRGB"` | `"sRGB"` | Color profile to use |
| `COLOR_SPACE` | `"rgb"`, `"cmyk"`, `"grayscale"` | `"rgb"` | Output color space |
| `CMYK_PROFILE` | `"GRACoL"`, `"SWOP"`, `"FOGRA39"`, `"FOGRA51"` | `"GRACoL"` | CMYK profile (if COLOR_SPACE="cmyk") |
| `RENDERING_INTENT` | `"perceptual"`, `"relative"`, `"saturation"`, `"absolute"` | `"perceptual"` | How to handle out-of-gamut colors |
| `BLACK_POINT_COMPENSATION` | `True`/`False` | `True` | Adjust black point |

### PDF/X Standards

| Variable | Options | Default | Description |
|----------|---------|---------|-------------|
| `PDF_X_STANDARD` | `None`, `"PDF/X-4"`, `"PDF/X-1a"` | `None` | PDF/X compliance (commercial printing) |

### Metadata & Advanced

| Variable | Options | Default | Description |
|----------|---------|---------|-------------|
| `PRESERVE_EXIF` | `True`/`False` | `True` | Keep camera metadata |
| `EMBED_FONTS` | `True`/`False` | `True` | Embed fonts in PDF |
| `COMPRESS_PDF` | `True`/`False` | `True` | Apply PDF compression |

---

## 🎨 QUALITY SETTINGS GUIDE

### QUALITY (JPEG Compression)

| Value | Quality | File Size | Use Case |
|-------|---------|-----------|----------|
| 95-100 | Maximum | Very Large | Archival, maximum quality needed |
| 85-94 | Excellent | Medium | **Standard photo printing** ✅ |
| 75-84 | Good | Small | Draft, web, email |
| 50-74 | Acceptable | Very Small | Quick preview, low-res prints |

### TARGET_DPI (Print Resolution)

| Value | Quality | Use Case |
|-------|---------|----------|
| 600 | Highest | Fine art, large format, maximum detail |
| 300 | Standard | **Photo printing, professional prints** ✅ |
| 150 | Draft | Proofs, drafts, faster processing |
| 72 | Screen | Web display only (not for printing) |

---

## 🎨 COLOR SPACE DECISION TREE

```
Are you printing commercially (print shop)?
│
├─ YES → COLOR_SPACE = "cmyk"
│        CMYK_PROFILE = "GRACoL" (ask your print shop)
│        PDF_X_STANDARD = "PDF/X-4"
│
└─ NO → COLOR_SPACE = "rgb"  ✅
         USE_ICC_PROFILE = True
         ICC_PROFILE = "sRGB"
```

---

## 📋 ICC PROFILE DECISION TREE

```
What's your workflow?
│
├─ Professional photographer with Adobe RGB camera?
│  → ICC_PROFILE = "AdobeRGB"
│
├─ High-end fine art printing?
│  → ICC_PROFILE = "ProPhotoRGB"
│
└─ Everything else (90% of users)
   → ICC_PROFILE = "sRGB"  ✅
```

---

## 📋 CMYK PROFILE DECISION TREE

```
Where are you located / printing?
│
├─ USA / North America
│  ├─ Sheetfed offset (brochures, posters)
│  │  → CMYK_PROFILE = "GRACoL"  ✅
│  │
│  └─ Web offset (magazines, newspapers)
│     → CMYK_PROFILE = "SWOP"
│
└─ Europe
   ├─ Coated paper
   │  → CMYK_PROFILE = "FOGRA39"
   │
   └─ Uncoated paper
      → CMYK_PROFILE = "FOGRA51"

**If unsure, ASK YOUR PRINT SHOP!**
```

---

## 🎯 RENDERING INTENT GUIDE

| Intent | When to Use | Example |
|--------|-------------|---------|
| `"perceptual"` | Photographs | Family photos, portraits, landscapes ✅ |
| `"relative"` | Graphics, logos | Company brochures, branded materials |
| `"saturation"` | Vivid colors | Presentations, charts, marketing |
| `"absolute"` | Color proofing | Checking colors before final print |

**90% of users should use `"perceptual"`** ✅

---

## ⚡ QUICK SETTINGS ADJUSTMENTS

### Make Files Smaller
```python
QUALITY = 75              # Reduce from 85
TARGET_DPI = 150          # Reduce from 300
COLOR_SPACE = "grayscale" # If B&W acceptable
```

### Make Colors More Vibrant
```python
ENHANCE_SATURATION = 1.5  # Increase from 1.3
ENHANCE_CONTRAST = 1.2    # Increase from 1.1
```

### Maximum Quality (Large Files)
```python
QUALITY = 95
TARGET_DPI = 600
ENHANCE_SATURATION = 1.1  # More conservative
```

### Fast Processing (Draft Mode)
```python
QUALITY = 60
TARGET_DPI = 150
SPLITS = 50               # Many small files
ENHANCE_SATURATION = 1.0  # Disable enhancements
```

---

## 🔧 TROUBLESHOOTING QUICK FIXES

### "Colors look washed out"
```python
ENHANCE_SATURATION = 1.4  # Increase
USE_ICC_PROFILE = True    # Enable
ICC_PROFILE = "AdobeRGB"  # Try wider gamut
```

### "Files too large"
```python
QUALITY = 75              # Reduce
TARGET_DPI = 150          # Reduce
```

### "Profile not found"
```python
ICC_PROFILE = "sRGB"      # Use built-in profile
COLOR_SPACE = "rgb"       # Use RGB instead of CMYK
```

### "Print shop rejected file"
```python
# Ask print shop for specifications, then:
COLOR_SPACE = "cmyk"
CMYK_PROFILE = "GRACoL"   # Or as specified
PDF_X_STANDARD = "PDF/X-4"
```

---

## 📝 CONFIGURATION TEMPLATES

Copy and paste these into your `batchprint.py`:

### Template 1: Simple Home Printing
```python
FORMAT = "pdf"
SPLITS = 1
QUALITY = 85
TARGET_DPI = 300
IMAGES_PER_PAGE = 1
BORDER_SIZE = 0
RANDOM_ORDER = True
ENHANCE_SATURATION = 1.3
ENHANCE_CONTRAST = 1.1
ENHANCE_SHARPNESS = 1.2
USE_ICC_PROFILE = True
ICC_PROFILE = "sRGB"
COLOR_SPACE = "rgb"
RENDERING_INTENT = "perceptual"
BLACK_POINT_COMPENSATION = True
PDF_X_STANDARD = None
PRESERVE_EXIF = True
```

### Template 2: Professional Photography
```python
FORMAT = "pdf"
SPLITS = 5
QUALITY = 95
TARGET_DPI = 300
IMAGES_PER_PAGE = 1
BORDER_SIZE = 0
RANDOM_ORDER = False
ENHANCE_SATURATION = 1.2
ENHANCE_CONTRAST = 1.1
ENHANCE_SHARPNESS = 1.2
USE_ICC_PROFILE = True
ICC_PROFILE = "AdobeRGB"
COLOR_SPACE = "rgb"
RENDERING_INTENT = "perceptual"
BLACK_POINT_COMPENSATION = True
PDF_X_STANDARD = None
PRESERVE_EXIF = True
```

### Template 3: Commercial Printing
```python
FORMAT = "pdf"
SPLITS = 1
QUALITY = 95
TARGET_DPI = 300
IMAGES_PER_PAGE = 1
BORDER_SIZE = 0
RANDOM_ORDER = False
ENHANCE_SATURATION = 1.1
ENHANCE_CONTRAST = 1.0
ENHANCE_SHARPNESS = 1.1
USE_ICC_PROFILE = True
ICC_PROFILE = "sRGB"
COLOR_SPACE = "cmyk"
CMYK_PROFILE = "GRACoL"
RENDERING_INTENT = "perceptual"
BLACK_POINT_COMPENSATION = True
PDF_X_STANDARD = "PDF/X-4"
PRESERVE_EXIF = False
```

---

## 💡 PRO TIPS

1. **Start with defaults** - They work great for 90% of users
2. **Only change what you need** - Don't overcomplicate
3. **Ask your print shop** - They know their requirements
4. **Test first** - Print one page before batch processing
5. **Use sRGB** - Unless you have a specific reason not to
6. **Avoid CMYK** - Unless print shop requires it
7. **PDF/X only if needed** - Home printers don't need it
8. **Keep EXIF** - Useful for archival and organization

---

**Quick Access:**
- Full documentation: README.md
- Professional analysis: PHOTO_PRINTING_BEST_PRACTICES_ANALYSIS.md
- Quick start: See "Quick Start" section in README.md

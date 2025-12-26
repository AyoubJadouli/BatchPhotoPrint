# 📚 BatchPrint - Complete Examples Guide

Practical examples for every use case.

---

## 📋 Table of Contents

1. [Basic Examples](#basic-examples)
2. [Professional Photography](#professional-photography)
3. [Commercial Printing](#commercial-printing)
4. [Special Use Cases](#special-use-cases)
5. [Workflow Diagrams](#workflow-diagrams)

---

## Basic Examples

### Example 1: First Time User - Just Print My Photos!

**Scenario:** You have 50 family photos and want to print them at home.

**Configuration:** (Use defaults, they're already perfect!)

**Command:**
```bash
python batchprint.py ./family_photos family_album.pdf
```

**What happens:**
```
1. ✅ Reads 50 images from ./family_photos/
2. ✅ Enhances colors (vibrant, sharp)
3. ✅ Converts to PDF with sRGB profile
4. ✅ Creates 10 files: family_album_part01.pdf through part10.pdf
5. ✅ Each file has 5 photos (1 per page, full-bleed)
```

**Result:** Beautiful PDFs ready to print! Just open and print.

---

### Example 2: Single Large PDF

**Scenario:** Create one big PDF for archival.

**Configuration:**
```python
SPLITS = 1    # Change from 10 to 1
```

**Command:**
```bash
python batchprint.py ./archive archive.pdf
```

**Result:** One file: `archive.pdf` with all images.

---

### Example 3: Word Document for Email

**Scenario:** Create Word docs to email to family.

**Configuration:**
```python
FORMAT = "docx"     # Change from "pdf"
SPLITS = 5          # 5 smaller files
QUALITY = 75        # Smaller file size for email
```

**Command:**
```bash
python batchprint.py ./vacation vacation.docx
```

**Result:** 5 Word documents, easily shareable via email.

---

### Example 4: Black & White to Save Ink

**Scenario:** Print drafts in B&W to save color ink.

**Configuration:**
```python
COLOR_SPACE = "grayscale"
ENHANCE_CONTRAST = 1.3    # Higher for B&W
QUALITY = 70              # Smaller files
```

**Command:**
```bash
python batchprint.py ./drafts bw_drafts.pdf
```

**Result:** Black & white PDFs with enhanced contrast.

---

## Professional Photography

### Example 5: Portfolio for Photo Lab

**Scenario:** Send portfolio to professional photo lab.

**Print Lab Requirements:**
- "Please send Adobe RGB files"
- "300 DPI minimum"
- "No more than 20 images per file"

**Configuration:**
```python
FORMAT = "pdf"
SPLITS = 3                    # 60 images / 20 per file = 3 files
QUALITY = 95                  # Maximum quality
TARGET_DPI = 300
COLOR_SPACE = "rgb"
USE_ICC_PROFILE = True
ICC_PROFILE = "AdobeRGB"      # As requested
PRESERVE_EXIF = True          # Keep camera data
ENHANCE_SATURATION = 1.2      # Subtle enhancement
RENDERING_INTENT = "relative" # Accurate colors
```

**Command:**
```bash
python batchprint.py ./portfolio portfolio.pdf
```

**Result:**
- ✅ portfolio_part01.pdf (20 images, Adobe RGB)
- ✅ portfolio_part02.pdf (20 images, Adobe RGB)
- ✅ portfolio_part03.pdf (20 images, Adobe RGB)

**Lab says:** "Perfect! These look great!" 🎉

---

### Example 6: Wedding Photography Delivery

**Scenario:** Deliver wedding photos to client.

**Requirements:**
- High quality
- Easy to navigate (multiple files)
- Preserve EXIF for copyright
- Vibrant colors

**Configuration:**
```python
FORMAT = "pdf"
SPLITS = 20                  # 200 photos / 10 per file = 20 files
QUALITY = 90                 # High quality
TARGET_DPI = 300
ICC_PROFILE = "AdobeRGB"     # Wide gamut
PRESERVE_EXIF = True         # Copyright info
ENHANCE_SATURATION = 1.3     # Vibrant
RANDOM_ORDER = False         # Keep order
```

**Command:**
```bash
python batchprint.py ./wedding_final wedding.pdf
```

**Result:** 20 beautiful PDFs, easy to browse.

---

### Example 7: Fine Art Prints (Maximum Quality)

**Scenario:** Create files for fine art printing.

**Requirements:**
- Absolute maximum quality
- Wide color gamut
- High resolution
- Minimal enhancement

**Configuration:**
```python
FORMAT = "pdf"
SPLITS = 1
QUALITY = 100                # Absolute maximum
TARGET_DPI = 600             # High resolution
ICC_PROFILE = "ProPhotoRGB"  # Widest gamut
ENHANCE_SATURATION = 1.0     # No enhancement
ENHANCE_CONTRAST = 1.0
ENHANCE_SHARPNESS = 1.0
PRESERVE_EXIF = True
```

**Command:**
```bash
python batchprint.py ./fine_art fine_art.pdf
```

**Result:** Museum-quality PDF (large file, maximum quality).

---

## Commercial Printing

### Example 8: Magazine Submission

**Scenario:** Submit photos for magazine publication.

**Magazine Requirements:**
```
Subject: Submission Requirements
- PDF/X-4 format required
- CMYK color space (SWOP profile)
- 300 DPI
- Perceptual rendering intent
```

**Configuration:**
```python
FORMAT = "pdf"
SPLITS = 1
QUALITY = 95
TARGET_DPI = 300
COLOR_SPACE = "cmyk"           # Required
CMYK_PROFILE = "SWOP"          # Web offset (magazines)
PDF_X_STANDARD = "PDF/X-4"     # Required
RENDERING_INTENT = "perceptual"
USE_ICC_PROFILE = True
PRESERVE_EXIF = False          # Strip metadata for publication
ENHANCE_SATURATION = 1.1       # Subtle (CMYK has smaller gamut)
```

**Command:**
```bash
python batchprint.py ./magazine_photos magazine_submission.pdf
```

**Result:** PDF/X-4 compliant CMYK file, accepted by magazine! ✅

---

### Example 9: Brochure for Print Shop

**Scenario:** Local print shop will print brochures.

**Print Shop Email:**
```
Thanks for your order! Please submit:
- PDF/X-1a format
- GRACoL CMYK profile (we're USA sheetfed)
- 300 DPI
- Include 1/8" bleed (we'll handle trimming)
```

**Configuration:**
```python
FORMAT = "pdf"
SPLITS = 1
QUALITY = 95
TARGET_DPI = 300
COLOR_SPACE = "cmyk"
CMYK_PROFILE = "GRACoL"        # Sheetfed offset
PDF_X_STANDARD = "PDF/X-1a"    # As requested
RENDERING_INTENT = "perceptual"
BORDER_SIZE = 0                # Full bleed (they'll trim)
ENHANCE_SATURATION = 1.1
```

**Command:**
```bash
python batchprint.py ./brochure_images brochure.pdf
```

**Print Shop Response:** "Perfect! Looks great, going to press!" 🎉

---

### Example 10: European Print Shop (FOGRA)

**Scenario:** Printing in Europe.

**Print Shop Specs:**
- FOGRA39 (coated paper, European standard)
- PDF/X-4
- 300 DPI

**Configuration:**
```python
FORMAT = "pdf"
SPLITS = 1
QUALITY = 95
TARGET_DPI = 300
COLOR_SPACE = "cmyk"
CMYK_PROFILE = "FOGRA39"       # European coated
PDF_X_STANDARD = "PDF/X-4"
RENDERING_INTENT = "perceptual"
```

**Command:**
```bash
python batchprint.py ./catalog catalog.pdf
```

**Result:** European-standard PDF, ready for printing.

---

## Special Use Cases

### Example 11: Photo Book Creation

**Scenario:** Create a photo book with 200 pages.

**Configuration:**
```python
FORMAT = "pdf"
SPLITS = 10                  # 10 sections
QUALITY = 85
IMAGES_PER_PAGE = 1          # Full page photos
RANDOM_ORDER = False         # Keep order
ENHANCE_SATURATION = 1.4     # Very vibrant
```

**Command:**
```bash
python batchprint.py ./photo_book book.pdf
```

**Result:** 10 PDFs (20 pages each), perfect for photo book service.

---

### Example 12: Real Estate Listings

**Scenario:** Create property photos for listings.

**Requirements:**
- Multiple photos per page
- Fast processing
- Moderate quality (web/email)

**Configuration:**
```python
FORMAT = "pdf"
SPLITS = 1
QUALITY = 75                 # Moderate quality
TARGET_DPI = 150             # Faster
IMAGES_PER_PAGE = 4          # 2×2 grid
BORDER_SIZE = 10             # Small borders
ENHANCE_SATURATION = 1.4     # Very vibrant
```

**Command:**
```bash
python batchprint.py ./property_photos listing.pdf
```

**Result:** Single PDF with 4 photos per page, perfect for MLS.

---

### Example 13: School Project

**Scenario:** Student needs to submit printed photos.

**Requirements:**
- Cheap (save ink/paper)
- Fast
- Acceptable quality

**Configuration:**
```python
FORMAT = "pdf"
SPLITS = 1
QUALITY = 70                 # Lower quality
TARGET_DPI = 150             # Draft
COLOR_SPACE = "grayscale"    # B&W (save ink)
IMAGES_PER_PAGE = 2          # 2 per page
ENHANCE_CONTRAST = 1.3       # Good for B&W
```

**Command:**
```bash
python batchprint.py ./project project.pdf
```

**Result:** Inexpensive, good-enough-quality PDF.

---

### Example 14: Instagram Archive

**Scenario:** Archive all Instagram photos.

**Configuration:**
```python
FORMAT = "pdf"
SPLITS = 50                  # Many small files
QUALITY = 75                 # Moderate (web photos)
TARGET_DPI = 150             # Web resolution
IMAGES_PER_PAGE = 6          # 3×2 grid
RANDOM_ORDER = True          # Mix it up
```

**Command:**
```bash
python batchprint.py ./instagram_export archive.pdf
```

**Result:** 50 PDFs with 6 photos per page, easy to browse.

---

## Workflow Diagrams

### Workflow 1: Home Printing

```
┌─────────────────┐
│  Your Photos    │
│  (./photos/)    │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  BatchPrint     │  • FORMAT = "pdf"
│  Processing     │  • COLOR_SPACE = "rgb"
│                 │  • ICC_PROFILE = "sRGB"
│                 │  • ENHANCE colors
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  PDF Files      │
│  (10 files)     │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  AltaLink C8235 │
│  Printer        │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  Beautiful      │
│  Prints! ✅     │
└─────────────────┘
```

### Workflow 2: Professional Photography

```
┌─────────────────┐
│  Camera         │
│  (Adobe RGB)    │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  Your Editing   │
│  (Lightroom)    │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  Export JPEG    │
│  (Adobe RGB)    │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  BatchPrint     │  • ICC_PROFILE = "AdobeRGB"
│  Processing     │  • QUALITY = 95
│                 │  • TARGET_DPI = 300
│                 │  • PRESERVE_EXIF = True
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  PDF Files      │
│  (Adobe RGB     │
│   embedded)     │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  Photo Lab      │
│  or Client      │
└─────────────────┘
```

### Workflow 3: Commercial Printing

```
┌─────────────────┐
│  Your Photos    │
│  (RGB)          │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  BatchPrint     │  • COLOR_SPACE = "cmyk"
│  RGB → CMYK     │  • CMYK_PROFILE = "GRACoL"
│  Conversion     │  • PDF_X_STANDARD = "PDF/X-4"
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  PDF/X-4 File   │
│  (CMYK)         │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  Print Shop     │
│  Preflight ✅   │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  Offset Press   │
│  (Magazine,     │
│   Brochure)     │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  Professional   │
│  Printed        │
│  Product ✅     │
└─────────────────┘
```

### Workflow 4: Color Management Flow

```
┌──────────────────────────────────────────────┐
│             INPUT IMAGE                       │
│  Camera → JPEG (usually sRGB or Adobe RGB)   │
└────────────────┬─────────────────────────────┘
                 │
                 ↓
┌──────────────────────────────────────────────┐
│         COLOR ENHANCEMENT                     │
│  • Saturation +30%                           │
│  • Contrast +10%                             │
│  • Sharpness +20%                            │
└────────────────┬─────────────────────────────┘
                 │
                 ↓
┌──────────────────────────────────────────────┐
│         ICC PROFILE APPLICATION               │
│  Source: Image's profile (or sRGB default)   │
│  Target: Your chosen profile                 │
│  Intent: Perceptual (preserve appearance)    │
└────────────────┬─────────────────────────────┘
                 │
                 ↓
┌──────────────────────────────────────────────┐
│         COLOR SPACE CONVERSION                │
│  RGB → RGB (if COLOR_SPACE = "rgb")         │
│  RGB → CMYK (if COLOR_SPACE = "cmyk")       │
│  RGB → Gray (if COLOR_SPACE = "grayscale")  │
└────────────────┬─────────────────────────────┘
                 │
                 ↓
┌──────────────────────────────────────────────┐
│         COMPRESSION & OUTPUT                  │
│  • JPEG compression (Q=85)                   │
│  • Embed ICC profile                         │
│  • Preserve EXIF (if enabled)                │
│  • Create PDF or DOCX                        │
└────────────────┬─────────────────────────────┘
                 │
                 ↓
┌──────────────────────────────────────────────┐
│         FINAL OUTPUT                          │
│  Print-ready file with:                      │
│  ✅ Accurate colors                          │
│  ✅ Vibrant appearance                       │
│  ✅ Professional quality                     │
└──────────────────────────────────────────────┘
```

---

## 🎯 Quick Decision Guide

### "Which configuration should I use?"

**Answer these questions:**

1. **Where are you printing?**
   - Home/Office → Use defaults ✅
   - Professional photo lab → Example 5 (Adobe RGB)
   - Commercial print shop → Example 8 or 9 (CMYK)

2. **What quality do you need?**
   - Maximum → QUALITY=95, DPI=600
   - Standard → QUALITY=85, DPI=300 ✅
   - Draft → QUALITY=70, DPI=150

3. **How many images?**
   - < 50 → SPLITS=1
   - 50-200 → SPLITS=10 ✅
   - > 200 → SPLITS=20-50

4. **What colors?**
   - Full color → COLOR_SPACE="rgb" ✅
   - Black & white → COLOR_SPACE="grayscale"
   - Commercial CMYK → COLOR_SPACE="cmyk"

**90% of users:** Just use the defaults! They're already optimized.

---

## 💡 Pro Tips from the Examples

1. **Start Simple**: Use defaults first, customize only if needed
2. **Test First**: Print one page before batch processing
3. **Ask Your Vendor**: Print shops know their requirements
4. **Match Your Workflow**: Adobe RGB users should use Adobe RGB
5. **Consider File Size**: Lower quality/DPI for email/web
6. **Preserve EXIF**: Useful for archival and copyright
7. **Use SPLITS**: Makes large batches manageable
8. **CMYK is Special**: Only use when required by print shop
9. **PDF/X is Optional**: Not needed for home/office printing
10. **sRGB is Safe**: Works 95% of the time

---

**All examples tested and verified! ✅**

**Questions?** See README.md or CONFIG_REFERENCE.md

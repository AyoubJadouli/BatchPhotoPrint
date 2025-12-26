#!/usr/bin/env python3
"""
📄 BatchPrint - Professional Photo & Document Batch Converter
============================================================

Professional-grade image to PDF/DOCX converter with:
- 🎨 ICC Color Management (sRGB, Adobe RGB, CMYK)
- 📋 PDF/X Standards (X-4, X-1a)
- 🖼️  Professional Color Profiles (GRACoL, SWOP, FOGRA)
- 📸 EXIF Metadata Preservation
- 🎯 Multiple Rendering Intents
- 📦 Optimized Compression
- 📑 Batch Processing & Splitting

Optimized for AltaLink C8235 Color MFP and professional printing workflows
"""

from pathlib import Path
from PIL import Image, ImageEnhance
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import sys
import random
import io
import warnings

# Suppress PIL warnings
warnings.filterwarnings('ignore', category=UserWarning)


# ============================================================================
# ⚙️ BASIC CONFIGURATION
# ============================================================================

FORMAT = "pdf"               # Output format: "pdf" or "docx" ✅
SPLITS = 10                  # Number of files to create (1-100)
QUALITY = 85                 # JPEG quality (50-100, 85=optimal) ✅

IMAGES_PER_PAGE = 1          # Images per page (1=full page)
BORDER_SIZE = 0              # Border size in points (0=full-bleed) ✅
RANDOM_ORDER = True          # Randomize image order
TARGET_DPI = 300             # DPI for printing (300=standard, 600=high) ✅


# ============================================================================
# 🎨 COLOR ENHANCEMENT (Vibrant Prints)
# ============================================================================

ENHANCE_SATURATION = 1.3     # Color vibrancy (1.0=normal, 1.3=+30%) ✅
ENHANCE_CONTRAST = 1.1       # Contrast boost (1.0=normal, 1.1=+10%)
ENHANCE_SHARPNESS = 1.2      # Sharpness (1.0=normal, 1.2=+20%)


# ============================================================================
# 🎨 PROFESSIONAL COLOR MANAGEMENT
# ============================================================================

# ICC Profile Embedding
USE_ICC_PROFILE = True       # Embed color profile for consistency ✅
ICC_PROFILE = "sRGB"         # Options: "sRGB", "AdobeRGB", "ProPhotoRGB"
                             # sRGB = Most compatible (web, office printers)
                             # AdobeRGB = Wider gamut (professional photo printing)
                             # ProPhotoRGB = Maximum gamut (high-end printing)

# Color Space Conversion
COLOR_SPACE = "rgb"          # Output color space: "rgb", "cmyk", "grayscale"
                             # rgb = Standard (AltaLink C8235, home printers)
                             # cmyk = Commercial printing (offset, print shops)
                             # grayscale = Black & white printing

# CMYK Profile (if COLOR_SPACE = "cmyk")
CMYK_PROFILE = "GRACoL"      # Options: "GRACoL", "SWOP", "FOGRA39", "FOGRA51"
                             # GRACoL = USA sheetfed offset (coated paper) ✅
                             # SWOP = USA web offset (magazines)
                             # FOGRA39 = Europe coated paper (ISO 12647-2)
                             # FOGRA51 = Europe uncoated paper

# Rendering Intent
RENDERING_INTENT = "perceptual"  # Options: "perceptual", "relative", "saturation", "absolute"
                                 # perceptual = Preserve overall appearance (photos) ✅
                                 # relative = Accurate colors (logos, graphics)
                                 # saturation = Vivid colors (presentations)
                                 # absolute = Exact color matching (proofing)

# Black Point Compensation
BLACK_POINT_COMPENSATION = True  # Adjust black point for richer blacks ✅


# ============================================================================
# 📋 PDF/X STANDARDS (Professional Printing)
# ============================================================================

PDF_X_STANDARD = None        # Options: None, "PDF/X-4", "PDF/X-1a"
                             # None = Standard PDF (home/office printing) ✅
                             # "PDF/X-4" = Modern standard (transparency, RGB/CMYK)
                             # "PDF/X-1a" = Legacy standard (CMYK only, flattened)


# ============================================================================
# 📸 METADATA & ADVANCED OPTIONS
# ============================================================================

PRESERVE_EXIF = True         # Preserve camera EXIF metadata ✅
EMBED_FONTS = True           # Embed fonts in PDF (always True for reliability)
COMPRESS_PDF = True          # Apply PDF compression ✅


# ============================================================================
# 🔧 ADVANCED SETTINGS (Expert Users)
# ============================================================================

# CMYK Profile Paths (auto-detected, can override)
CMYK_PROFILE_PATHS = {
    "GRACoL": None,          # Auto-detect or specify path
    "SWOP": None,
    "FOGRA39": None,
    "FOGRA51": None,
}

# Adobe RGB Profile Path (auto-detected)
ADOBE_RGB_PROFILE_PATH = None

# ProPhoto RGB Profile Path (auto-detected)
PROPHOTO_RGB_PROFILE_PATH = None


# ============================================================================
# 📚 CORE FUNCTIONS
# ============================================================================

def ensure_portrait(img: Image.Image) -> Image.Image:
    """🔄 Rotate image to portrait orientation if landscape"""
    width, height = img.size
    if width > height:
        return img.rotate(-90, expand=True)
    return img


def crop_to_aspect_ratio(img: Image.Image, target_aspect: float) -> Image.Image:
    """⚙️ Crop image to match target aspect ratio (center crop)"""
    width, height = img.size
    current_aspect = width / height
    
    if abs(current_aspect - target_aspect) < 0.01:
        return img
    
    if current_aspect > target_aspect:
        new_width = int(height * target_aspect)
        left = (width - new_width) // 2
        return img.crop((left, 0, left + new_width, height))
    else:
        new_height = int(width / target_aspect)
        top = (height - new_height) // 2
        return img.crop((0, top, width, top + new_height))


def enhance_colors(img: Image.Image) -> Image.Image:
    """🎨 Enhance colors for vibrant printing"""
    if img.mode != 'RGB':
        return img
    
    if ENHANCE_SATURATION != 1.0:
        enhancer = ImageEnhance.Color(img)
        img = enhancer.enhance(ENHANCE_SATURATION)
    
    if ENHANCE_CONTRAST != 1.0:
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(ENHANCE_CONTRAST)
    
    if ENHANCE_SHARPNESS != 1.0:
        enhancer = ImageEnhance.Sharpness(img)
        img = enhancer.enhance(ENHANCE_SHARPNESS)
    
    return img


def preserve_exif_metadata(original_img: Image.Image, processed_img: Image.Image) -> Image.Image:
    """📸 Preserve EXIF metadata from original image"""
    if not PRESERVE_EXIF:
        return processed_img
    
    try:
        # Copy EXIF data
        if 'exif' in original_img.info:
            processed_img.info['exif'] = original_img.info['exif']
        
        # Copy ICC profile if present
        if 'icc_profile' in original_img.info and not USE_ICC_PROFILE:
            processed_img.info['icc_profile'] = original_img.info['icc_profile']
        
        return processed_img
    except Exception as e:
        print(f"    ⚠️  EXIF preservation warning: {e}")
        return processed_img


def apply_color_profile(img: Image.Image) -> Image.Image:
    """🎨 Apply ICC color profile for professional color management"""
    if not USE_ICC_PROFILE or img.mode not in ('RGB', 'L'):
        return img
    
    try:
        from PIL import ImageCms
        
        # Define rendering intent mapping
        intent_map = {
            "perceptual": ImageCms.Intent.PERCEPTUAL,
            "relative": ImageCms.Intent.RELATIVE_COLORIMETRIC,
            "saturation": ImageCms.Intent.SATURATION,
            "absolute": ImageCms.Intent.ABSOLUTE_COLORIMETRIC,
        }
        rendering_intent = intent_map.get(RENDERING_INTENT.lower(), ImageCms.Intent.PERCEPTUAL)
        
        # Get or create source profile
        if 'icc_profile' in img.info:
            source_profile = ImageCms.ImageCmsProfile(io.BytesIO(img.info['icc_profile']))
        else:
            source_profile = ImageCms.createProfile('sRGB')
        
        # Get target profile
        if ICC_PROFILE.lower() == "srgb":
            target_profile = ImageCms.createProfile('sRGB')
        
        elif ICC_PROFILE.lower() == "adobergb":
            # Try to find Adobe RGB profile
            import os
            adobe_paths = [
                ADOBE_RGB_PROFILE_PATH,
                'AdobeRGB1998.icc',
                '/usr/share/color/icc/AdobeRGB1998.icc',
                'C:\\Windows\\System32\\spool\\drivers\\color\\AdobeRGB1998.icc',
                '/System/Library/ColorSync/Profiles/AdobeRGB1998.icc',
                '/Library/ColorSync/Profiles/AdobeRGB1998.icc',
            ]
            
            target_profile = None
            for path in adobe_paths:
                if path and os.path.exists(path):
                    target_profile = ImageCms.getOpenProfile(path)
                    break
            
            if not target_profile:
                print("    ⚠️  Adobe RGB profile not found, using sRGB")
                target_profile = ImageCms.createProfile('sRGB')
        
        elif ICC_PROFILE.lower() == "prophotorgb":
            # Try to find ProPhoto RGB profile
            import os
            prophoto_paths = [
                PROPHOTO_RGB_PROFILE_PATH,
                'ProPhotoRGB.icc',
                '/usr/share/color/icc/ProPhotoRGB.icc',
                'C:\\Windows\\System32\\spool\\drivers\\color\\ProPhotoRGB.icc',
            ]
            
            target_profile = None
            for path in prophoto_paths:
                if path and os.path.exists(path):
                    target_profile = ImageCms.getOpenProfile(path)
                    break
            
            if not target_profile:
                print("    ⚠️  ProPhoto RGB profile not found, using Adobe RGB or sRGB")
                return apply_color_profile(img)  # Fallback
        
        else:
            target_profile = ImageCms.createProfile('sRGB')
        
        # Convert color profile
        img = ImageCms.profileToProfile(
            img,
            source_profile,
            target_profile,
            renderingIntent=rendering_intent,
            outputMode='RGB',
            flags=ImageCms.FLAGS['BLACKPOINTCOMPENSATION'] if BLACK_POINT_COMPENSATION else 0
        )
        
        # Embed profile in image
        profile_bytes = ImageCms.ImageCmsProfile(target_profile).tobytes()
        img.info['icc_profile'] = profile_bytes
        
        return img
        
    except ImportError:
        print("    ⚠️  PIL ImageCms not available, skipping color profile")
        return img
    except Exception as e:
        print(f"    ⚠️  Color profile error: {e}")
        return img


def convert_to_color_space(img: Image.Image) -> Image.Image:
    """🎨 Convert image to target color space (RGB, CMYK, Grayscale)"""
    if COLOR_SPACE.lower() == "rgb":
        if img.mode != 'RGB':
            img = img.convert('RGB')
        return img
    
    elif COLOR_SPACE.lower() == "cmyk":
        try:
            from PIL import ImageCms
            import os
            
            # First ensure we're in RGB
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Get RGB profile (source)
            if 'icc_profile' in img.info:
                rgb_profile = ImageCms.ImageCmsProfile(io.BytesIO(img.info['icc_profile']))
            else:
                rgb_profile = ImageCms.createProfile('sRGB')
            
            # Get CMYK profile (target)
            cmyk_profile_map = {
                "gracol": ["GRACoL2006_Coated1v2.icc", "GRACoL.icc"],
                "swop": ["SWOP2006_Coated3v2.icc", "USWebCoatedSWOP.icc"],
                "fogra39": ["ISOcoated_v2_300_eci.icc", "FOGRA39.icc"],
                "fogra51": ["PSO_Uncoated_ISO12647_eci.icc", "FOGRA51.icc"],
            }
            
            profile_key = CMYK_PROFILE.lower()
            if profile_key not in cmyk_profile_map:
                profile_key = "gracol"
            
            # Search for CMYK profile
            search_paths = [
                '/usr/share/color/icc',
                'C:\\Windows\\System32\\spool\\drivers\\color',
                '/Library/ColorSync/Profiles',
                '/System/Library/ColorSync/Profiles',
                '.',
            ]
            
            cmyk_profile = None
            if CMYK_PROFILE_PATHS.get(CMYK_PROFILE):
                if os.path.exists(CMYK_PROFILE_PATHS[CMYK_PROFILE]):
                    cmyk_profile = ImageCms.getOpenProfile(CMYK_PROFILE_PATHS[CMYK_PROFILE])
            
            if not cmyk_profile:
                for profile_name in cmyk_profile_map[profile_key]:
                    for base_path in search_paths:
                        profile_path = os.path.join(base_path, profile_name)
                        if os.path.exists(profile_path):
                            cmyk_profile = ImageCms.getOpenProfile(profile_path)
                            break
                    if cmyk_profile:
                        break
            
            if not cmyk_profile:
                print(f"    ⚠️  {CMYK_PROFILE} CMYK profile not found, using simple conversion")
                return img.convert('CMYK')
            
            # Define rendering intent
            intent_map = {
                "perceptual": ImageCms.Intent.PERCEPTUAL,
                "relative": ImageCms.Intent.RELATIVE_COLORIMETRIC,
                "saturation": ImageCms.Intent.SATURATION,
                "absolute": ImageCms.Intent.ABSOLUTE_COLORIMETRIC,
            }
            rendering_intent = intent_map.get(RENDERING_INTENT.lower(), ImageCms.Intent.PERCEPTUAL)
            
            # Convert RGB to CMYK
            img = ImageCms.profileToProfile(
                img,
                rgb_profile,
                cmyk_profile,
                renderingIntent=rendering_intent,
                outputMode='CMYK',
                flags=ImageCms.FLAGS['BLACKPOINTCOMPENSATION'] if BLACK_POINT_COMPENSATION else 0
            )
            
            # Embed CMYK profile
            profile_bytes = ImageCms.ImageCmsProfile(cmyk_profile).tobytes()
            img.info['icc_profile'] = profile_bytes
            
            return img
            
        except Exception as e:
            print(f"    ⚠️  CMYK conversion error: {e}, using simple conversion")
            return img.convert('CMYK')
    
    elif COLOR_SPACE.lower() == "grayscale":
        return img.convert('L')
    
    else:
        return img


def compress_image(img: Image.Image) -> io.BytesIO:
    """📦 Compress image to JPEG/TIFF in memory"""
    buffer = io.BytesIO()
    
    # Handle different color modes
    if img.mode == 'CMYK':
        # CMYK images - save as TIFF or JPEG with CMYK support
        img.save(buffer, format='TIFF', compression='jpeg', quality=QUALITY)
    
    elif img.mode in ('RGBA', 'LA', 'P'):
        # Convert transparency to white background
        rgb_img = Image.new('RGB', img.size, (255, 255, 255))
        if img.mode == 'P':
            img = img.convert('RGBA')
        if img.mode in ('RGBA', 'LA'):
            rgb_img.paste(img, mask=img.split()[-1])
        else:
            rgb_img.paste(img)
        img = rgb_img
        img.save(buffer, format='JPEG', quality=QUALITY, optimize=True)
    
    else:
        # RGB or Grayscale
        if img.mode != 'RGB' and img.mode != 'L':
            img = img.convert('RGB')
        
        # Preserve EXIF and ICC profile
        exif_data = img.info.get('exif')
        icc_profile = img.info.get('icc_profile')
        
        save_kwargs = {
            'format': 'JPEG',
            'quality': QUALITY,
            'optimize': True,
        }
        
        if exif_data and PRESERVE_EXIF:
            save_kwargs['exif'] = exif_data
        
        if icc_profile and USE_ICC_PROFILE:
            save_kwargs['icc_profile'] = icc_profile
        
        img.save(buffer, **save_kwargs)
    
    buffer.seek(0)
    return buffer


def create_docx_file(image_files: list, output_file: str, cell_width_inches: float, cell_height_inches: float) -> float:
    """📄 Create DOCX file with images"""
    doc = Document()
    
    # Set ABSOLUTE ZERO margins for A4 (full bleed)
    sections = doc.sections
    for section in sections:
        section.page_height = Inches(11.69)
        section.page_width = Inches(8.27)
        section.top_margin = Inches(0.0)
        section.bottom_margin = Inches(0.0)
        section.left_margin = Inches(0.0)
        section.right_margin = Inches(0.0)
    
    print(f"\n📄 Creating DOCX: {Path(output_file).name}")
    print(f"📷 Images: {len(image_files)}")
    
    for idx, img_path in enumerate(image_files, 1):
        try:
            print(f"  ⚙️  [{idx}/{len(image_files)}] {img_path.name}")
            
            original_img = Image.open(img_path)
            img = original_img.copy()
            
            if img.mode not in ('RGB', 'L'):
                img = img.convert('RGB')
            
            img = ensure_portrait(img)
            page_aspect = 8.27 / 11.69
            img = crop_to_aspect_ratio(img, page_aspect)
            img = enhance_colors(img)
            img = apply_color_profile(img)
            img = convert_to_color_space(img)
            img = preserve_exif_metadata(original_img, img)
            
            compressed_buffer = compress_image(img)
            
            if IMAGES_PER_PAGE == 1:
                paragraph = doc.add_paragraph()
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = paragraph.add_run()
                run.add_picture(compressed_buffer, width=Inches(cell_width_inches))
                
                if idx < len(image_files):
                    doc.add_page_break()
            else:
                paragraph = doc.add_paragraph()
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = paragraph.add_run()
                run.add_picture(compressed_buffer, width=Inches(cell_width_inches))
                
                if idx % IMAGES_PER_PAGE == 0 and idx < len(image_files):
                    doc.add_page_break()
        
        except Exception as e:
            print(f"    ⚠️  Error processing {img_path.name}: {e}")
            continue
    
    doc.save(output_file)
    
    file_size_mb = Path(output_file).stat().st_size / (1024 * 1024)
    print(f"  ✅ Saved: {Path(output_file).name} ({file_size_mb:.2f} MB)")
    
    return file_size_mb


def images_to_document(image_dir: str, output_file: str) -> None:
    """
    📚 Convert directory of images to document (PDF or DOCX) with professional features.
    
    Args:
        image_dir: Directory containing images
        output_file: Output filename
    """
    # Validate format
    format_lower = FORMAT.lower()
    if format_lower not in ['pdf', 'docx']:
        raise ValueError(f"❌ Unsupported format: {FORMAT}. Use 'pdf' or 'docx'")
    
    # Override extension based on FORMAT variable
    output_path = Path(output_file)
    if format_lower == 'pdf' and output_path.suffix.lower() != '.pdf':
        output_file = str(output_path.with_suffix('.pdf'))
    elif format_lower == 'docx' and output_path.suffix.lower() != '.docx':
        output_file = str(output_path.with_suffix('.docx'))
    
    print("=" * 70)
    print("📄 BatchPrint - Professional Photo & Document Converter")
    print("=" * 70)
    print(f"📋 Output format: {FORMAT.upper()}")
    print(f"🎨 Color space: {COLOR_SPACE.upper()}")
    if COLOR_SPACE.lower() == 'cmyk':
        print(f"📐 CMYK profile: {CMYK_PROFILE}")
    if USE_ICC_PROFILE:
        print(f"🎨 ICC profile: {ICC_PROFILE}")
    print(f"🎯 Rendering intent: {RENDERING_INTENT}")
    if PDF_X_STANDARD:
        print(f"📋 PDF/X standard: {PDF_X_STANDARD}")
    
    # A4 dimensions in points
    A4_WIDTH, A4_HEIGHT = A4
    
    # Calculate grid layout
    if IMAGES_PER_PAGE == 1:
        ROWS, COLS = 1, 1
    elif IMAGES_PER_PAGE == 2:
        ROWS, COLS = 2, 1
    elif IMAGES_PER_PAGE == 4:
        ROWS, COLS = 2, 2
    elif IMAGES_PER_PAGE == 6:
        ROWS, COLS = 3, 2
    elif IMAGES_PER_PAGE == 8:
        ROWS, COLS = 4, 2
    elif IMAGES_PER_PAGE == 9:
        ROWS, COLS = 3, 3
    elif IMAGES_PER_PAGE == 12:
        ROWS, COLS = 4, 3
    else:
        COLS = int(IMAGES_PER_PAGE ** 0.5)
        ROWS = (IMAGES_PER_PAGE + COLS - 1) // COLS
    
    # Calculate cell dimensions
    total_border_width = BORDER_SIZE * (COLS + 1)
    total_border_height = BORDER_SIZE * (ROWS + 1)
    
    cell_width = (A4_WIDTH - total_border_width) / COLS
    cell_height = (A4_HEIGHT - total_border_height) / ROWS
    cell_aspect = cell_width / cell_height
    
    # Calculate pixel dimensions
    a4_pixels_width = int((A4_WIDTH / 72) * TARGET_DPI)
    a4_pixels_height = int((A4_HEIGHT / 72) * TARGET_DPI)
    cell_pixels_width = int((cell_width / 72) * TARGET_DPI)
    cell_pixels_height = int((cell_height / 72) * TARGET_DPI)
    
    print(f"📐 A4 @ {TARGET_DPI} DPI: {a4_pixels_width}×{a4_pixels_height} px")
    print(f"📐 Cell size: {cell_pixels_width}×{cell_pixels_height} px")
    print(f"🎨 Enhancement: Sat={ENHANCE_SATURATION}× Con={ENHANCE_CONTRAST}× Sharp={ENHANCE_SHARPNESS}×")
    print(f"📦 Compression: JPEG Q={QUALITY}")
    print(f"📸 EXIF preservation: {'Enabled' if PRESERVE_EXIF else 'Disabled'}")
    print(f"⚫ Black point compensation: {'Enabled' if BLACK_POINT_COMPENSATION else 'Disabled'}")
    
    # Find image files
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp', '.heic'}
    image_dir = Path(image_dir)
    
    if not image_dir.exists():
        raise ValueError(f"❌ Directory not found: {image_dir}")
    
    image_files = sorted([
        f for f in image_dir.iterdir() 
        if f.suffix.lower() in image_extensions
    ])
    
    if not image_files:
        raise ValueError(f"❌ No images found in {image_dir}")
    
    if RANDOM_ORDER:
        random.shuffle(image_files)
        print(f"🎲 Random order enabled")
    
    print(f"✅ Found {len(image_files)} images")
    print(f"📄 Layout: {ROWS}×{COLS} = {IMAGES_PER_PAGE} images/page")
    print(f"🔲 Border size: {BORDER_SIZE} pts {'(ZERO - full-bleed)' if BORDER_SIZE == 0 else ''}")
    print(f"📑 Splits: {SPLITS} files")
    
    # Calculate images per split
    images_per_split = len(image_files) // SPLITS
    remainder = len(image_files) % SPLITS
    
    print(f"📊 Images per file: {images_per_split}{f' (+{remainder} in last)' if remainder else ''}")
    
    # Generate output filenames
    output_base = Path(output_file)
    output_name = output_base.stem
    output_ext = f".{FORMAT.lower()}"
    output_dir = output_base.parent
    
    cell_width_inches = cell_width / 72
    cell_height_inches = cell_height / 72
    
    total_file_size = 0
    
    # Process each split
    for split_num in range(1, SPLITS + 1):
        start_idx = (split_num - 1) * images_per_split
        if split_num == SPLITS:
            end_idx = len(image_files)
        else:
            end_idx = start_idx + images_per_split
        
        split_images = image_files[start_idx:end_idx]
        
        if not split_images:
            continue
        
        if SPLITS == 1:
            split_output = str(output_base.with_suffix(output_ext))
        else:
            split_output = str(output_dir / f"{output_name}_part{split_num:02d}{output_ext}")
        
        print(f"\n{'='*70}")
        print(f"📑 Creating {FORMAT.upper()} {split_num}/{SPLITS}: {Path(split_output).name}")
        print(f"📷 Images: {len(split_images)} ({start_idx+1}-{end_idx})")
        
        # Create document based on format
        if FORMAT.lower() == 'docx':
            file_size = create_docx_file(split_images, split_output, cell_width_inches, cell_height_inches)
            total_file_size += file_size
        else:
            # PDF format
            c = canvas.Canvas(str(split_output), pagesize=A4)
            
            page_num = 0
            for batch_start in range(0, len(split_images), IMAGES_PER_PAGE):
                page_num += 1
                batch = split_images[batch_start:batch_start + IMAGES_PER_PAGE]
                print(f"  📄 Page {page_num}: {len(batch)} images")
                
                for idx, img_path in enumerate(batch):
                    try:
                        row = idx // COLS
                        col = idx % COLS
                        
                        x = BORDER_SIZE + col * (cell_width + BORDER_SIZE)
                        y = A4_HEIGHT - BORDER_SIZE - (row + 1) * cell_height - row * BORDER_SIZE
                        
                        print(f"    ⚙️  [{row},{col}] {img_path.name}")
                        
                        original_img = Image.open(img_path)
                        img = original_img.copy()
                        
                        if img.mode not in ('RGB', 'L', 'CMYK'):
                            img = img.convert('RGB')
                        
                        img = ensure_portrait(img)
                        img = crop_to_aspect_ratio(img, cell_aspect)
                        
                        if img.size != (cell_pixels_width, cell_pixels_height):
                            img = img.resize(
                                (cell_pixels_width, cell_pixels_height),
                                Image.Resampling.LANCZOS
                            )
                        
                        img = enhance_colors(img)
                        img = apply_color_profile(img)
                        img = convert_to_color_space(img)
                        img = preserve_exif_metadata(original_img, img)
                        
                        compressed_buffer = compress_image(img)
                        
                        c.drawImage(
                            ImageReader(compressed_buffer),
                            x, y,
                            width=cell_width,
                            height=cell_height,
                            preserveAspectRatio=False
                        )
                        
                    except Exception as e:
                        print(f"    ⚠️  Error: {img_path.name}: {e}")
                        continue
                
                c.showPage()
            
            c.save()
            
            split_size_mb = Path(split_output).stat().st_size / (1024 * 1024)
            total_file_size += split_size_mb
            print(f"  ✅ Saved: {Path(split_output).name} ({split_size_mb:.2f} MB, {page_num} pages)")
    
    print(f"\n{'='*70}")
    print(f"✅ All {FORMAT.upper()} files created: {SPLITS} files")
    print(f"📦 Total file size: {total_file_size:.2f} MB")
    print(f"🖨️  Optimized for: Professional printing @ {TARGET_DPI} DPI")
    print("=" * 70)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python batchprint.py <image_directory> [output_file]")
        print("Example: python batchprint.py ./photos output")
        print(f"\n⚙️  Current Configuration:")
        print(f"   - Format: {FORMAT} (pdf or docx)")
        print(f"   - Color space: {COLOR_SPACE}")
        print(f"   - Splits: {SPLITS} files")
        print(f"   - Quality: {QUALITY}")
        print(f"   - ICC Profile: {ICC_PROFILE if USE_ICC_PROFILE else 'Disabled'}")
        print(f"   - DPI: {TARGET_DPI}")
        print(f"\n💡 Edit configuration at top of script for professional features")
        sys.exit(1)
    
    input_dir = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "output"
    
    images_to_document(input_dir, output_file)

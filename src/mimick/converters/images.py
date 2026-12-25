"""
Image Converter — Pillow-based
==============================

Handles all image ↔ image conversions supported by Pillow:
JPEG, PNG, WebP, TIFF, BMP, GIF, ICO, HEIC (with pillow-heif), etc.

Quality/options are passed via **options dict from CLI.
"""

from pathlib import Path
from PIL import Image
from mimick.converters import register_conversion, ConverterFn

# ---------------------------------------------------------------------------
# SUPPORTED IMAGE EXTENSIONS (Pillow native)
# ---------------------------------------------------------------------------
# Add more here if Pillow supports them; registration below uses this set.
IMAGE_EXTS = {
    ".jpg", ".jpeg", ".png", ".webp", ".tiff", ".tif",
    ".bmp", ".gif", ".ico", ".heic", ".heif", ".avif",
}

# PDF is special: Pillow can SAVE as PDF but not READ multi-page PDFs
# We'll register image → PDF only (not PDF → image)
PDF_EXTS = {".pdf"}

# ---------------------------------------------------------------------------
# CORE CONVERSION FUNCTION
# ---------------------------------------------------------------------------
def _convert_image(input_path: Path, output_path: Path, **options) -> None:
    """
    Generic image → image conversion using Pillow.

    Options (all optional):
        quality: int (1-100) — for lossy formats (JPEG, WebP)
        optimize: bool — enable optimization (PNG, JPEG)
        dpi: tuple[int, int] — set DPI metadata
        background: str — hex color for transparency flattening (e.g., "#FFFFFF")
        keep_exif: bool — preserve EXIF data (default: True)
    """
    quality = options.get("quality", 90)
    optimize = options.get("optimize", True)
    dpi = options.get("dpi")
    background = options.get("background")
    keep_exif = options.get("keep_exif", True)

    with Image.open(input_path) as img:
        # Handle transparency: flatten onto background color if target doesn't support alpha.
        # When no --background is given, default to white so RGBA→JPG etc. never crashes.
        target_ext = output_path.suffix.lower()
        target_no_alpha = target_ext in (".jpg", ".jpeg", ".bmp", ".ico")
        needs_flatten = (
            img.mode in ("RGBA", "LA", "P")
            and target_no_alpha
        )

        if needs_flatten:
            # Create background layer and composite
            bg_color = background if background else "#FFFFFF"
            bg = Image.new("RGB", img.size, bg_color)
            if img.mode == "P":
                img = img.convert("RGBA")
            bg.paste(img, mask=img.split()[-1] if img.mode in ("RGBA", "LA") else None)
            img = bg
        elif img.mode == "P" and target_ext not in (".gif", ".png"):
            # Palette mode needs conversion for most formats
            img = img.convert("RGBA")

        # Prepare save kwargs
        save_kwargs = {"optimize": optimize}

        if target_ext in (".jpg", ".jpeg", ".webp"):
            save_kwargs["quality"] = quality
            if target_ext == ".webp":
                save_kwargs["method"] = 6  # Best compression

        if dpi:
            save_kwargs["dpi"] = dpi

        if keep_exif and "exif" in img.info:
            save_kwargs["exif"] = img.info["exif"]

        # Save
        img.save(output_path, **save_kwargs)


# ---------------------------------------------------------------------------
# REGISTER ALL IMAGE ↔ IMAGE PAIRS
# ---------------------------------------------------------------------------
# This double-loop registers every combination (N² pairs).
# For 10 formats = 100 entries. Fine for images; for docs we'd be selective.
for src in IMAGE_EXTS:
    for dst in IMAGE_EXTS:
        if src != dst:
            register_conversion(src, dst)(_convert_image)

# Identity conversion (copy) — useful for "mimick file.jpg file.jpg" to strip metadata / re-encode
for ext in IMAGE_EXTS:
    register_conversion(ext, ext)(_convert_image)

# ---------------------------------------------------------------------------
# IMAGE → PDF (Pillow supports saving as PDF)
# ---------------------------------------------------------------------------
# Only one-way: image → PDF (not PDF → image, that needs PyMuPDF)
for src in IMAGE_EXTS:
    for dst in PDF_EXTS:
        register_conversion(src, dst)(_convert_image)
"""
Converter Registry — The Extensibility Heart
=============================================

HOW TO ADD A NEW FORMAT:
------------------------
1. Create a new file in converters/ (e.g., pdf.py, office.py)
2. Define a function: convert(input_path, output_path, **options) -> None
3. Register it here in SUPPORTED_CONVERSIONS dict

The registry maps: (source_ext, target_ext) -> converter_function

Example for adding PDF support later:
    from .pdf import convert_pdf_to_images, merge_pdfs
    SUPPORTED_CONVERSIONS[(".pdf", ".png")] = convert_pdf_to_images
    SUPPORTED_CONVERSIONS[(".pdf", ".jpg")] = convert_pdf_to_images
    SUPPORTED_CONVERSIONS[(".pdf", ".pdf")] = merge_pdfs  # special case
"""

from pathlib import Path
from typing import Callable

# Type alias for clarity: converter functions take input_path, output_path, **options
ConverterFn = Callable[[Path, Path, dict], None]

# ---------------------------------------------------------------------------
# REGISTRY: (source_extension, target_extension) -> converter_function
# ---------------------------------------------------------------------------
# Extensions MUST include the dot (".jpg", ".png") and be lowercase.
# The CLI normalizes extensions before lookup.
SUPPORTED_CONVERSIONS: dict[tuple[str, str], ConverterFn] = {}

def register_conversion(src_ext: str, dst_ext: str) -> Callable[[ConverterFn], ConverterFn]:
    """
    Decorator to register a converter function.

    Usage in a converter module:
        @register_conversion(".jpg", ".png")
        def jpg_to_png(input_path, output_path, **options):
            ...

    This keeps registration declarative and next to the implementation.
    """
    def decorator(fn: ConverterFn) -> ConverterFn:
        key = (src_ext.lower(), dst_ext.lower())
        if key in SUPPORTED_CONVERSIONS:
            raise ValueError(f"Duplicate registration for {key}")
        SUPPORTED_CONVERSIONS[key] = fn
        return fn
    return decorator


def get_converter(src_ext: str, dst_ext: str) -> ConverterFn | None:
    """Look up a converter for the given extension pair."""
    return SUPPORTED_CONVERSIONS.get((src_ext.lower(), dst_ext.lower()))


def list_supported() -> list[tuple[str, str]]:
    """Return all registered (source, target) pairs for --help display."""
    return sorted(SUPPORTED_CONVERSIONS.keys())


# ---------------------------------------------------------------------------
# AUTO-IMPORT CONVERTER MODULES TO TRIGGER REGISTRATION
# ---------------------------------------------------------------------------
# Add new converter modules here to activate them.
# The @register_conversion decorators run on import.
from mimick.converters import images  # noqa: F401
from mimick.converters import office  # noqa: F401
# from . import pdf   # noqa: F401  <-- uncomment when adding PDF support
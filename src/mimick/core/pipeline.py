"""
Conversion Pipeline — Orchestrates the Conversion
=================================================

Responsibilities:
- Validate input/output paths
- Detect extensions and look up converter
- Execute converter with error handling
- Secure temp file handling (future-proofing)
"""

from pathlib import Path
from typing import Any
from mimick.converters import get_converter, list_supported, ConverterFn

class ConversionError(Exception):
    """Raised when conversion fails — wraps underlying error with context."""
    def __init__(self, message: str, source: Path | None = None, target: Path | None = None):
        self.source = source
        self.target = target
        super().__init__(message)


def convert(
    input_path: Path,
    output_path: Path,
    **options: Any
) -> None:
    """
    Main conversion entry point.

    Args:
        input_path: Source file (must exist). Relative or absolute paths both work.
        output_path: Destination file (parent dir must exist). Relative or absolute paths both work.
        **options: Passed through to converter (quality, dpi, etc.)

    Raises:
        ConversionError: If conversion is unsupported or fails
    """
    # --- Resolve to absolute paths so relative and absolute both work consistently ---
    input_path = input_path.resolve()
    output_path = output_path.resolve()

    # --- Validate input ---
    if not input_path.exists():
        raise ConversionError(f"Input file not found: {input_path}", source=input_path)
    if not input_path.is_file():
        raise ConversionError(f"Input is not a file: {input_path}", source=input_path)

    # --- Normalize extensions (lowercase, with dot) ---
    src_ext = input_path.suffix.lower()
    dst_ext = output_path.suffix.lower()

    if not src_ext or not dst_ext:
        raise ConversionError(
            "Both input and output must have file extensions",
            source=input_path, target=output_path
        )

    # --- Look up converter ---
    converter: ConverterFn | None = get_converter(src_ext, dst_ext)
    if converter is None:
        supported = list_supported()
        raise ConversionError(
            f"No converter for {src_ext} → {dst_ext}. "
            f"Supported: {', '.join(f'{s}→{t}' for s, t in supported)}",
            source=input_path, target=output_path
        )

    # --- Ensure output directory exists ---
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # --- Execute conversion ---
    try:
        converter(input_path, output_path, **options)
    except Exception as e:
        raise ConversionError(
            f"Conversion failed: {e}",
            source=input_path, target=output_path
        ) from e


def get_supported_formats() -> list[tuple[str, str]]:
    """Return list of (source_ext, target_ext) tuples for CLI help."""
    return list_supported()
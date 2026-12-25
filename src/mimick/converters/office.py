"""
Office Converter — LibreOffice Headless
=======================================

Converts Office documents (DOCX, XLSX, PPTX, ODT, etc.) to PDF
using LibreOffice in headless mode.

REQUIRES: LibreOffice installed and `soffice` available in PATH.

Install LibreOffice from https://libreoffice.org/download/ for your operating system.
"""

from pathlib import Path
import subprocess
import shutil
from mimick.converters import register_conversion, ConverterFn

# ---------------------------------------------------------------------------
# SUPPORTED OFFICE EXTENSIONS
# ---------------------------------------------------------------------------
OFFICE_EXTS = {
    # Word
    ".docx", ".doc", ".docm", ".dotx", ".dotm", ".odt", ".rtf",
    # Excel
    ".xlsx", ".xls", ".xlsm", ".xlsb", ".ods", ".csv",
    # PowerPoint
    ".pptx", ".ppt", ".pptm", ".ppsx", ".ppsm", ".odp",
    # Other
    ".odg", ".odf", ".sxw", ".stw",
}

PDF_EXTS = {".pdf"}


def _find_soffice() -> str | None:
    """Find LibreOffice executable."""
    candidates = [
        "soffice",  # In PATH (Linux/macOS)
        "soffice.exe",  # In PATH (Windows)
        "/usr/bin/soffice",
        "/usr/local/bin/soffice",
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
    ]
    for c in candidates:
        if shutil.which(c) or Path(c).exists():
            return c
    return None


def _convert_office_to_pdf(input_path: Path, output_path: Path, **options) -> None:
    """
    Convert office document to PDF using LibreOffice headless.

    Options:
        timeout: int — seconds to wait (default: 120)
    """
    soffice = _find_soffice()
    if not soffice:
        raise RuntimeError(
            "LibreOffice not found. Visit https://libreoffice.org/download/ to install LibreOffice."
        )

    timeout = options.get("timeout", 120)

    # LibreOffice writes to the same directory as input by default
    # Use --outdir to control output location
    output_dir = output_path.parent
    output_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        soffice,
        "--headless",
        "--nologo",
        "--norestore",
        "--convert-to", "pdf",
        "--outdir", str(output_dir),
        str(input_path),
    ]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        if result.returncode != 0:
            raise RuntimeError(f"LibreOffice failed: {result.stderr}")

        # LibreOffice names output as input_name.pdf in outdir
        expected = output_dir / (input_path.stem + ".pdf")
        if expected != output_path:
            # Move to requested output path
            expected.replace(output_path)

    except subprocess.TimeoutExpired:
        raise RuntimeError(f"Conversion timed out after {timeout}s")


# ---------------------------------------------------------------------------
# REGISTER OFFICE → PDF
# ---------------------------------------------------------------------------
for src in OFFICE_EXTS:
    for dst in PDF_EXTS:
        register_conversion(src, dst)(_convert_office_to_pdf)
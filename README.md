# mimick-transform

**This Project is still under development and may not work at a time, it is under development.⚠️ You need Python installed first: `pip` comes with Python, so if you just bought a new PC and haven't installed Python yet, `pip install mimick-transform` won't work. Download and install Python from [python.org](https://www.python.org/) first, then run the install command above.**

Convert files on your machine with zero network calls. Your documents never leave your computer.

---

## Install ✅

**The package is published to PyPI, so `pip install mimick-transform` works!**

### Option 1: Install from PyPI (Recommended — easiest)

# From anywhere with internet
pip install mimick-transform

#or

pip install mimick-transform==0.1.0

# Or with pipx (creates isolated environment)
pipx install mimick-transform

# Or with uv (tool install)
uv tool install mimick-transform
```


### Option 2: Install from Source (If you want the latest development version)

```bash
# 1. Clone the repository
git clone https://github.com/TapuRoy007/Mimick-Transform
cd mimick-transform

# 2. Install in editable mode (development — changes reflected immediately)
pip install -e .

# 3. Test it works
mimick formats
```

---

## HOW TO USE mimick-transform

### If `mimick` is NOT recognized (Python Scripts not on PATH)

Windows sometimes can't find the `mimick` command because Python's `Scripts` folder isn't on your system PATH. Use one of these instead:

```bash
# Shortest option — usually works on Windows without PATH changes
py -m mimick "photo.jpg" "photo.png"
# Check which file types are supported
py -m mimick formats 

# Alternative commands

python -m mimick "photo.jpg" "photo.png"
# Check which file types are supported
python -m mimick formats
```

### If `mimick` is recognized (most common after install)
```bash
# Convert image formats
mimick "photo.jpg" "photo.png"
mimick convert "image.heic" "image.jpg" --quality 85

# Convert DOCX → PDF (requires LibreOffice)
mimick convert "document.docx" "document.pdf"

# List all supported conversions
mimick formats
```


> 💡 **Tip:** `py -m mimick` is the most reliable on Windows. If neither works, add Python's `Scripts` folder to your PATH, or reinstall Python and check "Add Python to PATH" during setup.

---

### 🧪 Testing a Fresh Install (Important for Casual Users)

If you already have `mimick-transform` installed, `pip install` will say "Requirement already satisfied" and you won't see real first-install bugs. To test from scratch:

**Option A — Clean uninstall + reinstall:**
```bash
pip uninstall mimick-transform -y
pip install mimick-transform==0.1.0
mimick formats
mimick "input.jpg" "output.png"
```

**Option B — Force reinstall (overwrite without uninstalling):**
```bash
pip install --force-reinstall mimick-transform==0.1.0
mimick formats
```

**Option C — Clean virtual environment (most reliable, recommended):**
```bash
python -m venv mimick-test
mimick-test\Scripts\activate        # Windows
# source mimick-test/bin/activate   # Linux/macOS
pip install mimick-transform==0.1.0
mimick formats
```

**What to verify after a fresh install:**
- `mimick --help` shows the `convert` and `formats` commands
- `mimick formats` lists all supported conversions
- `mimick "input.jpg" "output.png"` works without typing `convert`
- `mimick` is found on your PATH (not "not recognized")

### ⚠️ Important Dependency: LibreOffice

For **Document → PDF** conversions (`.docx`, `.xlsx`, `.pptx` → `.pdf`) the program shells out to [LibreOffice](https://www.libreoffice.org/) headless mode.

- Image‑only conversions (`.jpg → .png`, `.heic → .jpg`, etc.) work **without any extra install**.
- Office → PDF **requires** LibreOffice.

**Install LibreOffice**

Visit https://libreoffice.org/download/ and install LibreOffice for your operating system.

**Verify installation:**

```bash
soffice --version
```

---

## CLI Reference

### Convert a file

```bash
mimick "input.ext" "output.ext" [OPTIONS]
```

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--quality` | `-q` | `90` | Quality for lossy formats (1–100) |
| `--optimize / --no-optimize` | | `True` | Enable format optimization |
| `--dpi` | | — | DPI as `300` or `300x300` |
| `--background` | `-b` | — | Flatten transparency onto hex color (e.g., `#FFFFFF`) |
| `--keep-exif / --strip-exif` | | `True` | Preserve or strip EXIF metadata |

### List supported formats

```bash
mimick formats
```

Outputs a table of all registered `(source → target)` pairs.

---

## Supported Formats (v0.1)

### Image ↔ Image via Pillow ✅

| Category | Extensions |
|----------|------------|
| Raster | `.jpg`, `.jpeg`, `.png`, `.webp`, `.tiff`, `.tif`, `.bmp`, `.gif` |
| Icons | `.ico` |
| Modern | `.heic`, `.heif`, `.avif` (require `pillow-heif` or system codecs) |

### Document → PDF via LibreOffice 📄 → 📋

| Category | Extensions | Dependency |
|----------|------------|------------|
| Word | `.docx`, `.doc`, `.docm`, `.dotx`, `.dotm`, `.odt`, `.rtf` | LibreOffice |
| Excel | `.xlsx`, `.xls`, `.xlsm`, `.xlsb`, `.ods`, `.csv` | LibreOffice |
| PowerPoint | `.pptx`, `.ppt`, `.pptm`, `.ppsx`, `.ppsm`, `.odp` | LibreOffice |

> **Requires LibreOffice installed** on your system. See "Installation" below.

> **Note**: LibreOffice is an external ~1 GB installation. Image‑only conversions (above) have no external dependencies.

---

## Project Structure

```
mimick-transform/
├── pyproject.toml          # Package config, dependencies, entry point
├── README.md               # This file
├── src/
│   └── mimick/
│       ├── __init__.py     # Version info
│       ├── cli.py          # Typer CLI entry point
│       ├── core/
│       │   ├── __init__.py # Public API exports
│       │   └── pipeline.py # Conversion orchestration, validation, errors
│       └── converters/
│           ├── __init__.py # REGISTRY — extensibility heart (READ THIS)
│           └── images.py   # Pillow-based image converter
└── tests/                  # (Add your tests here)
```

---

## Architecture Overview

### 1. Registry Pattern (`converters/__init__.py`)

The **single source of truth** for format support.

```python
SUPPORTED_CONVERSIONS: dict[tuple[str, str], ConverterFn] = {}
```

- Key: `(source_ext, target_ext)` — both lowercase with dot (`.jpg`, `.png`)
- Value: Function `convert(input_path, output_path, **options) -> None`

**Adding a new format = 3 steps:**
1. Create `converters/your_format.py` with conversion function(s)
2. Import and register via `@register_conversion(".src", ".dst")`
3. Done — CLI automatically picks it up

### 2. Pipeline (`core/pipeline.py`)

Handles the conversion lifecycle:
1. Validate input exists, is a file
2. Normalize extensions (lowercase)
3. Look up converter in registry
4. Ensure output directory exists
5. Execute converter with error wrapping
6. Return success or raise `ConversionError` with context

### 3. CLI (`cli.py`)

Thin Typer wrapper:
- Parses args/options
- Calls `pipeline.convert()`
- Pretty prints success/error via Rich
- `formats` subcommand reads registry for help

---

## Privacy & Security

- **Zero network calls** — no telemetry, no update checks, no cloud APIs
- **Local processing only** — all conversions happen on your machine
- **No temp file leaks** — pipeline writes directly to output; future versions will use secure temp dirs with cleanup
- **Open source** — audit the code yourself

---

## Roadmap

- [x] Word/Excel/PowerPoint → PDF (LibreOffice headless) — **implemented**
- [ ] PDF merge/split/extract (PyMuPDF)
- [ ] HTML → PDF (Playwright)
- [ ] Batch conversion: `mimick "*.heic" "output_dir/" --format jpg`
- [ ] Standalone Windows `.exe` via PyInstaller (GitHub Releases)

---

## License

MIT — see `LICENSE` file.

---

## Why "mimick"?

Because it **mimics** the behavior of online converters — but locally, privately, and under your control.

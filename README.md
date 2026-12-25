# mimick-transform 🔄

**Convert files on your machine with ZERO network calls.** Your documents NEVER leave your computer. Lightweight, Open-Source, Privacy-First.

---

## 1. Installation Ways

### i. Latest Version (Recommended)
Download the stand-alone `.exe`:
- Go to **Releases** → Download `mimick-converter.exe`
- **No Python needed** — runs directly on Windows.

---

### ii. Install with pip (Requires Python)
```bash
pip install mimick-transform==0.1.2
```

---

### iii. Git Clone (Development Only)
```bash
git clone https://github.com/TapuRoy007/Mimick-Transform
cd Mimick-Transform
pip install -e .
```

---

### iv. Update to Latest Version
```bash
pip install --upgrade mimick-transform
```

---

### v. If It Says "Already Satisfied"
```bash
# Clean reinstall
pip uninstall mimick-transform -y
pip install mimick-transform
```

---

## 2. How to Use

### i. Easiest Way (Auto-detect)
```bash
mimick "input.heic" "output.jpg"
```

### ii. Explicit Convert Command
```bash
mimick convert "input.png" "output.jpg"
```

### iii. Python Module (No PATH Setup)
```bash
py -m mimick "input.png" "output.jpg"
```

---

## 3. Uninstall
```bash
pip uninstall mimick-transform -y
```

To remove the stand-alone `.exe`: Delete `mimick-converter.exe` from your folders.

---

## 4. Why Mimick? (Privacy-First)

- **100% Local** — no data ever leaves your computer.
- **No Internet Calls** — no servers, no tracking, no cloud APIs.
- **Open Source** — audit the code yourself.
- **Zero Telemetry** — no usage statistics, no update checks.

---

### ⚠️ Note: LibreOffice Required for Documents

- **Images** (JPG, PNG, WebP, HEIC, AVIF): Work immediately.
- **Documents** (DOCX, XLSX, PPTX → PDF): Require [LibreOffice](https://www.libreoffice.org/download/) installed.

---

## 5. This Project Is Under Development

⚠️ **Current version: v0.1.2 — Still in development!**

- Bug fixes and improvements are being actively applied.
- New format support is being added.
- Feedback welcome: Open an issue on GitHub.

---

## License
MIT — see [LICENSE](LICENSE) file.

### Why "mimick"?
Because it **mimics** online converters — locally, privately, and under your control.
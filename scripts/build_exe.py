"""Build script to create a standalone .exe for mimick converter using PyInstaller.

This script bundles:
- src/mimick/ (main package)
- All dependencies (Pillow, Typer, Rich)
- Creates a single .exe file that runs without Python installed

Usage:
    python scripts/build_exe.py
    # or
    pyinstaller scripts/standalone_entry.py
"""

import sys
import os
import platform
import shutil
from pathlib import Path


def main():
    # Define paths relative to the script location
    script_dir = Path(__file__).parent.resolve()
    project_root = script_dir.parent
    source_dir = project_root / "src" / "mimick"
    dist_dir = project_root / "dist"
    exe_name = "mimick-converter.exe"

    # Create dist directory if it doesn't exist
    dist_dir.mkdir(exist_ok=True)

    # Check source exists
    if not source_dir.exists():
        print("[ERROR] Source directory not found:", source_dir)
        sys.exit(1)

    # PyInstaller: --add-data format depends on OS
    # On Windows: source;dest (semicolon separator)
    # On Linux/Mac: source:dest (colon separator)
    if platform.system() == "Windows":
        data_separator = ";"
    else:
        data_separator = ":"

    # Clean up old build artifacts
    build_dir = project_root / "build"
    if build_dir.exists():
        shutil.rmtree(build_dir)

    # Clean up old spec file in root
    old_spec = project_root / f"{exe_name}.spec"
    if old_spec.exists():
        old_spec.unlink()

    # Prepare add-data paths
    readme_src = project_root / "README.md"
    pyproject_src = project_root / "pyproject.toml"

    add_data_args = []
    if readme_src.exists():
        add_data_args.append(f"{readme_src}{data_separator}.")
    if pyproject_src.exists():
        add_data_args.append(f"{pyproject_src}{data_separator}.")

    # Build PyInstaller command
    cmd = [
        sys.executable, "-m", "PyInstaller",
        str(project_root / "scripts" / "standalone_entry.py"),
        "--onefile",
        "--name", exe_name,
        "--clean",
        # Important: add the src directory to search path for mimick package
        "--paths", str(project_root / "src"),
    ]

    # Add --add-data for each file
    for arg in add_data_args:
        cmd.extend(["--add-data", arg])

    # Execute PyInstaller
    print("Building standalone .exe...")
    print(" ".join(cmd))

    # Run PyInstaller
    result = os.system(" ".join(cmd))

    if result == 0:
        exe_path = dist_dir / exe_name
        if exe_path.exists():
            print("\n[SUCCESS] Built:", exe_path)
            print("Size:", exe_path.stat().st_size // 1024, "KB")
        else:
            print("\n[SUCCESS] Build completed. Check dist/ for the .exe:")
            for item in dist_dir.iterdir():
                print("  -", item.name)
    else:
        print("\n[ERROR] PyInstaller build failed with exit code:", result)
        sys.exit(1)


if __name__ == "__main__":
    main()
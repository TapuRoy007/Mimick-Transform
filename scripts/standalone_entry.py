#!/usr/bin/env python3
"""Standalone entry point for PyInstaller bundle.

This file is used ONLY for PyInstaller builds.
It imports cli.py which sets argv and runs the Typer app.
"""
from mimick.cli import app

if __name__ == "__main__":
    app()
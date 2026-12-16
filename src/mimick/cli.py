"""
CLI Entry Point — Typer App
===========================

Usage:
    mimick "input.jpg" "output.png"
    mimick convert "input.jpg" "output.png"
    mimick "photo.heic" "photo.jpg" --quality 85
    mimick formats
    python -m mimick "input.jpg" "output.png"
"""

import sys
from pathlib import Path
import typer
from rich.console import Console
from rich.table import Table

from .core.pipeline import convert as run_convert, get_supported_formats, ConversionError

# ---------------------------------------------------------------------------
# Auto-route `mimick input.jpg output.jpg` → `mimick convert input.jpg output.jpg`
# So users don't have to type the `convert` subcommand.
# ---------------------------------------------------------------------------
def _auto_insert_convert() -> None:
    """If the user typed `mimick <file> <file>` without `convert`, inject it."""
    if len(sys.argv) <= 1:
        return
    first_arg = sys.argv[1]
    known = {"convert", "formats", "--help", "-h", "--version"}
    if first_arg not in known and not first_arg.startswith("-"):
        sys.argv.insert(1, "convert")


_auto_insert_convert()

app = typer.Typer(
    name="mimick",
    help="Local-only document converter — privacy first, no uploads",
    add_completion=False,
    no_args_is_help=True,
)
console = Console(stderr=True)


@app.command()
def convert(
    input_file: Path = typer.Argument(..., help="Input file path", exists=True, readable=True),
    output_file: Path = typer.Argument(..., help="Output file path"),
    quality: int = typer.Option(90, "--quality", "-q", min=1, max=100, help="Quality for lossy formats (1-100)"),
    optimize: bool = typer.Option(True, "--optimize/--no-optimize", help="Enable format optimization"),
    dpi: str = typer.Option(None, "--dpi", help="DPI as '300' or '300x300'"),
    background: str = typer.Option(None, "--background", "-b", help="Background color for transparency (hex, e.g., #FFFFFF)"),
    keep_exif: bool = typer.Option(True, "--keep-exif/--strip-exif", help="Preserve EXIF metadata"),
):
    """Convert a file from one format to another."""
    # Parse DPI option
    dpi_tuple = None
    if dpi:
        try:
            if "x" in dpi:
                x, y = map(int, dpi.split("x"))
            else:
                x = y = int(dpi)
            dpi_tuple = (x, y)
        except ValueError:
            console.print(f"[red]Invalid DPI format: {dpi}. Use '300' or '300x300'[/red]")
            raise typer.Exit(1)

    options = {
        "quality": quality,
        "optimize": optimize,
        "dpi": dpi_tuple,
        "background": background,
        "keep_exif": keep_exif,
    }

    try:
        run_convert(input_file, output_file, **options)
        console.print(f"[green]✓[/green] Converted [cyan]{input_file.name}[/cyan] → [cyan]{output_file.name}[/cyan]")
    except ConversionError as e:
        console.print(f"[red]✗ Error:[/red] {e}")
        raise typer.Exit(1)
    except Exception as e:
        console.print(f"[red]✗ Unexpected error:[/red] {e}")
        raise typer.Exit(1)


@app.command(name="formats")
def list_formats():
    """List all supported format conversions."""
    formats = get_supported_formats()
    if not formats:
        console.print("[yellow]No converters registered[/yellow]")
        return

    table = Table(title="Supported Conversions", show_header=True, header_style="bold cyan")
    table.add_column("Source", style="green")
    table.add_column("Target", style="blue")

    for src, dst in formats:
        table.add_row(src, dst)

    console.print(table)


if __name__ == "__main__":
    app()
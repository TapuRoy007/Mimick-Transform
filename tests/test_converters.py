"""Tests for image and office converters."""

from pathlib import Path
import tempfile
import pytest

from mimick.core.pipeline import convert, get_supported_formats, ConversionError
from mimick.converters import register_conversion, SUPPORTED_CONVERSIONS


class TestImageConversions:
    """Tests for image ↔ image conversions."""

    def setup_method(self):
        """Create a simple test image for each test."""
        from PIL import Image

        self.temp_dir = tempfile.mkdtemp()
        self.input_png = Path(self.temp_dir) / "test_input.png"
        self.output_jpg = Path(self.temp_dir) / "test_output.jpg"

        # Create a simple 10x10 red PNG image
        img = Image.new("RGB", (10, 10), color="red")
        img.save(self.input_png)

    def teardown_method(self):
        """Clean up temp files."""
        import shutil
        if Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)

    def test_png_to_jpg(self):
        """PNG → JPG conversion works."""
        convert(self.input_png, self.output_jpg)
        assert self.output_jpg.exists()
        # Verify it's a valid JPEG
        from PIL import Image
        with Image.open(self.output_jpg) as img:
            assert img.format == "JPEG"

    def test_png_to_webp(self):
        """PNG → WebP conversion works."""
        output = Path(self.temp_dir) / "test_output.webp"
        convert(self.input_png, output)
        assert output.exists()

    def test_jpg_to_png(self):
        """JPG → PNG conversion works."""
        # First create a JPG
        from PIL import Image
        img = Image.new("RGB", (10, 10), color="blue")
        jpg_input = Path(self.temp_dir) / "test_input.jpg"
        img.save(jpg_input, format="JPEG")

        output = Path(self.temp_dir) / "test_output.png"
        convert(jpg_input, output)
        assert output.exists()

    def test_rgba_to_jpg_auto_flatten(self):
        """RGBA → JPG without --background auto-flattens to white."""
        from PIL import Image
        rgba_input = Path(self.temp_dir) / "test_rgba.png"
        img = Image.new("RGBA", (10, 10), color=(255, 0, 0, 128))  # Semi-transparent red
        img.save(rgba_input)

        output = Path(self.temp_dir) / "test_output.jpg"
        # Should not raise an error - auto-flattens
        convert(rgba_input, output)
        assert output.exists()


class TestFormatsList:
    """Tests for the formats listing functionality."""

    def test_get_supported_formats_returns_list(self):
        """get_supported_formats returns a list of tuples."""
        formats = get_supported_formats()
        assert isinstance(formats, list)

        # Should have at least some formats registered
        assert len(formats) > 0

        # Each tuple should be (source_ext, target_ext) with leading dot
        for src, dst in formats:
            assert src.startswith(".")
            assert dst.startswith(".")


class TestConversionErrors:
    """Tests for error handling."""

    def test_missing_input_file(self):
        """Missing input file raises ConversionError."""
        with pytest.raises(ConversionError) as exc_info:
            convert(Path("/nonexistent/file.png"), Path("/tmp/output.jpg"))
        assert "not found" in str(exc_info.value).lower()

    def test_missing_extension(self):
        """Missing extension raises ConversionError."""
        with tempfile.NamedTemporaryFile(delete=False) as f:
            input_path = Path(f.name)

        try:
            with pytest.raises(ConversionError) as exc_info:
                convert(input_path, Path("/tmp/output"))
            assert "extension" in str(exc_info.value).lower()
        finally:
            input_path.unlink()

    def test_unsupported_conversion(self):
        """Unsupported conversion raises ConversionError."""
        with tempfile.NamedTemporaryFile(suffix=".xyz", delete=False) as f:
            input_path = Path(f.name)

        try:
            with pytest.raises(ConversionError) as exc_info:
                convert(input_path, Path("/tmp/output.pdf"))
            assert "No converter" in str(exc_info.value)
        finally:
            input_path.unlink()


class TestAutoConvertRouting:
    """Tests for the CLI auto-routing feature."""

    def test_convert_directly(self):
        """Test that convert() works directly."""
        from PIL import Image
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            input = Path(tmpdir) / "test.png"
            output = Path(tmpdir) / "test.jpg"

            img = Image.new("RGB", (10, 10), color="green")
            img.save(input)

            convert(input, output)
            assert output.exists()
import base64
import xml.etree.ElementTree as ET

import pytest
from PIL import Image

from qrcode_gen import generate
from qrcode_gen.core import MAX_CHARS, STYLES_MAP, parse_color


@pytest.mark.parametrize(
    ("color", "expected"),
    [
        ("red", (255, 0, 0)),
        ("#123456", (18, 52, 86)),
    ],
)
def test_parse_color_accepts_rgb_values(color, expected):
    assert parse_color(color) == expected


@pytest.mark.parametrize("color", ["not-a-color", "#12345678"])
def test_parse_color_rejects_invalid_or_transparent_colors(color):
    with pytest.raises(ValueError):
        parse_color(color)


@pytest.mark.parametrize(
    "kwargs",
    [{"box_size": 0}, {"border": -1}, {"style": "unknown"}],
)
def test_generate_rejects_invalid_options(kwargs):
    with pytest.raises(ValueError):
        generate("content", quiet=True, **kwargs)


def test_generate_rejects_content_over_limit():
    with pytest.raises(ValueError, match="maximum"):
        generate("x" * (MAX_CHARS + 1), quiet=True)


@pytest.mark.parametrize("data", ["x" * 1800, "中" * 600])
def test_generate_reports_qr_capacity_overflow(data):
    with pytest.raises(ValueError, match="maximum QR code capacity"):
        generate(data, quiet=True)


def test_generate_rejects_missing_logo(tmp_path):
    with pytest.raises(FileNotFoundError, match="Logo not found"):
        generate("content", logo=str(tmp_path / "missing.png"), quiet=True)


def test_generate_supports_multilingual_content():
    image = generate("你好, Καλημέρα, مرحبا", quiet=True)

    assert image.width == image.height


def test_generate_preserves_background_and_foreground_colors():
    image = generate(
        "color test",
        fill="#123456",
        back="#abcdef",
        quiet=True,
    )

    assert image.getpixel((0, 0)) == (171, 205, 239)
    colors = image.getcolors(image.width * image.height)
    assert colors is not None
    assert any(color == (18, 52, 86) for _, color in colors)


@pytest.mark.parametrize("style", list(STYLES_MAP))
def test_generate_supports_all_raster_styles(style):
    image = generate("raster style", style=style, quiet=True)

    assert image.width == image.height
    assert image.width > 0


@pytest.mark.parametrize("style", list(STYLES_MAP))
def test_svg_exports_supported_styles_as_vector(tmp_path, style):
    output = tmp_path / f"{style}.svg"

    generate("vector style", output=str(output), style=style, quiet=True)

    root = ET.parse(output).getroot()
    assert root.tag.endswith("svg")
    assert len(root) > 0
    assert not list(root.iterfind(".//{http://www.w3.org/2000/svg}image"))


def test_svg_embeds_logo_bytes(tmp_path):
    logo_path = tmp_path / "logo.png"
    output = tmp_path / "logo.svg"
    Image.new("RGB", (4, 4), (220, 20, 30)).save(logo_path)

    generate("logo test", output=str(output), logo=str(logo_path), quiet=True)

    root = ET.parse(output).getroot()
    image = root.find("{http://www.w3.org/2000/svg}image")
    assert image is not None
    encoded_logo = image.attrib["href"].split(",", 1)[1]
    assert base64.b64decode(encoded_logo) == logo_path.read_bytes()


def test_transparent_svg_omits_background_rectangle(tmp_path):
    output = tmp_path / "transparent.svg"

    generate("transparent svg", output=str(output), back="transparent", quiet=True)

    root = ET.parse(output).getroot()
    assert root.find("{http://www.w3.org/2000/svg}rect") is None


def test_jpeg_output_converts_transparency_to_rgb(tmp_path):
    output = tmp_path / "qr.jpg"

    image = generate("jpeg output", output=str(output), back="transparent", quiet=True)

    assert image.mode == "RGBA"
    with Image.open(output) as saved:
        assert saved.format == "JPEG"
        assert saved.mode == "RGB"


@pytest.mark.parametrize(
    ("extension", "expected_format"),
    [(".png", "PNG"), (".bmp", "BMP"), (".webp", "WEBP")],
)
def test_generate_saves_supported_raster_formats(tmp_path, extension, expected_format):
    output = tmp_path / f"qr{extension}"

    generate("format output", output=str(output), quiet=True)

    with Image.open(output) as saved:
        assert saved.format == expected_format

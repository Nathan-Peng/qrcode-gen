from qrcode_gen import generate
from PIL import Image
import base64
import xml.etree.ElementTree as ET
import pytest


def test_basic_generate():
    img = generate("test text", quiet=True)
    assert img is not None
    assert img.size[0] == img.size[1]


def test_quiet_mode_suppresses_terminal_preview(capsys):
    generate("quiet mode", quiet=True)
    assert capsys.readouterr().out == ""


def test_transparent_background_clears_background_pixels():
    img = generate("transparent", back="transparent", quiet=True)
    assert img.getpixel((0, 0))[3] == 0
    assert img.getchannel("A").getextrema() == (0, 255)


def test_file_output(tmp_path):
    output = tmp_path / "qr.png"
    generate("test output file", output=str(output), quiet=True)
    with Image.open(output) as image:
        assert image.format == "PNG"


def test_cli_version_uses_package_version(capsys):
    from qrcode_gen.cli import main
    from qrcode_gen import __version__

    with pytest.raises(SystemExit) as exc_info:
        main(["--version"])

    assert exc_info.value.code == 0
    assert __version__ in capsys.readouterr().out


def test_generate_rejects_invalid_dimensions():
    with pytest.raises(ValueError, match="box_size"):
        generate("test", box_size=0, quiet=True)
    with pytest.raises(ValueError, match="logo_ratio"):
        generate("test", logo_ratio=0, quiet=True)


def test_svg_preserves_vector_modules_and_logo_color(tmp_path):
    logo_path = tmp_path / "logo.png"
    Image.new("RGB", (4, 4), (220, 20, 30)).save(logo_path)
    output = tmp_path / "qr.svg"

    generate("svg logo test", output=str(output), logo=str(logo_path), quiet=True)

    svg = output.read_text(encoding="utf-8")
    root = ET.fromstring(svg)
    namespace = "{http://www.w3.org/2000/svg}"
    assert root.tag == f"{namespace}svg"
    assert root.find(f"{namespace}path") is not None
    image = root.find(f"{namespace}image")
    assert image is not None
    encoded_logo = image.attrib["href"].split(",", 1)[1]
    assert base64.b64decode(encoded_logo) == logo_path.read_bytes()

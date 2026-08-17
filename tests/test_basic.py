from qrcode_gen import generate
from pathlib import Path
import os


def test_basic_generate():
    img = generate("test text", quiet=True)
    assert img is not None


def test_file_output():
    tmp_path = "test_temp_qr.png"
    generate("test output file", output=tmp_path, quiet=True)
    assert Path(tmp_path).exists()
    os.remove(tmp_path)

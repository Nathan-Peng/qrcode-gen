from pathlib import Path

import pytest

from qrcode_gen.cli import main
from qrcode_gen.core import MAX_CHARS, STYLES_MAP


def test_list_styles(capsys):
    main(["--list-styles"])

    output = capsys.readouterr().out
    for style in STYLES_MAP:
        assert style in output


def test_cli_generates_from_stdin(monkeypatch, tmp_path):
    output = tmp_path / "stdin.png"
    monkeypatch.setattr("qrcode_gen.cli.read_stdin", lambda: "piped content")

    main(["--quiet", "-o", str(output)])

    assert output.is_file()
    assert output.stat().st_size > 0


def test_cli_rejects_empty_input(monkeypatch, capsys):
    monkeypatch.setattr("qrcode_gen.cli.read_stdin", lambda: "")

    with pytest.raises(SystemExit) as exc_info:
        main([])

    assert exc_info.value.code == 2
    assert "usage:" in capsys.readouterr().out


def test_cli_rejects_content_over_limit(capsys):
    with pytest.raises(SystemExit) as exc_info:
        main(["x" * (MAX_CHARS + 1)])

    assert exc_info.value.code == 2
    assert f"Max {MAX_CHARS} chars" in capsys.readouterr().err


@pytest.mark.parametrize("data", ["x" * 1800, "中" * 600])
def test_cli_reports_qr_capacity_overflow(data, capsys):
    with pytest.raises(SystemExit) as exc_info:
        main([data, "--quiet"])

    assert exc_info.value.code == 1
    assert "maximum QR code capacity" in capsys.readouterr().err


def test_cli_reports_generation_errors(capsys, tmp_path):
    missing_logo = tmp_path / "missing.png"

    with pytest.raises(SystemExit) as exc_info:
        main(["content", "--logo", str(missing_logo), "--quiet"])

    assert exc_info.value.code == 1
    assert f"Logo not found: {missing_logo}" in capsys.readouterr().err


def test_cli_adds_png_extension_when_missing(tmp_path):
    output = tmp_path / "qr"

    main(["content", "--quiet", "-o", str(output)])

    assert Path(f"{output}.png").is_file()

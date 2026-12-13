import xml.etree.ElementTree as ET
from types import SimpleNamespace

import pytest

PySide6 = pytest.importorskip("PySide6")
from PySide6.QtWidgets import QApplication

from qrcode_gen import gui
from qrcode_gen.gui import MainWindow


def fail_on_message_box(*args, **kwargs):
    raise AssertionError("Unexpected message box")


@pytest.fixture(scope="module")
def app():
    instance = QApplication.instance() or QApplication([])
    yield instance


@pytest.fixture
def window(app, monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    instance = MainWindow()
    yield instance
    instance.close()
    app.processEvents()


def test_gui_generates_preview_and_handles_empty_input(window):
    window._input.setText("GUI preview")
    window._generate()
    assert window._current_img is not None
    assert window._preview.pixmap() is not None

    window._input.clear()
    window._generate()
    assert window._current_img is None
    assert "输入内容生成二维码" in window._preview.text()


def test_gui_reports_qr_capacity_overflow(window):
    window._input.setText("x" * 1800)
    window._generate()

    assert window._current_img is None
    assert "maximum QR code capacity" in window._preview.text()


def test_gui_logo_load_and_clear(window):
    window._on_logo_load(b"invalid image data")
    assert window._logo_bytes == b"invalid image data"
    assert not window._btn_clear_logo.isHidden()

    window._on_logo_clear()
    assert window._logo_bytes is None
    assert window._btn_clear_logo.isHidden()


def test_gui_exports_png_and_jpeg(window, monkeypatch, tmp_path):
    monkeypatch.setattr(
        gui,
        "QMessageBox",
        SimpleNamespace(critical=fail_on_message_box, warning=fail_on_message_box),
    )
    window._input.setText("GUI export")
    window._chk_trans.setChecked(True)
    window._generate()

    png_path = tmp_path / "gui.png"
    monkeypatch.setattr(
        gui,
        "QFileDialog",
        SimpleNamespace(
            getSaveFileName=lambda *args, **kwargs: (str(png_path), "PNG (*.png)")
        ),
    )
    window._export_png()
    assert png_path.is_file()

    jpeg_path = tmp_path / "gui.jpg"
    gui.QFileDialog.getSaveFileName = lambda *args, **kwargs: (
        str(jpeg_path),
        "JPG (*.jpg)",
    )
    window._export_png()
    assert jpeg_path.is_file()


def test_gui_exports_vector_svg(window, monkeypatch, tmp_path):
    monkeypatch.setattr(
        gui,
        "QMessageBox",
        SimpleNamespace(critical=fail_on_message_box, warning=fail_on_message_box),
    )
    window._input.setText("GUI vector")
    window._generate()
    svg_path = tmp_path / "gui.svg"
    monkeypatch.setattr(
        gui,
        "QFileDialog",
        SimpleNamespace(
            getSaveFileName=lambda *args, **kwargs: (str(svg_path), "SVG (*.svg)")
        ),
    )

    window._export_svg()

    assert ET.parse(svg_path).getroot().tag.endswith("svg")

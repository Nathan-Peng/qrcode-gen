#!/usr/bin/env python3
from __future__ import annotations
import os
import sys
from io import BytesIO
from pathlib import Path
from typing import Tuple
import qrcode
from PIL import Image, ImageColor
from .core import generate, parse_color, save_svg, pil_to_qpixmap, MAX_CHARS

# Lazy Qt import
try:
    from PySide6.QtCore import Qt, QSettings, QTimer, Signal, QMimeData, QPoint
    from PySide6.QtGui import (
        QAction,
        QColor,
        QDragEnterEvent,
        QDropEvent,
        QImage,
        QKeySequence,
        QPixmap,
    )
    from PySide6.QtWidgets import (
        QApplication,
        QCheckBox,
        QColorDialog,
        QComboBox,
        QFileDialog,
        QFrame,
        QGridLayout,
        QGroupBox,
        QHBoxLayout,
        QLabel,
        QLineEdit,
        QMainWindow,
        QMenu,
        QMessageBox,
        QPushButton,
        QSizePolicy,
        QSlider,
        QSpinBox,
        QStatusBar,
        QVBoxLayout,
        QWidget,
    )
except ImportError:

    def main_gui():
        raise SystemExit("GUI missing: run pip install qrcode-gen[gui]")

else:
    RGB = Tuple[int, int, int]
    STYLES_UI = {
        "方块 (square)": "square",
        "圆角 (rounded)": "rounded",
        "圆形 (circle)": "circle",
        "间隙方块 (gapped)": "gapped-square",
        "竖线 (vertical-bars)": "vertical-bars",
        "横线 (horizontal-bars)": "horizontal-bars",
    }
    APP_NAME = "QR 码生成器"
    APP_VERSION = "4.3"
    ORG_NAME = "QRGen"
    DEFAULTS = {
        "fill": "#cdd6f4",
        "back": "#ffffff",
        "transparent": False,
        "box_size": 10,
        "border": 2,
        "logo_ratio": 22,
        "style_index": 0,
    }
    THEME_COLORS = {
        "dark": {
            "placeholder": "#585b70",
            "char_count_ok": "#a6adc8",
            "char_count_warn": "#f38ba8",
            "color_btn_border": "#585b70",
            "logo_hint": "#a6adc8",
            "preview_bg": "#11111b",
            "preview_border": "#313244",
        },
        "light": {
            "placeholder": "#9ca0b0",
            "char_count_ok": "#9ca0b0",
            "char_count_warn": "#d20f39",
            "color_btn_border": "#bcc0cc",
            "logo_hint": "#9ca0b0",
            "preview_bg": "#dce0e8",
            "preview_border": "#ccd0da",
        },
    }
    DARK_QSS = """
QMainWindow { background: #1e1e2e; }
QWidget { background: #1e1e2e; color: #cdd6f4; font-family: "Segoe UI","Microsoft YaHei",sans-serif; font-size:13px; }
QMenu { background:#313244; border:1px solid #45475a; padding:4px; }
QMenu::item { padding:6px 28px; border-radius:4px; }
QMenu::item:selected { background:#45475a; }
QGroupBox { border:1px solid #45475a; border-radius:8px; margin-top:16px; padding-top:16px; font-weight:bold; }
QGroupBox::title { left:12px; padding:0 6px; }
QLineEdit,QSpinBox,QComboBox { background:#313244; border:1px solid #45475a; border-radius:6px; padding:6px 10px; color:#cdd6f4; }
QLineEdit:focus,QSpinBox:focus { border:1px solid #89b4fa; }
QSlider::groove:horizontal { height:6px; background:#313244; border-radius:3px; }
QSlider::handle:horizontal { width:16px; height:16px; margin:-5px 0; background:#89b4fa; border-radius:8px; }
QPushButton { background:#45475a; border:none; border-radius:6px; padding:8px 16px; color:#cdd6f4; font-weight:bold; }
QPushButton:hover { background:#585b70; }
QPushButton#btnGenerate { background:#89b4fa; color:#1e1e2e; font-size:14px; padding:10px 24px; }
QPushButton#btnExportPNG { background:#a6e3a1; color:#1e1e2e; }
QPushButton#btnExportSVG { background:#94e2d5; color:#1e1e2e; }
QPushButton#btnCopy { background:#f9e2af; color:#1e1e2e; }
QPushButton#btnClearLogo { background:#f38ba8; color:#1e1e2e; padding:4px 10px; font-size:12px; }
QCheckBox::indicator { width:18px; height:18px; border-radius:4px; border:2px solid #45475a; background:#313244; }
QCheckBox::indicator:checked { background:#89b4fa; border-color:#89b4fa; }
QStatusBar { background:#181825; color:#a6adc8; border-top:1px solid #313244; }
QLabel#previewBG { background:#11111b; border:2px solid #313244; border-radius:12px; }
QLabel#lblCharCount { color:#a6adc8; font-size:11px; }
QFrame#logoDrop { background:#313244; border:2px dashed #585b70; border-radius:10px; }
QFrame#logoDrop:hover { border-color:#89b4fa; }
QToolTip { background:#313244; color:#cdd6f4; border:1px solid #45475a; padding:4px 8px; border-radius:4px; }
"""
    LIGHT_QSS = """
QMainWindow { background:#eff1f5; }
QWidget { background:#eff1f5; color:#4c4f69; font-family:"Segoe UI","Microsoft YaHei",sans-serif; font-size:13px; }
QMenu { background:#e6e9ef; border:1px solid #ccd0da; padding:4px; }
QMenu::item:selected { background:#ccd0da; }
QGroupBox { border:1px solid #ccd0da; border-radius:8px; margin-top:16px; padding-top:16px; font-weight:bold; }
QLineEdit,QSpinBox,QComboBox { background:#e6e9ef; border:1px solid #ccd0da; border-radius:6px; padding:6px 10px; color:#4c4f69; }
QLineEdit:focus,QSpinBox:focus { border:1px solid #1e66f5; }
QSlider::groove:horizontal { height:6px; background:#ccd0da; border-radius:3px; }
QSlider::handle:horizontal { width:16px; height:16px; margin:-5px 0; background:#1e66f5; border-radius:8px; }
QPushButton { background:#ccd0da; border:none; border-radius:6px; padding:8px 16px; color:#4c4f69; font-weight:bold; }
QPushButton#btnGenerate { background:#1e66f5; color:#eff1f5; font-size:14px; padding:10px 24px; }
QPushButton#btnExportPNG { background:#40a02b; color:#eff1f5; }
QPushButton#btnExportSVG { background:#179299; color:#eff1f5; }
QPushButton#btnCopy { background:#df8e1d; color:#eff1f5; }
QPushButton#btnClearLogo { background:#d20f39; color:#eff1f5; padding:4px 10px; font-size:12px; }
QCheckBox::indicator { width:18px; height:18px; border-radius:4px; border:2px solid #ccd0da; background:#e6e9ef; }
QCheckBox::indicator:checked { background:#1e66f5; border-color:#1e66f5; }
QStatusBar { background:#dce0e8; color:#6c6f85; border-top:1px solid #ccd0da; }
QLabel#previewBG { background:#dce0e8; border:2px solid #ccd0da; border-radius:12px; }
QLabel#lblCharCount { color:#9ca0b0; font-size:11px; }
QFrame#logoDrop { background:#e6e9ef; border:2px dashed #bcc0cc; border-radius:10px; }
QFrame#logoDrop:hover { border-color:#1e66f5; }
QToolTip { background:#eff1f5; color:#4c4f69; border:1px solid #ccd0da; padding:4px 8px; border-radius:4px; }
"""

    class LogoDropZone(QFrame):
        logo_changed = Signal(bytes)
        logo_cleared = Signal()

        def __init__(self, parent=None):
            super().__init__(parent)
            self.setObjectName("logoDrop")
            self.setAcceptDrops(True)
            self.setMinimumHeight(80)
            self.setMaximumHeight(100)
            layout = QVBoxLayout(self)
            layout.setAlignment(Qt.AlignCenter)
            self._hint = QLabel("📁 拖放Logo、点击选择或Ctrl+V粘贴")
            self._hint.setAlignment(Qt.AlignCenter)
            layout.addWidget(self._hint)
            self._logo_data = None

        def apply_theme(self, dark: bool):
            c = THEME_COLORS["dark" if dark else "light"]
            self._hint.setStyleSheet(
                f"color:{c['logo_hint']};background:transparent;font-size:12px;"
            )

        def mousePressEvent(self, e):
            path, _ = QFileDialog.getOpenFileName(
                self,
                "选择Logo",
                "",
                "Images (*.png *.jpg *.jpeg *.bmp *.gif *.webp *.svg)",
            )
            if path:
                self._load(path)

        def dragEnterEvent(self, e: QDragEnterEvent):
            if e.mimeData().hasUrls():
                e.acceptProposedAction()

        def dropEvent(self, e: QDropEvent):
            urls = e.mimeData().urls()
            if urls:
                self._load(urls[0].toLocalFile())

        def paste(self):
            clip = QApplication.clipboard()
            mime = clip.mimeData()
            if mime.hasImage():
                img = mime.imageData()
                buf = BytesIO()
                img.save(buf, "PNG")
                self._logo_data = buf.getvalue()
                self._hint.setText("✅ 已粘贴剪贴板图片")
                self.logo_changed.emit(self._logo_data)
                return True
            return False

        def _load(self, path):
            try:
                with open(path, "rb") as f:
                    self._logo_data = f.read()
                self._hint.setText(f"✅ {os.path.basename(path)}")
                self.logo_changed.emit(self._logo_data)
            except Exception:
                self._hint.setText("❌ 图片加载失败")
                self._logo_data = None

        def clear(self):
            self._logo_data = None
            self._hint.setText("📁 拖放Logo、点击选择或Ctrl+V粘贴")
            self.logo_cleared.emit()

        @property
        def data(self):
            return self._logo_data

    class ColorButton(QPushButton):
        color_changed = Signal(str)

        def __init__(self, init_color="black", parent=None):
            super().__init__(parent)
            self._color = init_color
            self._border = THEME_COLORS["dark"]["color_btn_border"]
            self.setFixedSize(36, 36)
            self.clicked.connect(self._pick)
            self._update_style()

        def set_theme(self, dark: bool):
            self._border = THEME_COLORS["dark" if dark else "light"]["color_btn_border"]
            self._update_style()

        def _update_style(self):
            self.setStyleSheet(
                f"background:{self._color};border:2px solid {self._border};border-radius:18px;min-width:36px;min-height:36px;"
            )

        def _pick(self):
            col = QColorDialog.getColor(QColor(self._color), self, "选择颜色")
            if col.isValid():
                self._color = col.name()
                self._update_style()
                self.color_changed.emit(self._color)

        @property
        def color(self):
            return self._color

    class PreviewLabel(QLabel):
        export_requested = Signal(str)
        copy_requested = Signal()

        def __init__(self, parent=None):
            super().__init__(parent)
            self.setObjectName("previewBG")
            self.setAlignment(Qt.AlignCenter)
            self.setMinimumSize(400, 400)
            self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            self.setContextMenuPolicy(Qt.CustomContextMenu)
            self.customContextMenuRequested.connect(self._menu)

        def _menu(self, pos: QPoint):
            if self.pixmap() is None:
                return
            m = QMenu(self)
            m.addAction("复制到剪贴板", self.copy_requested.emit)
            m.addSeparator()
            m.addAction("导出PNG", lambda: self.export_requested.emit("png"))
            m.addAction("导出SVG", lambda: self.export_requested.emit("svg"))
            m.exec(self.mapToGlobal(pos))

    class MainWindow(QMainWindow):
        def __init__(self):
            super().__init__()
            self._logo_bytes = None
            self._current_img = None
            self._dark = True
            self._settings = QSettings(ORG_NAME, APP_NAME)
            self._debounce = QTimer(self)
            self._debounce.setSingleShot(True)
            self._debounce.setInterval(300)
            self._debounce.timeout.connect(self._generate)
            self._build_ui()
            self._bind_signals()
            self._load_config()
            self._apply_theme()
            self._generate()

        @property
        def tc(self):
            return THEME_COLORS["dark" if self._dark else "light"]

        def _build_ui(self):
            self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
            self.setMinimumSize(960, 660)
            self.resize(1050, 720)
            central = QWidget()
            self.setCentralWidget(central)
            root_layout = QHBoxLayout(central)
            root_layout.setContentsMargins(12, 12, 12, 12)
            root_layout.setSpacing(12)
            left_panel = QWidget()
            left_panel.setFixedWidth(340)
            left_layout = QVBoxLayout(left_panel)
            left_layout.setSpacing(8)
            grp_input = QGroupBox("📝 编码内容")
            g1 = QVBoxLayout(grp_input)
            self._input = QLineEdit()
            self._input.setPlaceholderText("输入URL/文本")
            self._input.setClearButtonEnabled(True)
            g1.addWidget(self._input)
            self._lbl_count = QLabel("0 / 4296")
            self._lbl_count.setObjectName("lblCharCount")
            g1.addWidget(self._lbl_count)
            left_layout.addWidget(grp_input)
            grp_style = QGroupBox("🎨 模块风格")
            g2 = QVBoxLayout(grp_style)
            self._style_combo = QComboBox()
            self._style_combo.addItems(list(STYLES_UI.keys()))
            g2.addWidget(self._style_combo)
            left_layout.addWidget(grp_style)
            grp_color = QGroupBox("🎯 颜色")
            g3 = QGridLayout(grp_color)
            g3.addWidget(QLabel("前景"), 0, 0)
            self._btn_fill = ColorButton(DEFAULTS["fill"])
            g3.addWidget(self._btn_fill, 0, 1)
            g3.addWidget(QLabel("背景"), 0, 2)
            self._btn_back = ColorButton(DEFAULTS["back"])
            g3.addWidget(self._btn_back, 0, 3)
            self._chk_trans = QCheckBox("透明背景")
            g3.addWidget(self._chk_trans, 0, 4)
            left_layout.addWidget(grp_color)
            grp_size = QGroupBox("📐 尺寸")
            g4 = QGridLayout(grp_size)
            g4.addWidget(QLabel("模块像素"), 0, 0)
            self._sld_size = QSlider(Qt.Horizontal)
            self._sld_size.setRange(2, 40)
            self._sld_size.setValue(DEFAULTS["box_size"])
            g4.addWidget(self._sld_size, 0, 1)
            self._spn_size = QSpinBox()
            self._spn_size.setRange(2, 40)
            self._spn_size.setFixedWidth(60)
            g4.addWidget(self._spn_size, 0, 2)
            g4.addWidget(QLabel("边框"), 1, 0)
            self._sld_border = QSlider(Qt.Horizontal)
            self._sld_border.setRange(0, 10)
            self._sld_border.setValue(DEFAULTS["border"])
            g4.addWidget(self._sld_border, 1, 1)
            self._spn_border = QSpinBox()
            self._spn_border.setRange(0, 10)
            self._spn_border.setFixedWidth(60)
            g4.addWidget(self._spn_border, 1, 2)
            left_layout.addWidget(grp_size)
            grp_logo = QGroupBox("⭐ Logo")
            g5 = QVBoxLayout(grp_logo)
            self._logo_zone = LogoDropZone()
            g5.addWidget(self._logo_zone)
            g5.addWidget(QLabel("Logo占比"))
            logo_row = QHBoxLayout()
            self._sld_logo = QSlider(Qt.Horizontal)
            self._sld_logo.setRange(10, 30)
            self._sld_logo.setValue(DEFAULTS["logo_ratio"])
            logo_row.addWidget(self._sld_logo)
            self._lbl_logo_r = QLabel(f"{DEFAULTS['logo_ratio']/100:.2f}")
            self._lbl_logo_r.setFixedWidth(36)
            logo_row.addWidget(self._lbl_logo_r)
            g5.addLayout(logo_row)
            self._btn_clear_logo = QPushButton("清除Logo")
            self._btn_clear_logo.setObjectName("btnClearLogo")
            self._btn_clear_logo.setVisible(False)
            g5.addWidget(self._btn_clear_logo)
            left_layout.addWidget(grp_logo)
            btn_row = QHBoxLayout()
            self._btn_gen = QPushButton("⚡生成二维码")
            self._btn_gen.setObjectName("btnGenerate")
            btn_row.addWidget(self._btn_gen, 1)
            self._btn_reset = QPushButton("重置默认")
            btn_row.addWidget(self._btn_reset)
            left_layout.addLayout(btn_row)
            left_layout.addStretch()
            right_panel = QWidget()
            right_layout = QVBoxLayout(right_panel)
            self._preview = PreviewLabel()
            right_layout.addWidget(self._preview, 1)
            op_row = QHBoxLayout()
            self._btn_copy = QPushButton("📋复制剪贴板")
            self._btn_copy.setObjectName("btnCopy")
            self._btn_export_png = QPushButton("💾导出PNG")
            self._btn_export_png.setObjectName("btnExportPNG")
            self._btn_export_svg = QPushButton("📐导出SVG")
            self._btn_export_svg.setObjectName("btnExportSVG")
            op_row.addWidget(self._btn_copy)
            op_row.addWidget(self._btn_export_png)
            op_row.addWidget(self._btn_export_svg)
            right_layout.addLayout(op_row)
            root_layout.addWidget(left_panel)
            root_layout.addWidget(right_panel, 1)
            self._status = QStatusBar()
            self.setStatusBar(self._status)
            self._build_menu()

        def _build_menu(self):
            mb = self.menuBar()
            fm = mb.addMenu("文件(&F)")
            fm.addAction(
                QAction("导出PNG", self, shortcut="Ctrl+S", triggered=self._export_png)
            )
            fm.addAction(
                QAction(
                    "导出SVG", self, shortcut="Ctrl+Shift+S", triggered=self._export_svg
                )
            )
            fm.addSeparator()
            fm.addAction(QAction("退出", self, shortcut="Ctrl+Q", triggered=self.close))
            em = mb.addMenu("编辑(&E)")
            em.addAction(QAction("复制", self, shortcut="Ctrl+C", triggered=self._copy))
            em.addAction(
                QAction(
                    "粘贴Logo", self, shortcut="Ctrl+V", triggered=self._logo_zone.paste
                )
            )
            vm = mb.addMenu("视图(&V)")
            vm.addAction(
                QAction(
                    "切换明暗主题",
                    self,
                    shortcut="Ctrl+T",
                    triggered=self._toggle_theme,
                )
            )
            vm.addAction(
                QAction("放大预览", self, shortcut="Ctrl+=", triggered=self._zoom)
            )

        def _bind_signals(self):
            self._input.textChanged.connect(self._on_text_change)
            self._style_combo.currentIndexChanged.connect(self._debounce.start)
            self._btn_fill.color_changed.connect(self._debounce.start)
            self._btn_back.color_changed.connect(self._debounce.start)
            self._chk_trans.toggled.connect(self._debounce.start)
            self._sld_size.valueChanged.connect(self._spn_size.setValue)
            self._spn_size.valueChanged.connect(self._sld_size.setValue)
            self._sld_size.valueChanged.connect(self._debounce.start)
            self._sld_border.valueChanged.connect(self._spn_border.setValue)
            self._spn_border.valueChanged.connect(self._sld_border.setValue)
            self._sld_border.valueChanged.connect(self._debounce.start)
            self._sld_logo.valueChanged.connect(self._on_logo_ratio)
            self._logo_zone.logo_changed.connect(self._on_logo_load)
            self._logo_zone.logo_cleared.connect(self._on_logo_clear)
            self._btn_clear_logo.clicked.connect(self._logo_zone.clear)
            self._btn_gen.clicked.connect(self._generate)
            self._btn_reset.clicked.connect(self._reset_default)
            self._btn_copy.clicked.connect(self._copy)
            self._btn_export_png.clicked.connect(self._export_png)
            self._btn_export_svg.clicked.connect(self._export_svg)
            self._preview.copy_requested.connect(self._copy)
            self._preview.export_requested.connect(self._on_preview_export)

        def _load_config(self):
            s = self._settings
            self._dark = s.value("theme/dark", True, bool)
            idx = s.value("style/index", 0, int)
            if 0 <= idx < self._style_combo.count():
                self._style_combo.setCurrentIndex(idx)
            self._btn_fill._color = s.value("color/fill", DEFAULTS["fill"])
            self._btn_fill._update_style()
            self._btn_back._color = s.value("color/back", DEFAULTS["back"])
            self._btn_back._update_style()
            self._chk_trans.setChecked(s.value("color/transparent", False, bool))
            self._sld_size.setValue(s.value("size/box", DEFAULTS["box_size"], int))
            self._sld_border.setValue(s.value("size/border", DEFAULTS["border"], int))
            self._sld_logo.setValue(s.value("logo/ratio", DEFAULTS["logo_ratio"], int))
            txt = s.value("input/text", "", str)
            if txt:
                self._input.setText(txt)

        def _save_config(self):
            s = self._settings
            s.setValue("theme/dark", self._dark)
            s.setValue("style/index", self._style_combo.currentIndex())
            s.setValue("color/fill", self._btn_fill.color)
            s.setValue("color/back", self._btn_back.color)
            s.setValue("color/transparent", self._chk_trans.isChecked())
            s.setValue("size/box", self._sld_size.value())
            s.setValue("size/border", self._sld_border.value())
            s.setValue("logo/ratio", self._sld_logo.value())
            s.setValue("input/text", self._input.text())

        def _reset_default(self):
            self._btn_fill._color = DEFAULTS["fill"]
            self._btn_fill._update_style()
            self._btn_back._color = DEFAULTS["back"]
            self._btn_back._update_style()
            self._chk_trans.setChecked(DEFAULTS["transparent"])
            self._style_combo.setCurrentIndex(DEFAULTS["style_index"])
            self._sld_size.setValue(DEFAULTS["box_size"])
            self._sld_border.setValue(DEFAULTS["border"])
            self._sld_logo.setValue(DEFAULTS["logo_ratio"])
            self._logo_zone.clear()
            self._status.showMessage("已重置默认参数")
            self._debounce.start()

        def _on_text_change(self, text):
            cnt = len(text)
            self._lbl_count.setText(f"{cnt}/{MAX_CHARS}")
            if cnt > MAX_CHARS:
                self._lbl_count.setStyleSheet(
                    f"color:{self.tc['char_count_warn']};font-size:11px;font-weight:bold;"
                )
            else:
                self._lbl_count.setStyleSheet(
                    f"color:{self.tc['char_count_ok']};font-size:11px;"
                )
            self._debounce.start()

        def _on_logo_ratio(self, val):
            self._lbl_logo_r.setText(f"{val/100:.2f}")
            if self._logo_bytes:
                self._debounce.start()

        def _on_logo_load(self, data):
            self._logo_bytes = data
            self._btn_clear_logo.setVisible(True)
            self._debounce.start()

        def _on_logo_clear(self):
            self._logo_bytes = None
            self._btn_clear_logo.setVisible(False)
            self._debounce.start()

        def _toggle_theme(self):
            self._dark = not self._dark
            self._apply_theme()
            self._generate()

        def _apply_theme(self):
            app = QApplication.instance()
            if app:
                app.setStyleSheet(DARK_QSS if self._dark else LIGHT_QSS)
            self._btn_fill.set_theme(self._dark)
            self._btn_back.set_theme(self._dark)
            self._logo_zone.apply_theme(self._dark)
            self._on_text_change(self._input.text())

        def _generate(self):
            text = self._input.text().strip()
            if not text:
                self._preview.setText("输入内容生成二维码")
                self._preview.setStyleSheet(
                    f"color:{self.tc['placeholder']};background:{self.tc['preview_bg']};border:2px solid {self.tc['preview_border']};border-radius:12px;"
                )
                self._current_img = None
                self._status.showMessage("请输入编码内容")
                return
            if len(text) > MAX_CHARS:
                self._preview.setText(f"内容超长({len(text)}>{MAX_CHARS})")
                self._status.showMessage("内容超长")
                self._current_img = None
                return
            style_key = STYLES_UI[self._style_combo.currentText()]
            fill = self._btn_fill.color
            back = (
                "transparent" if self._chk_trans.isChecked() else self._btn_back.color
            )
            box_size = self._spn_size.value()
            border = self._spn_border.value()
            logo_ratio = self._sld_logo.value() / 100
            try:
                img = generate(
                    data=text,
                    output=None,
                    fill=fill,
                    back=back,
                    box_size=box_size,
                    border=border,
                    style=style_key,
                    logo=None,
                    logo_ratio=logo_ratio,
                    quiet=True,
                )
                if self._logo_bytes:
                    from PIL import Image

                    buf = BytesIO(self._logo_bytes)
                    logo_img = Image.open(buf)
                    size = int(img.width * logo_ratio)
                    logo_img = logo_img.resize((size, size), Image.LANCZOS)
                    pad = 4
                    canvas = Image.new(
                        "RGBA", (size + pad * 2, size + pad * 2), (255, 255, 255, 255)
                    )
                    canvas.paste(logo_img, (pad, pad), logo_img)
                    pos = (
                        (img.width - canvas.width) // 2,
                        (img.height - canvas.width) // 2,
                    )
                    img.paste(canvas, pos, canvas)
                self._current_img = img
                pix = pil_to_qpixmap(img, 420)
                self._preview.setPixmap(pix)
                self._preview.setStyleSheet("")
                self._status.showMessage(f"生成成功 {img.width}×{img.height}")
            except Exception as e:
                self._preview.setText(f"生成失败:\n{str(e)}")
                self._status.showMessage(f"错误:{str(e)}")
                self._current_img = None

        def _copy(self):
            if not self._current_img:
                QMessageBox.warning(self, "提示", "请先生成二维码")
                return
            buf = BytesIO()
            self._current_img.save(buf, "PNG")
            buf.seek(0)
            mime = QMimeData()
            qimg = QImage()
            qimg.loadFromData(buf.read(), "PNG")
            mime.setImageData(qimg)
            QApplication.clipboard().setMimeData(mime)
            self._status.showMessage("已复制到剪贴板")

        def _export_png(self):
            if not self._current_img:
                QMessageBox.warning(self, "提示", "请先生成二维码")
                return
            path, _ = QFileDialog.getSaveFileName(
                self, "导出PNG", "qrcode.png", "PNG (*.png);;JPG (*.jpg)"
            )
            if not path:
                return
            try:
                ext = Path(path).suffix.lower()
                save_fmt = ext.lstrip(".") if ext else "png"
                img_save = self._current_img.copy()
                if save_fmt in ("jpg", "jpeg") and img_save.mode == "RGBA":
                    bg = Image.new("RGB", img_save.size, (255, 255, 255))
                    bg.paste(img_save, mask=img_save.split()[-1])
                    img_save = bg
                img_save.save(path, format=save_fmt.upper())
                self._status.showMessage(f"导出成功 {path}")
            except Exception as e:
                QMessageBox.critical(self, "导出失败", str(e))

        def _export_svg(self):
            if not self._current_img:
                QMessageBox.warning(self, "提示", "请先生成二维码")
                return
            path, _ = QFileDialog.getSaveFileName(
                self, "导出SVG", "qrcode.svg", "SVG (*.svg)"
            )
            if not path:
                return
            fill_rgb = parse_color(self._btn_fill.color)
            transp = self._chk_trans.isChecked()
            back_rgb = None if transp else parse_color(self._btn_back.color)
            try:
                save_svg(self._current_img, path, fill_rgb, back_rgb)
                self._status.showMessage(f"SVG导出成功 {path}")
            except Exception as e:
                QMessageBox.critical(self, "导出失败", str(e))

        def _on_preview_export(self, fmt):
            if fmt == "png":
                self._export_png()
            elif fmt == "svg":
                self._export_svg()

        def _zoom(self):
            if not self._current_img:
                return
            pix = pil_to_qpixmap(self._current_img, 1000)
            dlg = QMessageBox(self)
            dlg.setWindowTitle("放大预览")
            dlg.setIconPixmap(pix)
            dlg.exec()

        def closeEvent(self, event):
            try:
                self._save_config()
            except Exception:
                pass
            super().closeEvent(event)

    def main_gui():
        app = QApplication(sys.argv)
        app.setApplicationName(APP_NAME)
        app.setApplicationVersion(APP_VERSION)
        app.setOrganizationName(ORG_NAME)
        win = MainWindow()
        win.show()
        sys.exit(app.exec())


# 内部真正启动GUI的函数（仅Qt导入成功时定义）
def _run_app():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName(ORG_NAME)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


# 对外统一入口
def main_gui():
    _run_app()


if __name__ == "__main__":
    main_gui()

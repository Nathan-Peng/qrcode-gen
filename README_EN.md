# qrcode‑gen

<p align="center">
  <a href="https://pypi.org/project/qrcode-gen/" target="_blank">
    <img src="https://img.shields.io/pypi/v/qrcode-gen?style=for-the-badge" alt="PyPI">
  </a>
  <a href="https://pypi.org/project/qrcode-gen/" target="_blank">
    <img src="https://img.shields.io/pypi/pyversions/qrcode-gen?style=for-the-badge" alt="Python Version">
  </a>
  <a href="LICENSE" target="_blank">
    <img src="https://img.shields.io/github/license/Nathan-Peng/qrcode‑gen?style=for-the-badge" alt="License">
  </a>
  <a href="https://test.pypi.org/project/qrcode-gen/" target="_blank">
  </a>
</p>

## [简体中文](https://github.com/Nathan-Peng/qrcode-gen/blob/main/README.md) | English

A QR‑code generator with both **CLI** and **GUI**.
Supports PNG / SVG export, transparent background and custom parameters.
You can use it as a standalone tool or import it as a Python library.

## ✨ Features

- 🖥️ Dual‑mode: command‑line interface and graphical user interface
- 🖼️ Export PNG and SVG files
- 🎨 Custom size, border, color and transparent background
- 📦 Usable as a Python library
- ⚙️ GUI is an optional dependency; CLI works with minimal installation
- 🧪 Unit tests available, pre‑release validation on TestPyPI

## 📦 Installation

### Minimal install (CLI only)

```bash
pip install qrcode-gen
```

### Full install (CLI + GUI)

```bash
pip install "qrcode-gen[gui]"
```

## 🚀 Usage

### CLI

Basic QR‑code generation

```bash
qrcode-gen "https://example.com" -o output.png
```

Advanced options

```bash
qrcode-gen "Hello World" -o qr.png --size 300 --border 4
```

### Use as Python library

```python
import qrcode_gen

img = qrcode_gen.generate("https://example.com", quiet=True)
img.save("result.png")
```

### Launch GUI

```bash
qrcode-gen-gui
```

Or call from Python code:

```python
from qrcode_gen.gui import main_gui
main_gui()
```

## 🔧 Local Development & Test

```bash
git clone https://github.com/Nathan-Peng/qrcode-gen.git
cd qrcode-gen

python -m venv venv
# Windows
venv\Scripts\activate
# Linux / macOS
source venv/bin/activate

pip install -e ".[gui,test]"

# run unit tests
pytest tests/
```

### TestPyPI release workflow

```bash
pip install -U build twine
python -m build
twine check dist/*
twine upload --repository testpypi dist/*
```

## 📝 Release Notes

> ⚠️ PyPI release versions cannot be overwritten. Bump version number after every code change.
> Always test your package completely on TestPyPI before publishing to official PyPI.

## 📄 License

[MIT License](LICENSE)

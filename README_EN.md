# qrcode-gen

<p align="center">
  <a href="https://pypi.org/project/qrcode-gen/" target="_blank">
    <img src="https://img.shields.io/pypi/v/qrcode-gen?style=for-the-badge" alt="PyPI">
  </a>
  <a href="https://pypi.org/project/qrcode-gen/" target="_blank">
    <img src="https://img.shields.io/pypi/pyversions/qrcode-gen?style=for-the-badge" alt="Python Version">
  </a>
  <a href="LICENSE" target="_blank">
    <img src="https://img.shields.io/github/license/Nathan-Peng/qrcode-gen?style=for-the-badge" alt="License">
  </a>
  <a href="https://test.pypi.org/project/qrcode-gen/" target="_blank">TestPyPI</a>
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
# 8 pixels per QR module, with a four-module quiet zone
qrcode-gen "Hello World" -o qr.png --size 8 --border 4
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
# Windows Command Prompt
venv\Scripts\activate.bat
# Windows PowerShell
.\venv\Scripts\Activate.ps1
# Linux / macOS
source venv/bin/activate

pip install -e ".[gui,test]"

# run unit tests
pytest tests/
```

GitHub Actions tests Python 3.9–3.12 on Linux and Windows, with an additional
macOS/Python 3.12 compatibility run. A separate Qt offscreen job runs GUI tests.
The Windows job also runs both packaging scripts in build-and-check-only mode;
CI never uploads distributions.

### TestPyPI release workflow

On Windows PowerShell, run the script below to build, validate and upload to TestPyPI.
Pass `-SkipUpload` to build and validate only. PowerShell can also invoke the `.bat` script:

```powershell
python -m pip install -U build twine
# Choose one: upload, or build and validate only
.\build_testpypi.ps1
.\build_testpypi.ps1 -SkipUpload
```

```bat
python -m pip install -U build twine
build_testpypi.bat
build_testpypi.bat -SkipUpload
```

```bash
pip install -U build twine
python -m build
twine check dist/*
twine upload --repository testpypi dist/*
```

After uploading, install the TestPyPI package and check its version and CLI:

```bash
python -m pip install "qrcode[pil]>=7.4.0" "Pillow>=10.0.0"
python -m pip install --no-deps --index-url https://test.pypi.org/simple/ \
  "qrcode-gen==<version>"
qrcode-gen --version
```

### Automated publishing to PyPI

After the PyPI publishing workflow is merged, publishing a GitHub Release triggers
the release automation. The release tag must match the version in `pyproject.toml`
using the `v<version>` format (for example, `v0.1.0a1`). The workflow runs tests,
builds and validates the distributions, and publishes to PyPI using Trusted
Publishing only if those checks pass.

Before the first release, add a pending publisher under your PyPI account's
Publishing settings. Set the project name to `qrcode-gen`, GitHub owner to
`Nathan-Peng`, repository to `qrcode-gen`, workflow file to `publish-pypi.yml`,
and environment to `pypi`. The pending publisher becomes a regular publisher
after the first successful upload. No PyPI API token is needed.

## 📝 Release Notes

> ⚠️ PyPI release versions cannot be reused. Test the distribution on TestPyPI before publishing, and use a new version for each release.

## 📄 License

[MIT License](LICENSE)

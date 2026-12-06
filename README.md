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

## 简体中文 | [English](https://github.com/Nathan-Peng/qrcode-gen/blob/main/README_EN.md)

一个同时支持**命令行(CLI)** 和**图形界面(GUI)** 的二维码生成工具。
可输出 PNG、SVG，支持透明背景、自定义参数，既可以作为独立工具使用，也能作为 Python 库嵌入你的代码。

## ✨ 功能特性

- 🖥️ **双运行模式**：命令行快速生成 / 可视化GUI窗口操作
- 🖼️ 支持 PNG、SVG 格式导出
- 🎨 自定义二维码尺寸、边距、颜色、透明背景
- 📦 可作为 Python 库导入调用
- ⚙️ GUI 为可选依赖，仅安装基础包即可使用命令行功能
- 🧪 完整单元测试，支持 TestPyPI 预发布验证

## 📦 安装

### 基础安装（仅命令行CLI）

```bash
pip install qrcode-gen
```

### 完整安装（CLI + GUI图形界面）

```bash
pip install "qrcode-gen[gui]"
```

## 🚀 使用示例

### 命令行 CLI

生成简单二维码

```bash
qrcode-gen "https://example.com" -o output.png
```

更多参数

```bash
# 每个二维码模块 8 像素，静区边框 4 个模块
qrcode-gen "Hello World" -o qr.png --size 8 --border 4
```

### 作为 Python 库调用

```python
import qrcode_gen

# 生成二维码图片
img = qrcode_gen.generate("https://example.com", quiet=True)
img.save("result.png")
```

### 启动GUI图形界面

```bash
qrcode-gen-gui
```

或者在代码内启动

```python
from qrcode_gen.gui import main_gui
main_gui()
```

## 🔧 本地开发 & 测试

```bash
# 克隆仓库
git clone https://github.com/Nathan-Peng/qrcode-gen.git
cd qrcode-gen

# 创建虚拟环境，安装开发依赖
python -m venv venv
# Windows Command Prompt
venv\Scripts\activate.bat
# Windows PowerShell
.\venv\Scripts\Activate.ps1
# Linux/macOS
source venv/bin/activate

# 以可编辑模式安装项目及测试依赖
pip install -e ".[gui,test]"

# 运行单元测试
pytest tests/
```

GitHub Actions 会在 Linux 和 Windows 上测试 Python 3.9–3.12，并在 macOS/Python 3.12
执行兼容性测试。独立的 Qt offscreen job 运行 GUI 测试；Windows job 还会分别执行
PowerShell 和 Command Prompt 打包脚本的仅构建/检查模式，不会上传发行包。

### TestPyPI 打包测试流程

Windows PowerShell 可运行以下脚本，默认会构建、检查并上传到 TestPyPI；
加 `-SkipUpload` 可只构建和检查。PowerShell 也可以运行 `.bat` 脚本：

```powershell
python -m pip install -U build twine
# 二选一：上传，或只构建和检查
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

上传后可从 TestPyPI 安装并检查版本与 CLI：

```bash
python -m pip install "qrcode[pil]>=7.4.0" "Pillow>=10.0.0"
python -m pip install --no-deps --index-url https://test.pypi.org/simple/ \
  "qrcode-gen==<version>"
qrcode-gen --version
```

### 自动发布到 PyPI

合并 PyPI 发布 workflow 后，发布 GitHub Release 会触发自动发布。Release 标签必须与
`pyproject.toml` 中的版本一致，格式为 `v<version>`（例如 `v0.1.0a1`）。工作流会先运行
测试、构建并检查发行包，全部通过后才通过 Trusted Publishing 发布到 PyPI。

首次发布前，在 PyPI 账户的 Publishing 设置中添加 pending publisher，项目名填
`qrcode-gen`，并指定 GitHub 组织 `Nathan-Peng`、仓库 `qrcode-gen`、workflow 文件
`publish-pypi.yml` 和 environment `pypi`。首次成功发布后，pending publisher 会转为正式
publisher。无需创建或保存 PyPI API token。

## 📝 发布提示

> ⚠️ 已上传到 PyPI 的版本号不可复用。正式发布前请先在 TestPyPI 验证发行包，
> 并确保每次正式发布都使用尚未发布过的新版本号。

## 📄 许可证

[MIT License](LICENSE)

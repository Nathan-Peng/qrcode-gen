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
# 指定尺寸、边距
qrcode-gen "Hello World" -o qr.png --size 300 --border 4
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
git clone https://github.com/你的用户名/qrcode-gen.git
cd qrcode-gen

# 创建虚拟环境，安装开发依赖
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate

# 以可编辑模式安装项目及测试依赖
pip install -e ".[gui,test]"

# 运行单元测试
pytest tests/
```

### TestPyPI 打包测试流程

```bash
pip install -U build twine
python -m build
twine check dist/*
twine upload --repository testpypi dist/*
```

## 📝 发布提示

> ⚠️ PyPI 版本号一旦上传不可复用，每次修改代码必须递增版本号。
> 正式发布前请务必在 TestPyPI 完成全流程安装测试。

## 📄 许可证

[MIT License](LICENSE)

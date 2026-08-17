from __future__ import annotations
import os
import shutil
import sys
from pathlib import Path
from io import BytesIO
from typing import Tuple
import qrcode
from PIL import Image, ImageColor

RGB = Tuple[int, int, int]
STYLES_MAP = {
    "square": "SquareModuleDrawer",
    "rounded": "RoundedModuleDrawer",
    "circle": "CircleModuleDrawer",
    "gapped-square": "GappedSquareModuleDrawer",
    "vertical-bars": "VerticalBarsDrawer",
    "horizontal-bars": "HorizontalBarsDrawer",
}
DEFAULT_LOGO_RATIO = 0.22
MAX_CHARS = 4296


def parse_color(name: str) -> RGB:
    try:
        return ImageColor.getrgb(name)
    except ValueError:
        raise ValueError(f"Invalid color '{name}'") from None


def to_rgba(img: Image.Image) -> Image.Image:
    return img if img.mode == "RGBA" else img.convert("RGBA")


def terminal_width() -> int:
    try:
        cols, _ = shutil.get_terminal_size(fallback=(80, 24))
        return max(cols, 40)
    except Exception:
        return 80


def guess_format(output: str) -> str:
    ext = Path(output).suffix.lstrip(".").lower()
    known = {"jpg", "jpeg", "bmp", "gif", "webp", "svg"}
    return ext if ext in known else "png"


def shorten_text(data: str, max_len=60) -> str:
    return data if len(data) <= max_len else data[: max_len - 3] + "..."


def print_terminal_qr(img: Image.Image) -> None:
    term_cols = terminal_width()
    target = min(term_cols, 80)
    bw = img.convert("1")
    bbox = bw.getbbox()
    if bbox:
        bw = bw.crop(bbox)
    s = max(1, bw.width // target)
    w, h = bw.width // s, bw.height // s
    small = bw.resize((w, h), Image.NEAREST)
    try:
        term_rows = shutil.get_terminal_size(fallback=(80, 24)).lines - 4
        if h > term_rows:
            s2 = max(1, h // term_rows + 1)
            w, h = w // s2, h // s2
            small = bw.resize((w, h), Image.NEAREST)
    except Exception:
        pass
    buf = [""]
    for y in range(h):
        line = "".join("██" if small.getpixel((x, y)) == 0 else "  " for x in range(w))
        buf.append(line)
    buf.append("")
    sys.stdout.write("\n".join(buf) + "\n")


def overlay_logo(qr_img: Image.Image, logo_path: str, ratio: float) -> Image.Image:
    if not os.path.isfile(logo_path):
        raise FileNotFoundError(f"Logo not found: {logo_path}")
    logo = to_rgba(Image.open(logo_path))
    size = int(qr_img.width * ratio)
    logo = logo.resize((size, size), Image.LANCZOS)
    pad = 4
    canvas = Image.new("RGBA", (size + pad * 2, size + pad * 2), (255, 255, 255, 255))
    canvas.paste(logo, (pad, pad), logo)
    pos = ((qr_img.width - canvas.width) // 2, (qr_img.height - canvas.height) // 2)
    out = to_rgba(qr_img)
    out.paste(canvas, pos, canvas)
    return out


def build_qr(data: str, box_size: int, border: int) -> qrcode.QRCode:
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=box_size,
        border=border,
    )
    qr.add_data(data)
    qr.make(fit=True)
    return qr


def render_image(
    qr: qrcode.QRCode, fill: RGB, back: RGB, style_key: str
) -> Image.Image:
    if style_key == "square":
        return qr.make_image(fill_color=fill, back_color=back)
    from qrcode.image.styledpil import StyledPilImage
    from qrcode.image.styles.colormasks import SolidFillColorMask
    from qrcode.image.styles.moduledrawers import pil as drawers

    cls_name = STYLES_MAP[style_key]
    drawer_cls = getattr(drawers, cls_name)
    return qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=drawer_cls(),
        color_mask=SolidFillColorMask(front_color=fill, back_color=back),
    )


def apply_transparency(img: Image.Image, back_rgb: RGB) -> Image.Image:
    img = to_rgba(img)
    pixels = img.load()
    target = (*back_rgb, 255)
    w, h = img.size
    for y in range(h):
        for x in range(w):
            if pixels[x, y] == target:
                pixels[x, y] = (0, 0, 0, 0)
    return img


def save_svg(img: Image.Image, path: str, fill_rgb: RGB, back_rgb: RGB | None):
    target_modules = 50
    scale = max(1, img.width // target_modules)
    small = img.resize((img.width // scale, img.height // scale), Image.NEAREST)
    small = to_rgba(small)
    w, h = small.size
    fill_hex = f"#{fill_rgb[0]:02x}{fill_rgb[1]:02x}{fill_rgb[2]:02x}"
    back_color = (
        "none"
        if back_rgb is None
        else f"#{back_rgb[0]:02x}{back_rgb[1]:02x}{back_rgb[2]:02x}"
    )
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w*4}" height="{h*4}">'
    ]
    if back_color != "none":
        lines.append(f'  <rect width="{w}" height="{h}" fill="{back_color}"/>')
    rects = []
    for y in range(h):
        for x in range(w):
            r, g, b, a = small.getpixel((x, y))
            if a > 0 and not (back_rgb is not None and (r, g, b) == back_rgb):
                rects.append(
                    f'  <rect x="{x}" y="{y}" width="1" height="1" fill="{fill_hex}"/>'
                )
    lines.extend(rects)
    lines.append("</svg>")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def read_stdin() -> str:
    if sys.stdin.isatty():
        return ""
    return sys.stdin.read().strip()


def generate(
    data: str,
    output: str | None = None,
    fill: str = "black",
    back: str = "white",
    box_size: int = 10,
    border: int = 2,
    style: str = "square",
    logo: str | None = None,
    logo_ratio: float = DEFAULT_LOGO_RATIO,
    quiet: bool = False,
) -> Image.Image:
    if output:
        fmt = guess_format(output)
        if not Path(output).suffix:
            output = f"{output}.{fmt}"
    fill_rgb = parse_color(fill)
    transparent = back.lower() == "transparent"
    back_rgb = parse_color("white") if transparent else parse_color(back)
    if not quiet and output:
        print(f"Data: {shorten_text(data)} | Style: {style} | Size: {box_size}px")
    qr = build_qr(data, box_size, border)
    img = render_image(qr, fill_rgb, back_rgb, style)
    if transparent:
        img = apply_transparency(img, back_rgb)
    if logo:
        img = overlay_logo(img, logo, logo_ratio)
    if output:
        fmt = guess_format(output)
        if fmt == "svg":
            save_svg(img, output, fill_rgb, None if transparent else back_rgb)
        else:
            img.save(output)
        if not quiet:
            print(f"Saved to {output} ({img.width}×{img.height})")
    else:
        print_terminal_qr(img)
    return img


def pil_to_qpixmap(pil_img: Image.Image, max_size: int = 420):
    w, h = pil_img.size
    if w > max_size or h > max_size:
        scale = max_size / max(w, h)
        pil_img = pil_img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    if pil_img.mode not in ("RGBA", "RGB"):
        pil_img = pil_img.convert("RGBA")
    buf = BytesIO()
    pil_img.save(buf, format="PNG")
    buf.seek(0)
    from PySide6.QtGui import QImage, QPixmap

    qim = QImage()
    qim.loadFromData(buf.read(), "PNG")
    return QPixmap.fromImage(qim)

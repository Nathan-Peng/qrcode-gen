from __future__ import annotations
import base64
import shutil
import sys
from pathlib import Path
from io import BytesIO
from typing import Tuple
import qrcode
from qrcode.exceptions import DataOverflowError
from PIL import Image, ImageChops, ImageColor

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
        color = ImageColor.getrgb(name)
    except ValueError:
        raise ValueError(f"Invalid color '{name}'") from None
    if len(color) != 3:
        raise ValueError("Colors must be opaque RGB values")
    return color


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


def overlay_logo(qr_img: Image.Image, logo_data: bytes, ratio: float) -> Image.Image:
    with Image.open(BytesIO(logo_data)) as source:
        logo = source.convert("RGBA")
    size = max(1, int(qr_img.width * ratio))
    logo.thumbnail((size, size), Image.LANCZOS)
    pad = 4
    canvas = Image.new(
        "RGBA",
        (size + pad * 2, size + pad * 2),
        (255, 255, 255, 255),
    )
    logo_pos = ((size - logo.width) // 2 + pad, (size - logo.height) // 2 + pad)
    canvas.paste(logo, logo_pos, logo)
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
    try:
        qr.make(fit=True)
    except DataOverflowError:
        raise ValueError("data exceeds the maximum QR code capacity") from None
    except ValueError as exc:
        if "Invalid version (was 41, expected 1 to 40)" not in str(exc):
            raise
        raise ValueError("data exceeds the maximum QR code capacity") from None
    return qr


def render_image(
    qr: qrcode.QRCode, fill: RGB, back: RGB, style_key: str
) -> Image.Image:
    if style_key == "square":
        return qr.make_image(fill_color=fill, back_color=back).get_image()
    from qrcode.image.styledpil import StyledPilImage
    from qrcode.image.styles.colormasks import SolidFillColorMask
    from qrcode.image.styles.moduledrawers import pil as drawers

    cls_name = STYLES_MAP[style_key]
    drawer_cls = getattr(drawers, cls_name)
    return qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=drawer_cls(),
        color_mask=SolidFillColorMask(front_color=fill, back_color=back),
    ).get_image()


def apply_transparency(img: Image.Image, back_rgb: RGB) -> Image.Image:
    img = to_rgba(img)
    red, green, blue, alpha = img.split()
    is_background = Image.new("L", img.size, 255)
    for channel, background in zip((red, green, blue), back_rgb):
        equal = channel.point(
            [0 if value == background else 255 for value in range(256)]
        )
        is_background = ImageChops.multiply(is_background, equal)
    img.putalpha(ImageChops.multiply(alpha, is_background))
    return img


def save_svg(
    qr: qrcode.QRCode,
    path: str,
    fill_rgb: RGB,
    back_rgb: RGB | None,
    style_key: str,
    logo_data: bytes | None = None,
    logo_ratio: float = DEFAULT_LOGO_RATIO,
    box_size: int = 10,
):
    matrix = qr.get_matrix()
    width = len(matrix)
    fill_hex = f"#{fill_rgb[0]:02x}{fill_rgb[1]:02x}{fill_rgb[2]:02x}"
    back_hex = (
        None
        if back_rgb is None
        else f"#{back_rgb[0]:02x}{back_rgb[1]:02x}{back_rgb[2]:02x}"
    )
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {width} {width}" width="{width * 4}" '
        f'height="{width * 4}">'
    ]
    if back_hex:
        lines.append(f'<rect width="{width}" height="{width}" fill="{back_hex}"/>')
    if style_key == "square":
        paths = []
        for y, row in enumerate(matrix):
            x = 0
            while x < width:
                if not row[x]:
                    x += 1
                    continue
                start = x
                while x < width and row[x]:
                    x += 1
                paths.append(f"M{start} {y}h{x - start}v1h-{x - start}z")
        lines.append(f'<path fill="{fill_hex}" d="{"".join(paths)}"/>')
    else:
        shapes = []
        for y, row in enumerate(matrix):
            for x, dark in enumerate(row):
                if not dark:
                    continue
                if style_key == "rounded":
                    shapes.append(
                        f'<rect x="{x}" y="{y}" width="1" height="1" rx=".22"/>'
                    )
                elif style_key == "circle":
                    shapes.append(f'<circle cx="{x + 0.5}" cy="{y + 0.5}" r=".5"/>')
                elif style_key == "gapped-square":
                    shapes.append(
                        f'<rect x="{x + 0.1}" y="{y + 0.1}" width=".8" height=".8"/>'
                    )
                elif style_key == "vertical-bars":
                    shapes.append(
                        f'<rect x="{x + 0.25}" y="{y}" width=".5" height="1"/>'
                    )
                elif style_key == "horizontal-bars":
                    shapes.append(
                        f'<rect x="{x}" y="{y + 0.25}" width="1" height=".5"/>'
                    )
        lines.append(f'<g fill="{fill_hex}">{"".join(shapes)}</g>')
    if logo_data:
        with Image.open(BytesIO(logo_data)) as logo:
            logo_format = (logo.format or "").upper()
        mime_type = Image.MIME.get(logo_format)
        if mime_type is None:
            raise ValueError(f"Unsupported logo format for SVG: {logo_format}")
        image_data = base64.b64encode(logo_data).decode("ascii")
        logo_size = width * logo_ratio
        pad = 4 / box_size
        x = (width - logo_size - 2 * pad) / 2
        y = (width - logo_size - 2 * pad) / 2
        lines.append(
            f'<rect x="{x}" y="{y}" width="{logo_size + 2 * pad}" '
            f'height="{logo_size + 2 * pad}" fill="#ffffff"/>'
        )
        lines.append(
            f'<image x="{x + pad}" y="{y + pad}" width="{logo_size}" '
            f'height="{logo_size}" href="data:{mime_type};base64,{image_data}" '
            'preserveAspectRatio="xMidYMid meet"/>'
        )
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
    if not isinstance(data, str):
        raise TypeError("data must be a string")
    if not isinstance(box_size, int) or box_size < 1:
        raise ValueError("box_size must be a positive integer")
    if not isinstance(border, int) or border < 0:
        raise ValueError("border must be a non-negative integer")
    if style not in STYLES_MAP:
        raise ValueError(f"Unsupported style '{style}'")
    if not 0 < logo_ratio <= 0.3:
        raise ValueError("logo_ratio must be greater than 0 and at most 0.3")
    if len(data) > MAX_CHARS:
        raise ValueError(f"data exceeds the maximum of {MAX_CHARS} characters")
    if output:
        fmt = guess_format(output)
        if not Path(output).suffix:
            output = f"{output}.{fmt}"
    fill_rgb = parse_color(fill)
    transparent = back.lower() == "transparent"
    back_rgb = parse_color("white") if transparent else parse_color(back)
    logo_data = None
    if logo:
        logo_path = Path(logo)
        if not logo_path.is_file():
            raise FileNotFoundError(f"Logo not found: {logo}")
        logo_data = logo_path.read_bytes()
    if not quiet and output:
        print(f"Data: {shorten_text(data)} | Style: {style} | Size: {box_size}px")
    qr = build_qr(data, box_size, border)
    img = render_image(qr, fill_rgb, back_rgb, style)
    if transparent:
        img = apply_transparency(img, back_rgb)
    if logo_data:
        img = overlay_logo(img, logo_data, logo_ratio)
    if output:
        fmt = guess_format(output)
        if fmt == "svg":
            save_svg(
                qr,
                output,
                fill_rgb,
                None if transparent else back_rgb,
                style,
                logo_data,
                logo_ratio,
                box_size,
            )
        else:
            image_to_save = img
            if fmt in ("jpg", "jpeg") and img.mode == "RGBA":
                image_to_save = Image.new("RGB", img.size, back_rgb)
                image_to_save.paste(img, mask=img.getchannel("A"))
            image_to_save.save(output)
        if not quiet:
            print(f"Saved to {output} ({img.width}×{img.height})")
    elif not quiet:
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

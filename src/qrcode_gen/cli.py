from __future__ import annotations
import argparse
import sys
from .core import generate, read_stdin, STYLES_MAP, MAX_CHARS
from . import __version__


def main(argv=None):
    style_list = ", ".join(STYLES_MAP.keys())
    parser = argparse.ArgumentParser(
        prog="qrcode-gen",
        description="QR Code Generator CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Examples:
  qrcode-gen "https://github.com"
  qrcode-gen "test" -o qr --style rounded --logo logo.png
  echo "data" | qrcode-gen -o out.svg --back transparent
Styles: {style_list}
""",
    )
    parser.add_argument("data", nargs="?", help="QR content, read stdin if empty")
    parser.add_argument("-o", "--output", help="Output file path")
    parser.add_argument("-f", "--fill", default="black", help="Foreground color")
    parser.add_argument(
        "-b", "--back", default="white", help="Background, transparent for alpha"
    )
    parser.add_argument("-s", "--size", type=int, default=10, help="Module pixel size")
    parser.add_argument("--border", type=int, default=2, help="Border module count")
    parser.add_argument("--style", default="square", choices=list(STYLES_MAP.keys()))
    parser.add_argument("--logo", help="Center logo image path")
    parser.add_argument(
        "-r",
        "--logo-ratio",
        type=float,
        default=0.22,
        help="Logo width ratio (0 < ratio <= 0.3)",
    )
    parser.add_argument("-q", "--quiet", action="store_true")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--list-styles", action="store_true")

    raw_args = sys.argv[1:] if argv is None else argv
    if "--list-styles" in raw_args:
        print("Available styles:")
        for k in STYLES_MAP:
            print(f"  {k}")
        return

    args = parser.parse_args(raw_args)
    data = args.data or read_stdin()
    if not data:
        parser.print_help()
        sys.exit(2)
    if len(data) > MAX_CHARS:
        print(f"Error: Max {MAX_CHARS} chars", file=sys.stderr)
        sys.exit(2)
    try:
        generate(
            data=data,
            output=args.output,
            fill=args.fill,
            back=args.back,
            box_size=args.size,
            border=args.border,
            style=args.style,
            logo=args.logo,
            logo_ratio=args.logo_ratio,
            quiet=args.quiet,
        )
    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

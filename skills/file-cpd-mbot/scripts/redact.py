#!/usr/bin/env python3
"""Redact proof files. Needs Pillow. PDF input needs poppler-utils."""
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps


class RedactError(Exception):
    pass


def need(tool):
    if not shutil.which(tool):
        raise RedactError(f"{tool} not found. Install poppler-utils.")
    return tool


def rasterise(source, dpi):
    """Return one RGB image per page. A PDF loses its text layer here, on purpose."""
    if source.suffix.lower() != ".pdf":
        # Phone photos store rotation in EXIF. Apply it, so coordinates match what a viewer shows.
        return [ImageOps.exif_transpose(Image.open(source)).convert("RGB")]
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([need("pdftoppm"), "-r", str(dpi), "-png", str(source), f"{tmp}/page"], check=True)
        return [Image.open(p).convert("RGB") for p in sorted(Path(tmp).glob("page*.png"))]


def save(pages, target, dpi):
    if target.suffix.lower() == ".pdf":
        pages[0].save(target, save_all=True, append_images=pages[1:], resolution=dpi)
    elif len(pages) > 1:
        raise RedactError(f"{len(pages)} pages need a .pdf output, not {target.name}")
    else:
        pages[0].save(target, quality=90)


def parse_region(text, pages):
    """'x1,y1,x2,y2' for page 1, or 'page:x1,y1,x2,y2'."""
    page, _, numbers = text.rpartition(":")
    try:
        index = int(page or 1) - 1
        x1, y1, x2, y2 = (int(n) for n in numbers.split(","))
    except ValueError:
        raise RedactError(f"bad region {text!r}. Use x1,y1,x2,y2 or page:x1,y1,x2,y2")
    if not 0 <= index < len(pages):
        raise RedactError(f"region {text!r}: the file has {len(pages)} page(s)")
    width, height = pages[index].size
    if not (0 <= x1 < x2 <= width and 0 <= y1 < y2 <= height):
        raise RedactError(f"region {text!r} is outside the {width}x{height} page")
    return index, (x1, y1, x2, y2)


def black_boxes(pages, regions):
    for index, box in regions:
        ImageDraw.Draw(pages[index]).rectangle((box[0], box[1], box[2] - 1, box[3] - 1), fill="black")
    return pages


def blur_ellipses(pages, regions, radius):
    for index, box in regions:
        page = pages[index]
        mask = Image.new("L", page.size, 0)
        ImageDraw.Draw(mask).ellipse(box, fill=255)
        size = radius or max(8, min(box[2] - box[0], box[3] - box[1]) / 4)
        pages[index] = Image.composite(page.filter(ImageFilter.GaussianBlur(size)), page, mask)
    return pages


def keep_regions(pages, regions, radius):
    result = []
    for index, page in enumerate(pages):
        blurred = page.filter(ImageFilter.GaussianBlur(radius or max(12, min(page.size) / 60)))
        for target, box in regions:
            if target == index:
                blurred.paste(page.crop(box), box[:2])
        result.append(blurred)
    return result


def parse_pages(text):
    numbers = []
    for part in text.split(","):
        first, _, last = part.partition("-")
        try:
            numbers += range(int(first), int(last or first) + 1)
        except ValueError:
            raise RedactError(f"bad page list {text!r}. Use 1,3-4")
    if not numbers or min(numbers) < 1:
        raise RedactError(f"bad page list {text!r}. Pages start at 1")
    return numbers


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    helps = {
        "render": "write each page as PNG so you can read coordinates",
        "boxes": "paint black boxes",
        "faces": "blur ellipses, one per face",
        "keep": "blur everything outside the kept regions",
        "pages": "keep only some PDF pages, as images",
    }
    for name, text in helps.items():
        sub = commands.add_parser(name, help=text)
        sub.add_argument("source", type=Path)
        sub.add_argument("target", type=Path)
        sub.add_argument("--dpi", type=int, default=150)
        if name in ("boxes", "faces", "keep"):
            sub.add_argument("--region", action="append", required=True, help="[page:]x1,y1,x2,y2")
        if name in ("faces", "keep"):
            sub.add_argument("--radius", type=float, help="default: scales with the region")
        if name == "pages":
            sub.add_argument("--pages", required=True, help="for example 1,3-4")
    return parser


def run(args):
    if args.source.resolve() == args.target.resolve():
        raise RedactError("source and target are the same file. Keep the source in original/")
    if not args.source.is_file():
        raise RedactError(f"file not found: {args.source}")
    pages = rasterise(args.source, args.dpi)
    if args.command == "pages":
        numbers = parse_pages(args.pages)
        if max(numbers) > len(pages):
            raise RedactError(f"the file has {len(pages)} page(s)")
        save([pages[n - 1] for n in numbers], args.target, args.dpi)
        print(f"wrote {args.target}. It holds images only, without the source text or metadata.")
        return
    if args.command == "render":
        for number, page in enumerate(pages, 1):
            path = args.target.with_name(f"{args.target.stem}-{number}.png")
            page.save(path)
            print(f"{path} {page.width}x{page.height}")
        return
    regions = [parse_region(text, pages) for text in args.region]
    if args.command == "boxes":
        pages = black_boxes(pages, regions)
    elif args.command == "faces":
        pages = blur_ellipses(pages, regions, args.radius)
    else:
        pages = keep_regions(pages, regions, args.radius)
    save(pages, args.target, args.dpi)
    print(f"wrote {args.target}. Render it and look at it before upload.")


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        run(args)
    except (RedactError, subprocess.CalledProcessError) as error:
        print(f"ERROR {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

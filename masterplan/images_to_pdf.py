"""Optionally compress master plan images and combine them into one PDF."""

import argparse
from pathlib import Path

import img2pdf
from PIL import Image


def page_number(path: Path) -> int:
    """Return the number from a name such as page_137.jpg."""
    return int(path.stem.rsplit("_", 1)[-1])


def compress_images(images: list[Path], quality: int) -> Path:
    """Compress images into a separate directory and return its path."""
    output_dir = images[0].parent.with_name(
        f"{images[0].parent.name}_compressed_{quality}"
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    for source in images:
        destination = output_dir / source.name
        with Image.open(source) as image:
            image.convert("RGB").save(destination, "JPEG", quality=quality, optimize=True)
        print(f"Compressed {source.name}")

    return output_dir


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--input", type=Path, default=Path("masterplan_pages"))
parser.add_argument("--output", type=Path, default=Path("dhanbad_masterplan.pdf"))
parser.add_argument(
    "--compress",
    type=int,
    metavar="QUALITY",
    help="JPEG quality from 1 (smallest) to 95 (best)",
)
args = parser.parse_args()

if args.compress is not None and not 1 <= args.compress <= 95:
    parser.error("--compress must be between 1 and 95")

image_files = sorted(args.input.glob("page_*.jpg"), key=page_number)
if not image_files:
    parser.error(f"no page_*.jpg images found in {args.input}")

if args.compress is not None:
    image_dir = compress_images(image_files, args.compress)
    image_files = sorted(image_dir.glob("page_*.jpg"), key=page_number)

with args.output.open("wb") as pdf_file:
    pdf_file.write(img2pdf.convert([str(path) for path in image_files]))

print(f"Created {args.output} from {len(image_files)} pages")
"""Download Dhanbad Master Plan pages as JPEG images."""

import argparse
from pathlib import Path
import time
from urllib.request import Request, urlopen


IMAGE_URL = (
    "https://img.yumpu.com/62105220/{page}/1900x2458/"
    "dhanbad-master-plan-draft.jpg"
)
REQUEST_DELAY_SECONDS = 2


def download_page(page: int, output_dir: Path) -> None:
    """Download one report page unless it already exists."""
    output_file = output_dir / f"page_{page:03}.jpg"
    if output_file.exists():
        print(f"Skipping {output_file}")
        return

    request = Request(IMAGE_URL.format(page=page), headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request) as response:
        output_file.write_bytes(response.read())
    print(f"Downloaded {output_file}")


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--start", type=int, default=137, help="first page (default: 137)")
parser.add_argument("--end", type=int, help="last page; defaults to --start")
parser.add_argument("--output", type=Path, default=Path("masterplan_pages"))
args = parser.parse_args()

end_page = args.end if args.end is not None else args.start
if not 1 <= args.start <= end_page <= 277:
    parser.error("page range must be between 1 and 277")

args.output.mkdir(parents=True, exist_ok=True)
for page_number in range(args.start, end_page + 1):
    download_page(page_number, args.output)
    if page_number < end_page:
        time.sleep(REQUEST_DELAY_SECONDS)
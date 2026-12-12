"""Dev helper: render the LS213 cover to a PDF and a PNG preview."""
import subprocess
import sys
from pathlib import Path

import pymupdf as fitz

HERE = Path(__file__).resolve().parent


def render(html, pdf):
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox',
                    '--no-pdf-header-footer', '--virtual-time-budget=25000',
                    '--print-to-pdf=' + str(pdf), Path(html).resolve().as_uri()],
                   check=True, capture_output=True)
    return pdf


def cover_preview(out=None, dpi=110):
    """Build the cover from cover213.html and save a PNG preview of page 1."""
    import cover_build
    cover_build.main()
    out = Path(out) if out else HERE / 'out' / 'cov_preview.png'
    doc = fitz.open(HERE / 'out' / 'cover_clone.pdf')
    doc[0].get_pixmap(dpi=dpi).save(out)
    print(out)
    return out


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'cover':
        cover_preview()
    else:
        print('usage: python3 render.py cover')

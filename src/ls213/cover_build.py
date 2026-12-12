"""Render the cover page (cover213.html) to out/cover_clone.pdf.

merge2.py reads out/cover_clone.pdf, so this runs before it.
The title block keeps the same left:135pt / width:460pt anchor as the other
five covers; its top is 345pt instead of 338pt because a smaller type size
centres differently inside a 1.1 line box, and this keeps the title ink at the
same height as the rest of the set.
"""
import subprocess
from pathlib import Path

import pymupdf as fitz

HERE = Path(__file__).resolve().parent
OUT = HERE / 'out'


def main():
    OUT.mkdir(exist_ok=True)
    pdf = OUT / 'cover_clone.pdf'
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox',
                    '--no-pdf-header-footer', '--virtual-time-budget=15000',
                    '--print-to-pdf=' + str(pdf), (HERE / 'cover213.html').as_uri()],
                   check=True, capture_output=True)
    doc = fitz.open(pdf)
    if doc.page_count != 1:
        raise SystemExit(f'cover must be one page, got {doc.page_count}')
    print('cover page', pdf)


if __name__ == '__main__':
    main()

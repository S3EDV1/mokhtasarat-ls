import subprocess
import sys
import fitz
from PIL import Image

BUILD = '/downloads/build'


def render(html, pdf):
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox',
                    '--no-pdf-header-footer', '--virtual-time-budget=25000',
                    '--print-to-pdf=' + pdf, 'file://' + html],
                   check=True, capture_output=True)
    return pdf


def cmp_pages(pdf, refpage, out, dpi=110):
    a = fitz.open(pdf)[0]
    a.get_pixmap(dpi=dpi).save('/tmp/_a.png')
    b = fitz.open('/downloads/LS211_ref.pdf')[refpage]
    b.get_pixmap(dpi=dpi).save('/tmp/_b.png')
    ia = Image.open('/tmp/_a.png')
    ib = Image.open('/tmp/_b.png')
    o = Image.new('RGB', (ia.width + ib.width + 12, max(ia.height, ib.height)), 'white')
    o.paste(ib, (0, 0))
    o.paste(ia, (ib.width + 12, 0))
    o.save(out)
    print(out, o.size)


if __name__ == '__main__':
    if sys.argv[1] == 'cover':
        render(BUILD + '/cover.html', BUILD + '/out/cover.pdf')
        cmp_pages(BUILD + '/out/cover.pdf', 0, BUILD + '/cov_cmp.png')

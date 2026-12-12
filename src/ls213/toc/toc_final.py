import subprocess, pathlib, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from toc_c import CSS, render_page
import pagemap

# Titles only: every page number is read from the paginated output, so the
# contents page cannot drift from the pages that actually exist.
LEC_TITLES = ["الإطار العام وتكوين شركة التضامن", "حصص رأس المال والمسحوبات والفوائد",
              "مكافأة الشريك المدير والتأمين على الحياة", "الحسابات الختامية في شركات الأشخاص",
              "تعديل عقد شركة التضامن", "انضمام شريك جديد للشركة",
              "انفصال شريك وتحديد حقوقه", "انقضاء وتصفية شركة التضامن",
              "شركات الأموال وتكوين شركات المساهمة", "مراجعة نهائية على المنهج"]
SEC_TITLES = ["تكوين شركة التضامن", "مسحوبات الشركاء والفوائد",
              "فوائد الشركاء ومكافأة الإدارة والتأمين", "الحسابات الختامية لشركة التضامن",
              "تعديل عقد الشركة وزيادة رأس المال وتخفيضه", "انضمام شريك وإعادة التقدير والشهرة",
              "انفصال شريك وتحديد حقوقه", "انقضاء الشركة والتصفية",
              "شركات الأموال وتكوين شركات المساهمة"]

lec_pages, sec_pages = pagemap.build()
if len(lec_pages) != len(LEC_TITLES) or len(sec_pages) != len(SEC_TITLES):
    raise SystemExit(f'page map mismatch: {len(lec_pages)} lectures / {len(sec_pages)} sections')
LEC = list(zip(LEC_TITLES, lec_pages))
SEC = list(zip(SEC_TITLES, sec_pages))

groups = [
    ("المحاضرات", [(i, title, page) for i, (title, page) in enumerate(LEC, 1)]),
    ("السكاشن", [(i, title, page) for i, (title, page) in enumerate(SEC, 1)]),
]
markup = render_page(groups, "LS213 · محاسبة الشركات", "محاسبة الشركات · LS213", page_number=2)
doc = ("<!DOCTYPE html><html dir='rtl' lang='ar'><head><meta charset='utf-8'>"
       "<style>" + CSS + "</style></head><body>" + markup + "</body></html>")
pathlib.Path('out').mkdir(exist_ok=True)
p = pathlib.Path('toc-final.html')
p.write_text(doc, encoding='utf-8')
subprocess.run(['google-chrome','--headless=new','--disable-gpu','--no-sandbox','--hide-scrollbars',
                '--no-pdf-header-footer','--force-device-scale-factor=1','--window-size=1240,1754',
                '--print-to-pdf='+str(pathlib.Path('out/toc.pdf').resolve()), p.resolve().as_uri()],check=True,capture_output=True)
import pymupdf as fitz
d=fitz.open('out/toc.pdf')
if d.page_count != 1:
    raise RuntimeError(f"TOC-C must be one page, got {d.page_count}")
print('TOC-C pages', d.page_count)

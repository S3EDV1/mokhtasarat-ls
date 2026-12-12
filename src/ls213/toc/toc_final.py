import subprocess, pathlib, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from toc_c import CSS, render_page

LEC = [("١","الإطار العام وتكوين شركة التضامن",3),("٢","حصص رأس المال والمسحوبات والفوائد",8),
       ("٣","مكافأة الشريك المدير والتأمين على الحياة",12),("٤","الحسابات الختامية في شركات الأشخاص",17),
       ("٥","تعديل عقد شركة التضامن",24),("٦","انضمام شريك جديد للشركة",30),
       ("٧","انفصال شريك وتحديد حقوقه",35),("٨","انقضاء وتصفية شركة التضامن",38),
       ("٩","شركات الأموال وتكوين شركات المساهمة",43),("١٠","مراجعة نهائية على المنهج",49)]
SEC = [("١","تكوين شركة التضامن",53),("٢","مسحوبات الشركاء والفوائد",53),
       ("٣","فوائد الشركاء ومكافأة الإدارة والتأمين",53),("٤","الحسابات الختامية لشركة التضامن",54),
       ("٥","تعديل عقد الشركة وزيادة رأس المال وتخفيضه",55),("٦","انضمام شريك وإعادة التقدير والشهرة",55),
       ("٧","انفصال شريك وتحديد حقوقه",55),("٨","انقضاء الشركة والتصفية",56),
       ("٩","شركات الأموال وتكوين شركات المساهمة",56)]

groups = [
    ("المحاضرات", [(i, title, page) for i, (num, title, page) in enumerate(LEC, 1)]),
    ("السكاشن", [(i, title, page) for i, (num, title, page) in enumerate(SEC, 1)]),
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

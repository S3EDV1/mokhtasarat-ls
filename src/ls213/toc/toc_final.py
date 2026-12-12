import subprocess, pathlib, sys

def ar(s): return str(s).translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))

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

BASE = """
*{margin:0;padding:0;box-sizing:border-box}
@page{size:A4;margin:0}
html,body{width:794px;height:1122px;overflow:hidden}
body{background:#fff;font-family:'Noto Kufi Arabic',sans-serif;color:#1B3A6B;direction:rtl}
.clip{width:794px;height:1122px;overflow:hidden;position:relative}
.scaler{width:1240px;height:1754px;transform:scale(.6403);transform-origin:top right;position:absolute;top:0;right:0}
.page{width:1240px;height:1754px;padding:52px 58px 96px;position:relative;overflow:hidden}
.head{display:flex;align-items:center;justify-content:space-between;margin-bottom:18px}
.title{font-size:48px;font-weight:700}
.badge{background:#1B3A6B;color:#fff;border-radius:16px;padding:12px 26px;font-size:22px}
.grp{background:#1B3A6B;color:#fff;font-size:25px;font-weight:700;border-radius:12px;
     padding:9px 24px;display:inline-block;margin:14px 0 10px}
.foot{position:absolute;bottom:0;left:0;right:0;height:64px;background:#E8EFFB;display:flex;
      align-items:center;justify-content:space-between;padding:0 58px;font-size:20px}
.cards{display:flex;flex-direction:column;gap:7px}
.rc{display:flex;align-items:center;gap:16px;background:#F7FAFF;border:2px solid #E1E9F4;
    border-radius:16px;height:58px;padding:0 16px}
.strip{width:11px;height:44px;border-radius:6px;flex:0 0 11px}
.strip.navy{background:#1B3A6B}
.strip.peach{background:#E9B98A}
.nm{font-size:21px;font-weight:700;color:#5C7AA8;min-width:66px;text-align:center}
.rc .t{font-size:23px;font-weight:600;flex:1}
.pbadge{background:#1B3A6B;color:#fff;font-size:22px;font-weight:700;border-radius:999px;
        padding:6px 18px;min-width:80px;text-align:center}
"""

HEAD = "<div class='head'><div class='title'>فهرس المحتويات</div><div class='badge'>LS213 · محاسبة الشركات</div></div>"
FOOT = "<div class='foot'><span>محاسبة الشركات · LS213</span><span>٢</span></div>"

def rowC(n,t,p,tone):
    return (f"<div class='rc'><span class='strip {tone}'></span><span class='nm'>{n}</span>"
            f"<span class='t'>{t}</span><span class='pbadge'>{ar(p)}</span></div>")
def cardsC(items):
    return "".join(rowC(n,t,p,'navy' if i%2==0 else 'peach') for i,(n,t,p) in enumerate(items))

HTML = (HEAD + "<div class='grp'>المحاضرات</div><div class='cards'>" + cardsC(LEC) + "</div>"
        + "<div class='grp'>السكاشن</div><div class='cards'>" + cardsC(SEC) + "</div>" + FOOT)

doc = ("<!DOCTYPE html><html dir='rtl' lang='ar'><head><meta charset='utf-8'>"
       "<style>"+BASE+"</style></head><body><div class='clip'><div class='scaler'><div class='page'>"+HTML+"</div></div></div></body></html>")
p = pathlib.Path('toc-final.html'); p.write_text(doc)
subprocess.run(['google-chrome','--headless=new','--disable-gpu','--no-sandbox','--hide-scrollbars',
                '--no-pdf-header-footer','--force-device-scale-factor=1','--window-size=1240,1754',
                '--print-to-pdf=/downloads/build/out/toc.pdf', p.resolve().as_uri()],check=True,capture_output=True)
subprocess.run(['google-chrome','--headless=new','--disable-gpu','--no-sandbox','--hide-scrollbars',
                '--force-device-scale-factor=1','--window-size=1240,1754',
                '--screenshot=/downloads/LS213-toc-final.png', p.resolve().as_uri()],check=True,capture_output=True)
import pymupdf as fitz
d=fitz.open('/downloads/build/out/toc.pdf'); print('toc pdf pages',d.page_count,d[0].rect)
print('/downloads/LS213-toc-final.png')

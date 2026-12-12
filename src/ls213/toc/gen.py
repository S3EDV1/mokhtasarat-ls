import subprocess, pathlib

def ar(s):
    return str(s).translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))

LEC = [("١","الإطار العام وتكوين شركة التضامن",3),("٢","حصص رأس المال والمسحوبات والفوائد",8),
       ("٣","مكافأة الشريك المدير والتأمين على الحياة",12),("٤","الحسابات الختامية في شركات الأشخاص",17),
       ("٥","تعديل عقد شركة التضامن",24),("٦","انضمام شريك جديد للشركة",30),
       ("٧","انفصال شريك وتحديد حقوقه",35),("٨","انقضاء وتصفية شركة التضامن",38),
       ("٩","شركات الأموال وتكوين شركات المساهمة",43),("١٠","مراجعة نهائية على المنهج",49)]
SEC = [("١","تكوين شركة التضامن",53),("٢","مسحوبات الشركاء والفوائد",58),
       ("٣","فوائد الشركاء ومكافأة الإدارة والتأمين",61),("٤","الحسابات الختامية لشركة التضامن",66),
       ("٥","تعديل عقد الشركة وزيادة رأس المال وتخفيضه",70),("٦","انضمام شريك وإعادة التقدير والشهرة",76),
       ("٧","انفصال شريك وتحديد حقوقه",81),("٨","انقضاء الشركة والتصفية",84),
       ("٩","شركات الأموال وتكوين شركات المساهمة",88)]

BASE = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1240px;height:1754px}
body{background:#fff;font-family:'Noto Kufi Arabic',sans-serif;color:#1B3A6B;direction:rtl}
.page{width:1240px;height:1754px;padding:52px 58px 96px;position:relative;overflow:hidden}
.head{display:flex;align-items:center;justify-content:space-between;margin-bottom:18px}
.title{font-size:48px;font-weight:700}
.badge{background:#1B3A6B;color:#fff;border-radius:16px;padding:12px 26px;font-size:22px}
.grp{background:#1B3A6B;color:#fff;font-size:25px;font-weight:700;border-radius:12px;
     padding:9px 24px;display:inline-block;margin:14px 0 10px}
.foot{position:absolute;bottom:0;left:0;right:0;height:64px;background:#E8EFFB;display:flex;
      align-items:center;justify-content:space-between;padding:0 58px;font-size:20px}
"""

def page(css, html):
    return f"<!DOCTYPE html><html dir='rtl' lang='ar'><head><meta charset='utf-8'><style>{BASE}{css}</style></head><body><div class='page'>{html}</div></body></html>"

HEAD = "<div class='head'><div class='title'>فهرس المحتويات</div><div class='badge'>LS213 · محاسبة الشركات</div></div>"
FOOT = "<div class='foot'><span>محاسبة الشركات · LS213</span><span>٢</span></div>"

def rowA(n,t,p):
    return f"<div class='ra'><span class='t'>{t}</span><span class='d'></span><span class='n'>{ar(p)}</span></div>"
colA = lambda items: "".join(rowA(n,t,p) for n,t,p in items)
A_css = """
.grprow{display:grid;grid-template-columns:1fr 1fr;gap:0 56px;margin-top:6px}
.grprow .grp{justify-self:start;margin:6px 0 8px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:0 56px;align-items:start}
.col{min-width:0}
.ra{display:flex;align-items:center;gap:14px;height:138px;min-width:0;border-bottom:2px dashed #c9d6e8}
.ra .t{font-size:20px;font-weight:600;white-space:nowrap;flex:0 0 auto}
.ra .d{flex:1 1 auto;min-width:14px;border-bottom:3px dotted #9db3d1;position:relative;top:6px}
.ra .n{font-size:22px;font-weight:700;background:#F3E3D3;border-radius:10px;padding:4px 10px;min-width:62px;text-align:center;flex:0 0 auto}
"""
A_html = (HEAD + "<div class='grprow'><div class='grp'>المحاضرات</div><div class='grp'>السكاشن</div></div>"
          + "<div class='grid'><div class='col'>" + colA(LEC) + "</div><div class='col'>" + colA(SEC) + "</div></div>" + FOOT)

def rowB(n,t,p,tone):
    return (f"<div class='rb'><span class='pg'>{ar(p)}</span>"
            f"<span class='cir {tone}'>{n}</span><span class='t'>{t}</span></div>")
def tableB(items):
    out = ["<div class='tb'><div class='rb hd'><span class='pg'>الصفحة</span><span class='cir hdc'>#</span><span class='t'>الموضوع</span></div>"]
    for i,(n,t,p) in enumerate(items):
        out.append(rowB(n,t,p,'navy' if i%2==0 else 'peach'))
    out.append('</div>')
    return ''.join(out)
B_css = """
.tb{border:2px solid #dbe5f2;border-radius:14px;overflow:hidden}
.rb{display:flex;align-items:center;gap:18px;height:62px;padding:0 18px;background:#fff}
.rb:nth-child(even){background:#F7FAFF}
.rb.hd{background:#1B3A6B;height:58px}
.rb.hd .t,.rb.hd .pg{color:#fff;font-weight:700;font-size:22px}
.pg{min-width:92px;text-align:center;font-size:23px;font-weight:700;color:#1B3A6B;background:#E8EFFB;
    border-radius:9px;padding:5px 0}
.rb.hd .pg{background:transparent;border:2px solid #ffffff66}
.cir{width:46px;height:46px;border-radius:50%;display:flex;align-items:center;justify-content:center;
     font-size:21px;font-weight:700;flex:0 0 46px}
.cir.navy{background:#1B3A6B;color:#fff}
.cir.peach{background:#F3E3D3;color:#1B3A6B}
.cir.hdc{background:transparent;border:2px solid #ffffff66;color:#fff}
.rb .t{font-size:23px;font-weight:600;flex:1}
"""
B_html = HEAD + "<div class='grp'>المحاضرات</div>" + tableB(LEC) + "<div class='grp'>السكاشن</div>" + tableB(SEC) + FOOT

def rowC(n,t,p,tone):
    return (f"<div class='rc'><span class='strip {tone}'></span><span class='nm'>{n}</span>"
            f"<span class='t'>{t}</span><span class='pbadge'>{ar(p)}</span></div>")
def cardsC(items):
    return "".join(rowC(n,t,p,'navy' if i%2==0 else 'peach') for i,(n,t,p) in enumerate(items))
C_css = """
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
C_html = (HEAD + "<div class='grp'>المحاضرات</div><div class='cards'>" + cardsC(LEC) + "</div>"
          + "<div class='grp'>السكاشن</div><div class='cards'>" + cardsC(SEC) + "</div>" + FOOT)

for name,(css,html) in {'A':(A_css,A_html),'B':(B_css,B_html),'C':(C_css,C_html)}.items():
    p = pathlib.Path(f'/downloads/build/tocdesign/design-{name}.html'); p.write_text(page(css,html))
    out = f'/downloads/LS213-toc-{name}.png'
    subprocess.run(['google-chrome','--headless=new','--disable-gpu','--no-sandbox','--hide-scrollbars',
                    '--force-device-scale-factor=1','--window-size=1240,1754',
                    f'--screenshot={out}', p.resolve().as_uri()], check=True, capture_output=True)
    print(out)

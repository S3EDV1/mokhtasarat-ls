#!/usr/bin/env python3
"""قالب فهرس المحتويات C (كروت ملوّنة) — يولّد صفحة A4 PDF + معاينة PNG.

الاستخدام:
  python3 toc_c.py --rows rows.json --out toc.pdf --png preview.png

صيغة rows.json:
{
  "title": "فهرس المحتويات",
  "badge": "LS214 · محاسبة الشركات",
  "footer": "محاسبة الشركات · LS214",
  "page_number": 2,
  "groups": [
    {"label": "المحاضرات", "rows": [["١","الإطار العام وتكوين شركة التضامن", 3], ["٢","حصص رأس المال", 8]]},
    {"label": "السكاشن",    "rows": [["١","تكوين شركة التضامن", 53]]}
  ]
}

- كل صف: [رقم العنصر, العنوان, رقم الصفحة]. أرقام لاتينية تتحول تلقائيًا لعربي-هندي.
- ارتفاع الكارت وخطوطه بيتظبطوا تلقائيًا على عدد الصفوف، أو يدويًا بـ --card-height.
- المقاس النهائي A4 (595×842 نقطة) عن طريق تصغير تصميم 1240×1754 بنسبة .6403.
"""
import argparse, json, pathlib, subprocess, sys

AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')

def ar(s, mode):
    return str(s).translate(AR) if mode == 'arabic' else str(s)

CSS = """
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
.cards{display:flex;flex-direction:column;gap:var(--gap)}
.rc{display:flex;align-items:center;gap:16px;background:#F7FAFF;border:2px solid #E1E9F4;
    border-radius:16px;height:var(--ch);padding:0 16px}
.strip{width:11px;height:calc(var(--ch) - 14px);border-radius:6px;flex:0 0 11px}
.strip.navy{background:#1B3A6B}
.strip.peach{background:#E9B98A}
.nm{font-size:calc(var(--ch)*.36);font-weight:700;color:#5C7AA8;min-width:66px;text-align:center}
.rc .t{font-size:calc(var(--ch)*.40);font-weight:600;flex:1}
.pbadge{background:#1B3A6B;color:#fff;font-size:calc(var(--ch)*.38);font-weight:700;border-radius:999px;
        padding:6px 18px;min-width:80px;text-align:center}
"""

def row_html(n, t, p, tone, num_mode):
    return (f"<div class='rc'><span class='strip {tone}'></span><span class='nm'>{ar(n,num_mode)}</span>"
            f"<span class='t'>{t}</span><span class='pbadge'>{ar(p,num_mode)}</span></div>")

def build_html(cfg, card_h, gap):
    groups = cfg['groups']
    nrows = sum(len(g['rows']) for g in groups)
    body = []
    for g in groups:
        body.append(f"<div class='grp'>{g['label']}</div><div class='cards'>")
        for i, (n, t, p) in enumerate(g['rows']):
            body.append(row_html(n, t, p, 'navy' if i % 2 == 0 else 'peach', cfg.get('num_mode', 'arabic')))
        body.append("</div>")
    head = (f"<div class='head'><div class='title'>{cfg['title']}</div>"
            f"<div class='badge'>{cfg['badge']}</div></div>")
    foot = (f"<div class='foot'><span>{cfg['footer']}</span>"
            f"<span>{ar(cfg.get('page_number',''), cfg.get('num_mode','arabic'))}</span></div>")
    html = ("<!DOCTYPE html><html dir='rtl' lang='ar'><head><meta charset='utf-8'><style>" + CSS +
            f".page{{--ch:{card_h}px;--gap:{gap}px}}" + "</style></head><body><div class='clip'><div class='scaler'>"
            "<div class='page'>" + head + "".join(body) + foot + "</div></div></div></body></html>")
    return html, nrows

def measure_bottom(hp):
    """يرجع آخر نقطة في الكروت داخل تصميم 1240×1754 (بالكسل قبل التصغير)."""
    import re as _re
    js = """<script>
document.fonts.ready.then(()=>setTimeout(()=>{
 const c=[...document.querySelectorAll('.rc')];
 const last=c[c.length-1];
 const b=last?last.getBoundingClientRect().bottom/0.6403:0;
 const p=document.createElement('pre');p.id='m';p.textContent=JSON.stringify({bottom:b});
 document.body.appendChild(p);},400));
</script>"""
    mp = hp.with_name('toc_measure.html')
    mp.write_text(hp.read_text(encoding='utf-8').replace('</body>', js + '</body>'), encoding='utf-8')
    r = subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu',
                        '--virtual-time-budget=12000', '--dump-dom', mp.resolve().as_uri()],
                       check=True, capture_output=True)
    m = _re.search(r'<pre id="m">(.*?)</pre>', r.stdout.decode(), _re.S)
    return json.loads(m.group(1))['bottom'] if m else 0.0

LIMIT = 1754 - 96 - 10   # آخر خط آمن فوق الفوتر

def auto_size(nrows, groups):
    gap = 7
    avail = LIMIT - 240 - (nrows - len(groups)) * gap
    ch = int(avail / max(nrows, 1))
    return max(42, min(76, ch)), gap

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rows', required=True, help='ملف JSON فيه العنوان والصفوف')
    ap.add_argument('--out', default='toc.pdf')
    ap.add_argument('--png', default='')
    ap.add_argument('--card-height', type=int, default=0, help='ارتفاع الكارت بالبكسل (اختياري)')
    ap.add_argument('--gap', type=int, default=0, help='المسافة بين الكروت بالبكسل (اختياري)')
    a = ap.parse_args()
    cfg = json.loads(pathlib.Path(a.rows).read_text(encoding='utf-8'))
    for g in cfg['groups']:
        g['rows'] = [(r[0], r[1], r[2]) for r in g['rows']]
    ch, gap = auto_size(sum(len(g['rows']) for g in cfg['groups']), cfg['groups'])
    if a.card_height:
        ch = a.card_height
    if getattr(a, 'gap', 0):
        gap = a.gap
    html, n = build_html(cfg, ch, gap)
    hp = pathlib.Path('toc.html'); hp.write_text(html, encoding='utf-8')
    for _ in range(8):
        bottom = measure_bottom(hp)
        if bottom <= LIMIT:
            break
        ch = max(38, ch - max(1, int((bottom - LIMIT) / max(n, 1)) + 1))
        html, n = build_html(cfg, ch, gap)
        hp.write_text(html, encoding='utf-8')
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
                    '--no-pdf-header-footer', '--print-to-pdf=' + a.out, hp.resolve().as_uri()], check=True, capture_output=True)
    if a.png:
        subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
                        '--force-device-scale-factor=1', '--window-size=794,1122',
                        '--screenshot=' + a.png, hp.resolve().as_uri()], check=True, capture_output=True)
    import pymupdf as fitz
    d = fitz.open(a.out)
    print(f'rows {n} · card {ch}px · pdf pages {d.page_count} · {a.out}')
    if d.page_count != 1:
        print('تحذير: الصفحة طلعت أكتر من صفحة — قلل --card-height', file=sys.stderr)

if __name__ == '__main__':
    main()

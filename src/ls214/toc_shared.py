# -*- coding: utf-8 -*-
"""Shared one-page TOC-C renderer used by LS211-LS216."""
AR = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
@page{size:A4;margin:0}
.toc-c{width:794px;height:1122px;page-break-after:always;break-after:page;overflow:hidden;position:relative;background:#fff;color:#1B3A6B;direction:rtl;font-family:'Noto Kufi Arabic',sans-serif}
.toc-c .scaler{width:1240px;height:1754px;transform:scale(.6403);transform-origin:top right;position:absolute;top:0;right:0}
.toc-c .page{width:1240px;height:1754px;position:relative;overflow:hidden}
/* running header strip, same height as the body pages */
.toc-c .hstrip{position:absolute;left:0;top:0;right:0;height:108px;background:#F2E3D3}
.toc-c .mk{position:absolute;left:30px;top:27px;background:#0F2E6B;border-radius:8px;padding:3px 12px 4px;
  text-align:center;box-shadow:0 3px 0 rgba(15,46,107,.13);z-index:6}
.toc-c .mk .a{display:block;font-family:'Noto Sans Arabic',sans-serif;font-weight:900;font-size:17px;color:#fff;line-height:1.15}
.toc-c .mk .b{display:block;font-family:'Noto Sans Arabic',sans-serif;font-weight:600;font-size:9.5px;color:#BFD0F8;margin-top:1px}
.toc-c .hmeta{position:absolute;top:26px;right:30px;font-family:'Noto Sans Arabic',sans-serif;font-weight:700;
  font-size:19px;color:#0F2E6B}
.toc-c .tbar{position:absolute;left:40px;top:168px;width:1159px;height:73px;background:#0F2E6B;
  border-radius:10px;display:flex;align-items:center;padding:0 50px}
.toc-c .tbar span{font-family:'Noto Sans Arabic',sans-serif;font-weight:900;font-size:40px;color:#fff}
.toc-c .body{position:absolute;left:58px;right:58px;top:300px}
.toc-c .grp{background:#1B3A6B;color:#fff;font-size:25px;font-weight:700;border-radius:12px;padding:9px 24px;display:inline-block;margin:10px 0 10px}
.toc-c .foot{position:absolute;bottom:0;left:0;right:0;height:64px;background:#E8EFFB;display:flex;align-items:center;justify-content:space-between;padding:0 58px;font-size:20px;font-weight:700;color:#0F2E6B}
.toc-c .cards{display:flex;flex-direction:column;gap:var(--gap,7px)}
.toc-c .rc{display:flex;align-items:center;gap:16px;background:#F7FAFF;border:2px solid #E1E9F4;border-radius:16px;height:var(--ch,58px);padding:0 16px}
.toc-c .strip{width:11px;height:calc(var(--ch,58px) - 14px);border-radius:6px;flex:0 0 11px}
.toc-c .strip.navy{background:#1B3A6B}.toc-c .strip.peach{background:#E9B98A}
.toc-c .nm{font-size:calc(var(--ch,58px)*.36);font-weight:700;color:#5C7AA8;min-width:66px;text-align:center}
.toc-c .rc .t{font-size:calc(var(--ch,58px)*.40);font-weight:600;flex:1}
.toc-c .pbadge{background:#1B3A6B;color:#fff;font-size:calc(var(--ch,58px)*.38);font-weight:700;border-radius:999px;padding:6px 18px;min-width:80px;text-align:center}
"""

def ar(value):
    return str(value).translate(AR)

def render_page(groups, course, footer='فهرس المحتويات', page_number=2, card_height=58, gap=7):
    """groups: [(group_label, [(number, title, physical_page), ...]), ...]."""
    nrows = sum(len(rows) for _, rows in groups)
    if nrows:
        available = 1754 - 300 - 64 - 24 - len(groups) * 76 - (nrows - len(groups)) * gap
        card_height = max(42, min(card_height, int(available / nrows)))
    body = []
    for label, rows in groups:
        if not rows:
            continue
        body.append(f'<div class="grp">{label}</div><div class="cards">')
        for i, (number, title, page) in enumerate(rows):
            tone = "navy" if i % 2 == 0 else "peach"
            body.append(f'<div class="rc"><span class="strip {tone}"></span><span class="nm">{ar(number)}</span><span class="t">{title}</span><span class="pbadge">{ar(page)}</span></div>')
        body.append("</div>")
    return (f'<div class="toc-c" style="--ch:{card_height}px;--gap:{gap}px"><div class="scaler"><div class="page">'
            '<div class="hstrip"></div>'
            '<div class="mk"><span class="a">الملخص</span><span class="b">فهرس المحتويات</span></div>'
            f'<div class="hmeta">{course}</div>'
            '<div class="tbar"><span>فهرس المحتويات</span></div>'
            f'<div class="body">{"".join(body)}</div>'
            f'<div class="foot"><span>{footer}</span><span>صفحة {ar(page_number)}</span></div>'
            '</div></div></div>')

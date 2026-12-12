# -*- coding: utf-8 -*-
"""Shared one-page TOC-C renderer used by LS211-LS216."""
AR = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
@page{size:A4;margin:0}
.toc-c{width:794px;height:1122px;page-break-after:always;break-after:page;overflow:hidden;position:relative;background:#fff;color:#1B3A6B;direction:rtl;font-family:'Noto Kufi Arabic',sans-serif}
.toc-c .scaler{width:1240px;height:1754px;transform:scale(.6403);transform-origin:top right;position:absolute;top:0;right:0}
.toc-c .page{width:1240px;height:1754px;padding:272px 58px 96px;position:relative;overflow:hidden}
.toc-c .head{display:flex;align-items:center;justify-content:space-between;margin-bottom:18px}
.toc-c .title{font-size:48px;font-weight:700}
.toc-c .badge{background:#1B3A6B;color:#fff;border-radius:16px;padding:12px 26px;font-size:22px}
.toc-c .grp{background:#1B3A6B;color:#fff;font-size:25px;font-weight:700;border-radius:12px;padding:9px 24px;display:inline-block;margin:14px 0 10px}
.toc-c .foot{position:absolute;bottom:0;left:0;right:0;height:64px;background:#E8EFFB;display:flex;align-items:center;justify-content:space-between;padding:0 58px;font-size:20px}
.toc-c .cards{display:flex;flex-direction:column;gap:var(--gap,7px)}
.toc-c .rc{display:flex;align-items:center;gap:16px;background:#F7FAFF;border:2px solid #E1E9F4;border-radius:16px;height:var(--ch,58px);padding:0 16px}
.toc-c .strip{width:11px;height:calc(var(--ch,58px) - 14px);border-radius:6px;flex:0 0 11px}
.toc-c .strip.navy{background:#1B3A6B}.toc-c .strip.peach{background:#E9B98A}
.toc-c .nm{font-size:calc(var(--ch,58px)*.36);font-weight:700;color:#5C7AA8;min-width:66px;text-align:center}
.toc-c .rc .t{font-size:calc(var(--ch,58px)*.40);font-weight:600;flex:1}
.toc-c .pbadge{background:#1B3A6B;color:#fff;font-size:calc(var(--ch,58px)*.38);font-weight:700;border-radius:999px;padding:6px 18px;min-width:80px;text-align:center}

/* LS213: match the body pages - peach header band, badge, title bar */
.toc-c .band{position:absolute;top:0;left:0;right:0;height:108px;background:#F2E3D4;z-index:0}
.toc-c .tab{position:absolute;top:26px;left:30px;background:#0F2E6B;border-radius:7px;
  padding:6px 16px 7px;color:#fff;font-family:'Noto Sans Arabic',sans-serif;font-weight:700;
  font-size:15.3px;line-height:1.2;z-index:3;text-align:center}
.toc-c .tab .b{display:block;font-size:8.5px;color:#BFD0F8;font-weight:600;margin-top:2px}
.toc-c .hmeta{position:absolute;top:30px;right:30px;color:#0F2E6B;font-family:'Noto Kufi Arabic',sans-serif;
  font-weight:700;font-size:14.5px;z-index:3}
.toc-c .tbar{position:absolute;top:168px;right:40px;left:40px;height:76px;background:#0F2E6B;
  border-radius:7px;display:flex;align-items:center;padding:0 26px;z-index:3}
.toc-c .tbar span{color:#fff;font-family:'Noto Kufi Arabic',sans-serif;font-weight:900;font-size:33px}
"""

def ar(value):
    return str(value).translate(AR)

def render_page(groups, badge, footer, page_number=2, card_height=58, gap=7):
    """groups: [(group_label, [(number, title, physical_page), ...]), ...]."""
    nrows = sum(len(rows) for _, rows in groups)
    if nrows:
        available = 1754 - 96 - 240 - 10 - (nrows - len(groups)) * gap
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
            f'<div class="band"></div><div class="tab">الملخص<span class="b">فهرس المحتويات</span></div>'
            f'<div class="hmeta">{badge}</div>'
            f'<div class="tbar"><span>فهرس المحتويات</span></div>'
            + "".join(body) +
            f'<div class="foot"><span>{footer}</span><span>فهرس المحتويات | صفحة {ar(page_number)}</span></div>'
            '</div></div></div>')

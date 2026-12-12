# -*- coding: utf-8 -*-
"""One-page TOC renderer used by LS211-LS216 (page-space, no transform scaler)."""
AR = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
.toc-c{width:794px;height:1122px;page-break-after:always;break-after:page;overflow:hidden;position:relative;background:#fff;color:#1B3A6B;direction:rtl;font-family:'Noto Kufi Arabic',sans-serif}
.toc-c .page{width:794px;height:1122px;padding:26px 26px 0;position:relative;overflow:hidden}
.toc-c .head{display:flex;align-items:center;justify-content:space-between;gap:14px;margin-bottom:12px}
.toc-c .title{font-size:27px;font-weight:700;flex:0 0 auto}
.toc-c .badge{position:static;width:auto;min-width:0;left:auto;top:auto;background:#1B3A6B;color:#fff;border-radius:10px;padding:6px 12px;font-size:11.5px;white-space:nowrap;flex:0 0 auto}
.toc-c .grp{background:#1B3A6B;color:#fff;font-size:15px;font-weight:700;border-radius:8px;padding:6px 16px;display:inline-block;margin:6px 0 8px}
.toc-c .foot{position:absolute;bottom:0;left:0;right:0;height:40px;background:#E8EFFB;display:flex;align-items:center;justify-content:space-between;padding:0 26px;font-size:13px}
.toc-c .cards{display:flex;flex-direction:column;gap:var(--gap,20px)}
.toc-c .rc{display:flex;align-items:center;gap:10px;background:#F7FAFF;border:1.5px solid #E1E9F4;border-radius:10px;height:var(--ch,110px);padding:0 12px}
.toc-c .strip{width:7px;height:calc(var(--ch,110px) - 14px);border-radius:4px;flex:0 0 7px}
.toc-c .strip.navy{background:#1B3A6B}.toc-c .strip.peach{background:#E9B98A}
.toc-c .nm{font-size:calc(var(--ch,110px)*.27);font-weight:700;color:#5C7AA8;min-width:44px;text-align:center;flex:0 0 auto}
.toc-c .rc .t{font-size:calc(var(--ch,110px)*.22);font-weight:600;flex:1;line-height:1.28}
.toc-c .pbadge{background:#1B3A6B;color:#fff;font-size:calc(var(--ch,110px)*.26);font-weight:700;border-radius:999px;padding:4px 12px;min-width:52px;text-align:center;flex:0 0 auto}
"""

def ar(value):
    return str(value).translate(AR)

def render_page(groups, badge, footer, page_number=2, card_height=110, gap=20):
    """groups: [(group_label, [(number, title, physical_page), ...]), ...]."""
    nrows = sum(len(rows) for _, rows in groups)
    if nrows:
        available = 1122 - 26 - 40 - 46 - 34 - (nrows - len(groups)) * gap
        card_height = max(40, min(card_height, int(available / nrows)))
    body = []
    for label, rows in groups:
        if not rows:
            continue
        body.append(f'<div class="grp">{label}</div><div class="cards">')
        for i, (number, title, page) in enumerate(rows):
            tone = "navy" if i % 2 == 0 else "peach"
            body.append(f'<div class="rc"><span class="strip {tone}"></span><span class="nm">{ar(number)}</span><span class="t">{title}</span><span class="pbadge">{ar(page)}</span></div>')
        body.append("</div>")
    return (f'<div class="toc-c" style="--ch:{card_height}px;--gap:{gap}px"><div class="page">'
            f'<div class="head"><div class="title">فهرس المحتويات</div><div class="badge">{badge}</div></div>'
            + "".join(body) +
            f'<div class="foot"><span>{footer}</span><span>{ar(page_number)}</span></div>'
            '</div></div>')

# -*- coding: utf-8 -*-
"""LS215 index page (page 2).

The page keeps the standard body-page shell (beige header band, badge, subject name,
footer) and reproduces the series' index layout: a wide navy title bar with the title
in large white type at the right, then the lecture cards. The thin rule and the small
purple tab that body pages carry are removed here on purpose.
"""
import re

AR = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")

# measured against the LS213 index page (reference render, 744px = 595pt)
BAR_TOP, BAR_LEFT, BAR_W, BAR_H = 80.8, 19.2, 556.6, 36.0
BAR_PAD_R, BAR_FONT = 14.4, 20.0
CARDS_TOP = 124.0
CARD_H, CARD_GAP = 71.5, 4.8

CSS = """
.tocbar{position:absolute;top:22.8pt;left:-10.8pt;width:556.6pt;height:36pt;background:#0E2E6A;
        border-radius:5pt;color:#fff;display:flex;align-items:center;justify-content:flex-start;
        padding:0 14.4pt 0 0;font:700 20pt 'Noto Kufi Arabic',sans-serif;line-height:1}
.toccards{position:absolute;top:66pt;left:30pt;width:535pt;display:flex;flex-direction:column;gap:4.8pt}
.toccards .rc{display:flex;align-items:center;gap:7.7pt;background:#F7FAFF;border:0.96pt solid #E1E9F4;
              border-radius:7.7pt;height:71.5pt;padding:0 7.7pt}
.toccards .strip{width:5.3pt;height:64.8pt;border-radius:2.9pt;flex:0 0 5.3pt}
.toccards .strip.navy{background:#1B3A6B}
.toccards .strip.peach{background:#E9B98A}
.toccards .nm{font-size:26pt;font-weight:700;color:#5C7AA8;min-width:30pt;text-align:center}
.toccards .t{font-size:26.1pt;font-weight:600;flex:1;color:#16305C;line-height:1.24}
.toccards .pbadge{background:#1B3A6B;color:#fff;font-size:27.2pt;font-weight:700;border-radius:999px;
                  padding:2.6pt 8pt;min-width:36pt;text-align:center}
"""

def ar(v):
    return str(v).translate(AR)

def page_html(lectures, sections, render_page_shell):
    """lectures/sections: [(number, title, physical_page), ...]."""
    rows = []
    i = 0
    for _label, items in (("المحاضرات", lectures), ("السكاشن", sections)):
        for number, title, page in items:
            tone = "navy" if i % 2 == 0 else "peach"
            i += 1
            rows.append(f'<div class="rc"><span class="strip {tone}"></span>'
                        f'<span class="nm">{ar(number)}</span><span class="t">{title}</span>'
                        f'<span class="pbadge">{ar(page)}</span></div>')
    body = ('<div class="tocbar">فهرس المحتويات</div>'
            f'<div class="toccards">{"".join(rows)}</div>')
    html = render_page_shell(body, "فهرس المحتويات", 2)
    # body pages carry a thin rule, a small purple tab and the page decoration; the
    # index page (like the reference) carries none of them.
    html = html.replace('<div class="tab"></div>', '')
    return re.sub(r'<svg class="deco".*?</svg>', '', html, flags=re.S)

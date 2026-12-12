# -*- coding: utf-8 -*-
import json, os, subprocess, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from toc_c import CSS as TOC_CSS, render_page

from gen import (r_section, page_html, cover_html, doc, measure, paginate,
                 block_height, CONTENT_H, H, ar_num, CHROME, OUT, GAP_BLK, SEC_GAP)
from content_a import PART_A
from content_b import PART_B
from content_c import PART_C

SECTIONS = PART_A + PART_B + PART_C

def label_of(sec):
    return sec.get("label") or f"محاضرة {ar_num(sec['lec'])}"

TOC_CARD, TOC_GAP = 140, 14

def main():
    meas = measure(SECTIONS)
    pages = paginate(SECTIONS, meas)
    body_pages, stats = [], []
    last_pno = len(pages) + 2
    for pno, page in enumerate(pages, start=3):
        body = ""
        used = 0.0
        for (si, cont, parts) in page:
            sec = SECTIONS[si]
            used += 0.0
            used += meas[si]["head"] + 3.5 + SEC_GAP
            for k, (bi, a0, a1) in enumerate(parts):
                used += block_height(meas[si]["blocks"][bi], a0, a1) + (GAP_BLK if k else 0.0)
        atoms = {}
        heights = {}
        for (si, cont, parts) in page:
            n = 0
            hsum = 0.0
            for (bi, a0, a1) in parts:
                n += (a1 - a0)
                hsum += block_height(meas[si]["blocks"][bi], a0, a1)
            atoms[si] = atoms.get(si, 0) + n
            heights[si] = heights.get(si, 0.0) + hsum
        dom = max(atoms.items(), key=lambda kv: (kv[1], heights[kv[0]]))[0]
        lab = label_of(SECTIONS[dom])
        nblocks = sum(len(parts) for (si, cont, parts) in page)
        leftover = CONTENT_H - used
        stretch = 0.0
        if leftover > 30 and nblocks > 1:
            stretch = min(6.0, (leftover - 8.0) / (nblocks - 1))
        body = ""
        nsec = len(page)
        for k, (si, cont, parts) in enumerate(page):
            c = cont and pno != last_pno
            body += r_section(SECTIONS[si], cont=c, parts=parts, idx=si,
                              bare=(c and si != dom), stretch=stretch,
                              last_sec=(k == nsec - 1))
        if stretch:
            used += stretch * max(0, nblocks - 1)
        body_pages.append(page_html(body, lab, pno))
        stats.append({"page": pno, "used": round(used, 1),
                      "empty_pct": round((CONTENT_H - used) / H * 100, 1),
                      "label": lab,
                      "parts": [[si, cont, parts] for (si, cont, parts) in page]})
        # TOC-C page 2; entries are derived from the actual page packing above.
    first = {}
    for physical_page, page_parts in enumerate(pages, start=3):
        for (si, _cont, _parts) in page_parts:
            sec = SECTIONS[si]
            name = label_of(sec)
            if name not in first:
                title_text = sec.get('title') or name
                title_text = re.sub(r'^(?:المحاضرة|محاضرة|السكشن|سكشن)\s*[٠-٩\d]+\s*[:：]?\s*', '', title_text)
                first[name] = (physical_page, title_text)
    lectures, sections = [], []
    for name, (physical_page, title_text) in first.items():
        target = lectures if name.startswith('محاضرة') else sections
        target.append((len(target) + 1, title_text, physical_page))
    # LS215 has a short index (9 lectures, no sections): stretch the cards so the
    # index page fills like every other page instead of leaving half of it blank.
    toc_gap, toc_card = TOC_GAP, TOC_CARD
    toc_html = render_page([('المحاضرات', lectures), ('السكاشن', sections)],
                           'LS215 · القانون التجاري', 'القانون التجاري · LS215', page_number=2,
                           card_height=toc_card, gap=toc_gap)
    html = doc(page_html(cover_html(), '', 0, cover=True) + toc_html + ''.join(body_pages))
    EXTRA = (".toc-c .page{width:1240px!important;height:1754px!important;"
         "padding:52px 58px 96px!important;overflow:hidden!important;position:relative!important}"
         ".toc-c .badge{position:static!important;width:auto!important;top:auto!important;left:auto!important}"
         ".toc-c .scaler{transform:none!important;zoom:0.6403!important;"
         "width:1240px!important;height:1754px!important;position:absolute!important;top:0!important;right:0!important}")
    html = html.replace('</style>', TOC_CSS + EXTRA + '</style>', 1)
    path = f"{OUT}/ls215.html"
    open(path, "w", encoding="utf-8").write(html)
    pdf = f"{OUT}/LS215.pdf"
    r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
                        "--no-pdf-header-footer", "--run-all-compositor-stages-before-draw",
                        "--virtual-time-budget=15000", f"--print-to-pdf={pdf}", f"file://{path}"],
                       capture_output=True, text=True)
    print("chrome rc", r.returncode)
    json.dump(stats, open(f"{OUT}/stats.json", "w"), ensure_ascii=False, indent=1)
    print("body pages:", len(pages))
    print("over 20% empty:", [(s["page"], s["empty_pct"]) for s in stats if s["empty_pct"] > 20])
    print("max used:", max(s["used"] for s in stats), "limit", CONTENT_H)
    print("min used:", min(s["used"] for s in stats))

if __name__ == "__main__":
    main()

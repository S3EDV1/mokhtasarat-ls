# -*- coding: utf-8 -*-
import json, subprocess, sys, os, re
sys.path.insert(0, "/downloads/ls212")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from toc_c import CSS as TOC_CSS, render_page

from gen import (r_section, page_html, cover_html, doc, measure, paginate,
                 block_height, CONTENT_H, H, ar_num, CHROME, OUT)
from content_a import PART_A
from content_b import PART_B

SECTIONS = PART_A + PART_B

def label_of(sec):
    return sec.get("label") or f"محاضرة {ar_num(sec['lec'])}"

def main():
    meas = measure(SECTIONS)
    pages = paginate(SECTIONS, meas)
    body_pages, stats = [], []
    for pno, page in enumerate(pages, start=3):
        body = ""
        used = 0.0
        for (si, cont, parts) in page:
            sec = SECTIONS[si]
            body += r_section(sec, cont=cont, parts=parts, idx=si)
            used += meas[si]["head"] + 3.5 + 9.0
            for k, (bi, a0, a1) in enumerate(parts):
                used += block_height(meas[si]["blocks"][bi], a0, a1) + (3.0 if k else 0.0)
        _w = {}
        for (_si, _cont, _parts) in page:
            _h = 0.0
            for (_bi, _a0, _a1) in _parts:
                _h += block_height(meas[_si]["blocks"][_bi], _a0, _a1)
            _lb = label_of(SECTIONS[_si])
            _w[_lb] = _w.get(_lb, 0.0) + _h
        lab = max(_w.items(), key=lambda kv: kv[1])[0]
        body_pages.append(page_html(body, lab, pno))
        stats.append({"page": pno, "used": round(used, 1),
                      "empty_pct": round((CONTENT_H - used) / H * 100, 1),
                      "label": lab,
                      "parts": [[si, cont, parts] for (si, cont, parts) in page]})
        # TOC-C page 2; entries are derived from the real page packing above.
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
    toc_html = render_page([('المحاضرات', lectures), ('السكاشن', sections)],
                           'LS212 · البرمجة الهيكلية المتقدمة', 'البرمجة الهيكلية المتقدمة · LS212', page_number=2)
    html = doc(page_html(cover_html(), '', 0, cover=True) + toc_html + ''.join(body_pages))
    html = html.replace('</style>', TOC_CSS + '</style>', 1)
    path = f"{OUT}/ls212.html"
    open(path, "w", encoding="utf-8").write(html)
    pdf = f"{OUT}/LS212.pdf"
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

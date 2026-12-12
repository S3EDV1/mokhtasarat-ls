# -*- coding: utf-8 -*-
import json, subprocess, sys, os, re, glob
sys.path.insert(0, "/downloads/ls212")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from toc_c import CSS as TOC_CSS, render_page

from gen import (r_section, page_html, cover_html, doc, measure, paginate,
                 block_height, CONTENT_H, H, ar_num, CHROME, OUT)
from content_a import PART_A
from content_b import PART_B

# نفس شريط الهيدر والفوتر بتاع صفحات المتن، عشان صفحة الفهرس تبقى بنفس الإطار
TOC_SKIN = """
.toc-c .page{background:linear-gradient(#F2E3D3 0 108px, #fff 108px);padding:0 58px 96px;}
.toc-c .head{position:relative;height:206px;margin:0;}
.toc-c .hd-badge{position:absolute;left:-16px;top:19px;width:166px;height:74px;background:#0F2E6B;
  color:#fff;border-radius:5px;display:flex;flex-direction:column;align-items:center;
  justify-content:center;gap:2px;}
.toc-c .hd-badge b{font-size:23px;font-weight:800;line-height:1.15;}
.toc-c .hd-badge span{font-size:17px;font-weight:700;line-height:1.2;}
.toc-c .hd-subj{position:absolute;right:-24px;top:26px;font-size:18px;font-weight:800;color:#0F2E6B;}
.toc-c .titlebar-wrap{position:absolute;left:14px;top:154px;width:22px;height:52px;background:#F2E3D3;}
.toc-c .titlebar{position:absolute;left:36px;top:154px;width:1057px;height:52px;background:#0F2E6B;
  color:#fff;font-size:27px;font-weight:800;display:flex;align-items:center;justify-content:flex-start;
  padding:0 22px;border-radius:2px;}
.toc-c .foot{position:absolute;bottom:0;left:0;right:0;height:54px;background:#DDE8FC;
  border-top:1.04px solid #B9CBEC;display:flex;align-items:center;justify-content:space-between;
  padding:0 42px;font-family:'Noto Kufi Arabic',sans-serif;font-size:15px;color:#0F2E6B;}
.toc-c .foot span:first-child{font-weight:700;}
"""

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
            if sec.get('lec'):
                name = label_of(sec)
            else:
                _t = (sec.get('title') or '')
                name = _t.split(':')[0].strip() or label_of(sec)
            if name not in first:
                title_text = sec.get('title') or name
                title_text = re.sub(r'^(?:المحاضرة|محاضرة|السكشن|سكشن)\s*[٠-٩\d]+\s*[-–—]?\s*[٠-٩\d]*\s*[:：]?\s*', '', title_text)
                first[name] = (physical_page, title_text)
    lectures, sections = [], []
    for name, (physical_page, title_text) in first.items():
        target = lectures if name.startswith('محاضرة') else sections
        target.append((len(target) + 1, title_text, physical_page))
    toc_html = render_page([('المحاضرات', lectures), ('السكاشن', sections)],
                           'LS212 · البرمجة الهيكلية المتقدمة', 'LS212 · البرمجة الهيكلية المتقدمة',
                           page_number='فهرس المحتويات | صفحة 2', card_height=110)
    # نفس بنية هيدر فهرس LS211: بادج «الملخص / فهرس المحتويات» شمال، اسم المادة يمين، وشريط عنوان أزرق تحته
    old_head = ('<div class="head"><div class="title">فهرس المحتويات</div>'
                '<div class="badge">LS212 · البرمجة الهيكلية المتقدمة</div></div>')
    new_head = ('<div class="head">'
                '<div class="hd-badge"><b>الملخص</b><span>فهرس المحتويات</span></div>'
                '<div class="hd-subj">LS212 · البرمجة الهيكلية المتقدمة</div>'
                '<div class="titlebar-wrap"></div><div class="titlebar">فهرس المحتويات</div>'
                '</div>')
    assert old_head in toc_html, toc_html[:400]
    toc_html = toc_html.replace(old_head, new_head)
    main_html = doc(page_html(cover_html(), '', 0, cover=True) + ''.join(body_pages))
    path = f"{OUT}/ls212.html"
    open(path, "w", encoding="utf-8").write(main_html)
    main_pdf = f"{OUT}/_ls212_main.pdf"
    r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
                        "--no-pdf-header-footer", "--run-all-compositor-stages-before-draw",
                        "--virtual-time-budget=15000", f"--print-to-pdf={main_pdf}", f"file://{path}"],
                       capture_output=True, text=True)
    print("chrome rc", r.returncode)

    # فهرس C كصفحة مستقلة: التيمبليت بيملك الصفحة كاملة، فبنطبعه لوحده وبعدين نضمه في مكانه
    toc_path = f"{OUT}/_ls212_toc.html"
    open(toc_path, "w", encoding="utf-8").write(
        '<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>'
        + TOC_CSS + TOC_SKIN + '</style></head><body>' + toc_html + '</body></html>')
    toc_pdf = f"{OUT}/_ls212_toc.pdf"
    rt = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
                         "--no-pdf-header-footer", "--run-all-compositor-stages-before-draw",
                         "--virtual-time-budget=15000", f"--print-to-pdf={toc_pdf}", f"file://{toc_path}"],
                        capture_output=True, text=True)
    print("chrome toc rc", rt.returncode)

    merged = f"{OUT}/_ls212_merged.pdf"
    subprocess.run(["qpdf", "--empty", "--pages", main_pdf, "1", toc_pdf, "1",
                    main_pdf, "2-z", "--", merged], check=True)
    # تنظيف وتجميع الموارد المشتركة عشان الحجم يفضل زي ملف عادي
    subprocess.run(["mutool", "clean", "-gggg", "-z", merged, f"{OUT}/LS212.pdf"], check=True)
    json.dump(stats, open(f"{OUT}/stats.json", "w"), ensure_ascii=False, indent=1)
    print("body pages:", len(pages))
    print("over 20% empty:", [(s["page"], s["empty_pct"]) for s in stats if s["empty_pct"] > 20])
    print("max used:", max(s["used"] for s in stats), "limit", CONTENT_H)
    print("min used:", min(s["used"] for s in stats))

if __name__ == "__main__":
    main()

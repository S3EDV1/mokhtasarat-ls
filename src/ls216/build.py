# -*- coding: utf-8 -*-
"""Build the LS216 summary PDF: measure blocks in Chrome, pack into A4 pages, print."""
import base64, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from content_a import L1, L2, L3
from content_b import L4, L5, L6
from content_c import L7
from content_d import REVIEW

BLOCKS = L1 + L2 + L3 + L4 + L5 + L6 + L7 + REVIEW

# one-line definition column of the term tables -> Egyptian colloquial
from patch_colloquial import DEF_AR
_hit = 0
for _b in BLOCKS:
    if _b["t"] != "table" or len(_b["cols"]) != 3:
        continue
    for _r in _b["rows"]:
        if _r[1] in DEF_AR:
            _r[2] = DEF_AR[_r[1]]
            _hit += 1
assert _hit == len(DEF_AR), (_hit, len(DEF_AR))

# split long term tables into smaller blocks so pages can be filled tightly
_SPLIT = []
for _b in BLOCKS:
    if _b["t"] == "table" and len(_b["rows"]) > 9:
        _rows = _b["rows"]
        for _i in range(0, len(_rows), 8):
            _c = dict(_b)
            _c["rows"] = _rows[_i:_i + 8]
            _SPLIT.append(_c)
    else:
        _SPLIT.append(_b)
BLOCKS = _SPLIT

# unify the English definition lead-in and give lecture 1 its Arabic definition line
_TBL_AR = {}
for _b in BLOCKS:
    if _b["t"] == "table" and len(_b["cols"]) == 3:
        for _r in _b["rows"]:
            _TBL_AR.setdefault(_r[1], _r[2])
for _b in BLOCKS:
    if _b["t"] != "term":
        continue
    if not _b["def_en"].startswith("Original Text:"):
        _b["def_en"] = "Original Text: " + _b["def_en"]
    if not _b.get("def_ar"):
        _b["def_ar"] = _TBL_AR.get(_b["en"], "")


NAVY = "#1B3A6B"
BLUE = "#2968D0"
INK = "#111827"
PANEL = "#F4F1EA"
BAND = "#F2E3D4"
FOOT = "#DDE8FC"

COURSE = "دراسات اقتصادية بالإنجليزي"
CODE = "LS216"

AR_NUM = {1: "١", 2: "٢", 3: "٣", 4: "٤", 5: "٥", 6: "٦", 7: "٧"}

CSS = f"""
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{ margin:0; padding:0; }}
body {{ font-family:'Noto Sans Arabic',sans-serif; color:{INK};
        -webkit-font-smoothing:antialiased; }}
.page {{ position:relative; width:210mm; height:297mm; overflow:hidden; background:#FAFAF5;
         page-break-after:always; break-after:page; }}
.page.last {{ page-break-after:auto; break-after:auto; }}
.band {{ position:absolute; top:0; left:0; width:210mm; height:19.6mm; background:{BAND}; z-index:3; }}
.badge {{ position:absolute; z-index:5; top:5.2mm; left:7.5mm; background:#0F2E6B; border-radius:2.6mm;
          padding:1.7mm 4.2mm 1.9mm; min-width:26mm; text-align:center; }}
.badge .b1 {{ font-family:'Noto Sans Arabic'; font-weight:900; font-size:11.5pt; color:#fff; line-height:1.05; }}
.badge .b2 {{ font-family:'Noto Sans Arabic'; font-weight:700; font-size:7pt; color:#fff; opacity:.92; }}
.badgeright {{ position:absolute; z-index:5; top:7.4mm; right:8mm; font-family:'Noto Sans Arabic';
               font-weight:700; font-size:7.2pt; color:#8A6B4F; }}
.content {{ position:absolute; top:21.6mm; left:16mm; right:15.5mm; bottom:11.4mm; z-index:2; }}
.foot {{ position:absolute; bottom:0; left:0; width:210mm; height:9.6mm; background:{FOOT}; z-index:3; }}
.foot .fl {{ position:absolute; left:8mm; top:1.9mm; font-family:'Noto Sans Arabic'; font-weight:700;
             font-size:7.4pt; color:#0F2E6B; }}
.foot .fl b {{ font-weight:900; font-size:10.5pt; }}
.foot .fr {{ position:absolute; right:8mm; top:2.4mm; font-family:'Noto Sans Arabic'; font-weight:900;
             font-size:8.6pt; color:#0F2E6B; }}
.rail {{ position:absolute; right:6.4mm; top:26mm; width:1.5mm; height:250mm; background:{BLUE};
         border-radius:1mm; z-index:1; }}
.railtxt {{ position:absolute; left:203.4mm; top:276mm; transform:rotate(-90deg); transform-origin:0 0;
            white-space:nowrap; font-family:'Noto Sans Arabic'; font-size:7pt; color:#A2A8B6;
            letter-spacing:0.2mm; z-index:1; }}
.blob {{ position:absolute; border-radius:50%; z-index:0; }}
.secwrap {{ border-bottom:0.75pt solid {NAVY}; padding-bottom:1.6mm; margin:0.4mm 0 3.8mm 0; text-align:right; }}
.sec {{ display:inline-block; max-width:100%; background:{NAVY}; color:#fff; font-family:'Noto Sans Arabic'; font-weight:900;
        font-size:14.2pt; padding:1.4mm 5mm 1.9mm; border-radius:2.4mm; }}
.pillwrap {{ border-bottom:0.6pt solid #D8C7AC; padding-bottom:1.1mm; margin:0 0 2.2mm 0; text-align:right; }}
.pill {{ display:inline-block; background:{NAVY}; color:#fff; font-family:'Noto Sans Arabic'; font-weight:800;
         font-size:8.2pt; padding:0.7mm 3.4mm 1mm; border-radius:1.6mm; }}
.intro {{ background:#FBFAF6; border-right:1.1mm solid {NAVY}; border-radius:1mm;
          padding:1.6mm 2.8mm 1.6mm; margin:0 0 2.4mm 0; }}
.intro p {{ margin:0 0 0.9mm 0; font-size:7pt; line-height:1.62; }}
.intro p:last-child {{ margin-bottom:0; }}
table.t {{ width:100%; border-collapse:collapse; margin:0 0 2.6mm 0; border:0.5pt solid #DCD3C0; }}
table.t th {{ background:{NAVY}; color:#fff; font-family:'Noto Sans Arabic'; font-weight:700; font-size:7pt;
              padding:0.85mm 1.8mm; text-align:right; border:0.5pt solid #0F2E6B; }}
table.t th.c {{ text-align:center; }}
table.t td {{ font-size:7pt; line-height:1.62; padding:0.85mm 1.8mm; background:#F5F1EA; border:0.5pt solid #DCD3C0; vertical-align:middle; }}
table.t tr.alt td {{ background:#FBFAF6; }}
table.t.big td {{ padding:0.85mm 1.8mm; }}
table.t.big th {{ padding:0.85mm 1.8mm; }}
table.t td.term {{ color:{BLUE}; font-family:'Noto Sans Arabic'; font-weight:800; }}
table.t td.en {{ font-family:'Liberation Serif'; color:{INK}; text-align:center; direction:ltr; }}
table.t td.num {{ text-align:center; font-family:'Noto Sans Arabic'; font-weight:800; color:{BLUE}; width:5%; }}
.term {{ background:#FBFAF6; border-right:1.1mm solid {BLUE}; border-radius:1mm;
         padding:1.1mm 2.8mm 1.35mm; margin:0 0 1.25mm 0; }}
.thead {{ display:flex; justify-content:space-between; align-items:baseline; gap:3mm; }}
.tar {{ font-family:'Noto Sans Arabic'; font-weight:900; font-size:8.4pt; color:{NAVY}; }}
.ten {{ font-family:'Liberation Serif'; font-weight:bold; font-size:7pt; color:{BLUE}; direction:ltr;
        white-space:nowrap; }}
.ten-def {{ font-family:'Liberation Serif'; font-size:7pt; color:#374151; direction:ltr; text-align:left;
            background:#F1EEE6; border-radius:0.8mm; padding:0.85mm 2mm; margin:0.9mm 0 0 0; line-height:1.58; }}
.tar-def {{ font-size:7pt; line-height:1.62; margin-top:0.5mm; }}
.eg {{ font-size:7pt; line-height:1.62; }}
.eg b, .tar-def b {{ font-family:'Noto Sans Arabic'; font-weight:800; color:{BLUE}; font-size:7pt; }}
ul.b {{ margin:0 0 2.4mm 0; padding:0; list-style:none; }}
ul.b li {{ font-size:7pt; line-height:1.68; padding-right:4.4mm; position:relative; }}
ul.b li:before {{ content:"–"; position:absolute; right:0.6mm; color:{BLUE}; font-weight:700; }}
.note.eq {{ text-align:right; }}
.note {{ background:#F3E7D8; border-right:1.1mm solid #B98A5A; border-radius:1mm; padding:1.6mm 2.8mm;
         font-size:7pt; line-height:1.62; margin:0 0 2.4mm 0; }}
.kvt {{ width:100%; border-collapse:collapse; margin:0 0 2.4mm 0; border:0.5pt solid #DCD3C0; }}
.kvt .cap {{ font-family:'Noto Sans Arabic'; font-weight:800; font-size:7pt; color:{NAVY}; padding:0 0 1mm 0; }}
.kvt td {{ font-size:7pt; line-height:1.62; padding:0.85mm 1.8mm; background:#F5F1EA; border:0.5pt solid #DCD3C0; }}
.kvt tr.alt td {{ background:#FBFAF6; }}
.kvt td.n {{ width:9%; white-space:nowrap; text-align:center; color:{BLUE}; font-family:'Noto Sans Arabic'; font-weight:800; }}
.kvt td.e {{ width:38%; font-family:'Liberation Serif'; direction:ltr; text-align:left; color:#374151; white-space:nowrap; }}
.content.idx table.t th {{ padding:5mm 2.4mm; }}
.content.idx table.t td {{ padding:11.2mm 2.4mm; }}
.content.idx .pillwrap {{ margin-bottom:3.4mm; padding-bottom:1.6mm; }}
.content.idx .note {{ margin-top:7mm; padding:4mm 2.8mm; }}
.meas {{ width:178.5mm; background:#FAFAF5; padding:0; }}
.blk {{ display:flow-root; }}
.code {{ direction:ltr; text-align:left; background:#F3F6FD; border:0.5pt solid #DCD3C0; border-left:2pt solid #0F2E6B; border-radius:3pt; padding:3pt 6pt; font-family:'Liberation Mono',monospace; font-size:7pt; line-height:1.48; color:#1A2233; white-space:pre; }}
pre {{ margin:0; font-family:'Liberation Mono',monospace; font-size:7pt; line-height:1.48; direction:ltr; text-align:left; white-space:pre; }}

/* Unified Arabic typography: Sans body, Kufi headings. */
body, .railtxt { font-family:'Noto Sans Arabic',sans-serif !important; }
.sec, .pill, table.t th, table.t td.term, .tar, .kvt .cap, .cv-head .h1, .cv-mid .title, .cv-mid .title2 { font-family:'Noto Kufi Arabic',sans-serif !important; }

"""


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def render_block(b):
    t = b["t"]
    if t == "sec":
        return f'<div class="secwrap"><span class="sec">{esc(b["text"])}</span></div>'
    if t == "pill":
        return f'<div class="pillwrap"><span class="pill">{esc(b["text"])}</span></div>'
    if t == "intro":
        ps = "".join(f"<p>{esc(x)}</p>" for x in b["items"])
        return f'<div class="intro">{ps}</div>'
    if t == "table":
        ws = b.get("widths") or [100.0 / len(b["cols"])] * len(b["cols"])
        ths = "".join(
            f'<th class="{"c" if i else ""}" style="width:{w}%">{esc(c)}</th>'
            for i, (c, w) in enumerate(zip(b["cols"], ws)))
        rows = []
        for i, r in enumerate(b["rows"]):
            cls = ' class="alt"' if i % 2 else ""
            cells = []
            for j, c in enumerate(r):
                k = ["term", "en", "d"][j] if j < 3 else "d"
                cells.append(f'<td class="{k}">{esc(c)}</td>')
            rows.append(f"<tr{cls}>" + "".join(cells) + "</tr>")
        cls = "t big" if b.get("big") else "t"
        return f'<table class="{cls}" dir="rtl"><thead><tr>{ths}</tr></thead><tbody>{"".join(rows)}</tbody></table>'
    if t == "term":
        h = (f'<div class="term"><div class="thead"><span class="tar">{esc(b["ar"])}</span>'
             f'<span class="ten">{esc(b["en"])}</span></div>')
        h += f'<div class="ten-def">{esc(b["def_en"]).replace(" | ", " &middot; ")}</div>'
        if b.get("def_ar"):
            lbl = "الشرح والتطبيق العملي" if b.get("lec") == 7 else "التعريف"
            h += f'<div class="tar-def"><b>{lbl}: </b>{esc(b["def_ar"])}</div>'
        h += f'<div class="eg"><b>بالبلدي: </b>{esc(b["eg"])}</div></div>'
        return h
    if t == "kv":
        rows = []
        for i, r in enumerate(b["rows"]):
            cls = ' class="alt"' if i % 2 else ""
            rows.append(f'<tr{cls}><td class="n">{esc(r[0])}</td><td>{esc(r[1])}</td>'
                        f'<td class="e">{esc(r[2])}</td></tr>')
        return (f'<table class="kvt" dir="rtl"><tr><td class="cap" colspan="3">{esc(b["title"])}</td></tr>'
                + "".join(rows) + "</table>")
    if t == "bullets":
        return '<ul class="b">' + "".join(f"<li>{esc(x)}</li>" for x in b["items"]) + "</ul>"
    if t == "note":
        cls = "note eq" if b.get("eq") else "note"
        return f'<div class="{cls}" dir="rtl">\u200f{esc(b["text"])}</div>'
    raise ValueError(t)


def measure(blocks):
    body = "".join(f'<div class="blk" data-i="{i}">{render_block(b)}</div>' for i, b in enumerate(blocks))
    html = (f'<!doctype html><html dir="rtl"><head><meta charset="utf-8"><style>{CSS}</style></head>'
            f'<body><div class="meas" id="m">{body}</div><pre id="out"></pre>'
            '<script>const a=[...document.querySelectorAll(".blk")].map(e=>+e.getBoundingClientRect().height);'
            'document.getElementById("out").textContent=JSON.stringify(a);</script></body></html>')
    p = os.path.join(HERE, "measure.html")
    open(p, "w", encoding="utf-8").write(html)
    out = subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-sandbox",
                          "--virtual-time-budget=4000", "--dump-dom", "file://" + p],
                         capture_output=True, text=True).stdout
    m = re.search(r'<pre id="out">(.*?)</pre>', out, re.S)
    if not m:
        raise SystemExit("measure failed")
    return json.loads(m.group(1))


AR_DIGITS = "٠١٢٣٤٥٦٧٨٩"


def to_ar(n):
    return "".join(AR_DIGITS[int(c)] for c in str(n))


SEC_TEXT = {}
for _b in BLOCKS:
    if _b["t"] == "sec" and _b["lec"] not in SEC_TEXT:
        SEC_TEXT[_b["lec"]] = _b["text"]


def sub_title(lec):
    t = SEC_TEXT.get(lec, "")
    return t.split(":", 1)[1].strip() if ":" in t else t


def synth_bar(lec, sub=None):
    return {"t": "sec", "lec": lec, "text": f"المحاضرة {AR_NUM[lec]} (تكملة): {sub or sub_title(lec)}"}


LEC = []
_cur = 1
for _b in BLOCKS:
    if _b["t"] == "sec":
        _cur = _b["lec"]
    LEC.append(_cur)


def main():
    probe = {"t": "sec", "lec": 1, "text": "المحاضرة ١ (تكملة): " + sub_title(1)}
    H = measure(BLOCKS + [probe])
    SEC_H = H[-1]
    H = H[:-1]
    PX_MM = 96 / 25.4
    avail = (297 - 21.6 - 11.4 - 1.8) * PX_MM

    pages, cur, i = [], None, 0
    while i < len(BLOCKS):
        b, h = BLOCKS[i], H[i]
        if cur is None:
            cur = {"items": [], "used": 0.0, "lec": LEC[i], "synth": b["t"] != "sec", "sub": None}
            if cur["synth"]:
                cur["used"] = SEC_H
            if b["t"] == "pill":
                cur["sub"] = b["text"]
                i += 1
                continue
        if cur["items"] and cur["used"] + h > avail:
            pages.append(cur); cur = None; continue
        if cur["items"] and b["t"] == "sec":
            grp = sum(H[k] for k in range(i, min(i + 4, len(H))))
            if cur["used"] + grp > avail:
                pages.append(cur); cur = None; continue
        if cur["items"] and b["t"] == "pill":
            nxt = H[i + 1] if i + 1 < len(H) else 0.0
            if cur["used"] + h + nxt > avail:
                pages.append(cur); cur = None; continue
        cur["items"].append(i)
        cur["used"] += h
        i += 1
    if cur:
        pages.append(cur)

    # lecture page ranges for the closing index
    rng = {}
    for k, pg in enumerate(pages, start=3):
        lecs = {LEC[i] for i in pg["items"]} or {pg["lec"]}
        for L in lecs:
            rng.setdefault(L, [k, k])
            rng[L][1] = k
    letters = {1: "A", 2: "B", 3: "C", 4: "D", 5: "E", 6: "F", 7: "G"}
    counts = {1: 22, 2: 7, 3: 8, 4: 5, 5: 6, 6: 7, 7: 9}
    idx_rows = []
    for L in sorted(rng):
        a, b_ = rng[L]
        pr = f"ص {to_ar(a)}" if a == b_ else f"ص {to_ar(a)}–{to_ar(b_)}"
        idx_rows.append([f"المحاضرة {AR_NUM[L]}", sub_title(L), letters[L], to_ar(counts[L]), pr])
    closing = [
        {"t": "pill", "text": "دليل المحاضرات السريع"},
        {"t": "table", "cols": ["المحاضرة", "عنوان المحاضرة", "الحرف", "عدد المصطلحات", "الصفحات"],
         "widths": [15, 43, 8, 16, 18], "rows": idx_rows},
        {"t": "note", "text": "الملخص ده بيغطي سلايدات المحاضرات السبع كلها: ٦٤ مصطلح ومفهوم، كل واحد بتعريفه الإنجليزي الأصلي وترجمته وشرحه بالمصري."},
    ]

    n = len(pages) + 2
    html = [f'<!doctype html><html dir="rtl"><head><meta charset="utf-8"><style>{CSS}{cover_css()}</style></head><body>']
    html.append(cover_html())
    # if the last content page is thin, pull trailing blocks down from the page before
    if len(pages) > 1:
        while (pages[-1]["used"] < 0.62 * avail and len(pages[-2]["items"]) > 1
               and (pages[-2]["used"] - H[pages[-2]["items"][-1]]) >= 0.80 * avail):
            i = pages[-2]["items"].pop()
            pages[-2]["used"] -= H[i]
            pages[-1]["items"].insert(0, i)
            pages[-1]["used"] += H[i]
            pages[-1]["synth"] = True
            pages[-1]["lec"] = LEC[i]
        while len(pages[-2]["items"]) > 1 and BLOCKS[pages[-2]["items"][-1]]["t"] in ("sec", "pill"):
            i = pages[-2]["items"].pop()
            pages[-2]["used"] -= H[i]
            pages[-1]["items"].insert(0, i)
            pages[-1]["used"] += H[i]

    # contents page right after the cover
    idx_parts = "".join(f'<div class="blk">{render_block(cb)}</div>' for cb in closing)
    html.append(
        f'<div class="page"><div class="band"></div>{blob_html(2)}'
        f'<div class="badge"><div class="b1">الملخص</div><div class="b2">فهرس المحاضرات</div></div>'
        f'<div class="badgeright">{CODE} · {COURSE}</div>'
        f'<div class="rail"></div><div class="railtxt">الملخص · {CODE} · {COURSE} · فهرس</div>'
        f'<div class="content idx">{idx_parts}</div>'
        f'<div class="foot"><div class="fl"><b>{to_ar(2)}</b> &nbsp;فهرس</div>'
        f'<div class="fr">{CODE} · {COURSE} (فهرس)</div></div></div>')
    for pno, pg in enumerate(pages, start=3):
        lec = pg["lec"]
        parts = []
        if pg["synth"]:
            parts.append(f'<div class="blk">{render_block(synth_bar(lec, pg["sub"]))}</div>')
        parts += [f'<div class="blk">{render_block(BLOCKS[i])}</div>' for i in pg["items"]]
        # distribute leftover vertical space so no page ends with a large hole
        if pno != n and len(parts) > 1:
            leftover = avail - pg["used"]
            extra = max(0.0, min(leftover / (len(parts) - 1) / PX_MM, 6.0))
            if extra > 0.35:
                parts = [parts[0]] + [
                    p.replace('<div class="blk"', f'<div class="blk" style="margin-top:{extra:.2f}mm"', 1)
                    for p in parts[1:]]
        last = " last" if pno == n else ""
        html.append(
            f'<div class="page{last}"><div class="band"></div>{blob_html(pno)}'
            f'<div class="badge"><div class="b1">الملخص</div><div class="b2">محاضرة {AR_NUM[lec]}</div></div>'
            f'<div class="badgeright">{CODE} · {COURSE}</div>'
            f'<div class="rail"></div><div class="railtxt">الملخص · {CODE} · {COURSE} · محاضرة {AR_NUM[lec]}</div>'
            f'<div class="content">{"".join(parts)}</div>'
            f'<div class="foot"><div class="fl"><b>{to_ar(pno)}</b> &nbsp;محاضرة {AR_NUM[lec]}</div>'
            f'<div class="fr">{CODE} · {COURSE} ({AR_NUM[lec]})</div></div></div>')
    html.append("</body></html>")
    p = os.path.join(HERE, "final.html")
    open(p, "w", encoding="utf-8").write("".join(html))
    pdf = os.path.join(HERE, "LS216.pdf")
    subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-sandbox",
                    "--no-pdf-header-footer", "--virtual-time-budget=8000",
                    f"--print-to-pdf={pdf}", "file://" + p], capture_output=True, text=True)
    print("pages:", n, "pdf:", pdf, os.path.getsize(pdf))


def blob_html(pno):
    out = []
    if pno % 3 == 0:
        out.append('<div class="blob" style="left:-24mm;bottom:52mm;width:66mm;height:66mm;background:#EED8C6;opacity:.8"></div>')
    if pno % 3 == 1:
        out.append('<div class="blob" style="left:-16mm;top:112mm;width:46mm;height:46mm;background:#F3E3D3;opacity:.9"></div>')
    if pno % 4 == 2:
        out.append('<div class="blob" style="right:-22mm;bottom:118mm;width:44mm;height:44mm;background:#F7E9DB;opacity:.9"></div>')
    if pno % 5 == 0:
        out.append('<div class="blob" style="left:-10mm;top:60mm;width:26mm;height:26mm;background:#F3E3D3;opacity:.85"></div>')
    return "".join(out)


def cover_css():
    return f"""
.cover {{ position:relative; width:210mm; height:297mm; overflow:hidden; background:#fff;
          page-break-after:always; break-after:page; }}
.cv-side {{ position:absolute; left:0; top:0; width:66mm; height:297mm; background:#fff; z-index:3; }}
.cv-logo {{ position:absolute; left:8mm; top:10.6mm; width:38mm; }}
.cv-code {{ position:absolute; left:8mm; top:259.4mm; font-family:'Liberation Serif'; font-weight:bold;
            font-size:30pt; color:{BLUE}; letter-spacing:0.2mm; line-height:1; }}
.cv-cname {{ position:absolute; left:0; top:270.8mm; width:66mm; text-align:center; font-family:'Noto Sans Arabic';
             font-weight:700; font-size:9pt; color:#2B4E8F; line-height:1.3; }}
.cv-uline {{ position:absolute; left:8mm; top:277.6mm; width:30.6mm; height:0.9pt; background:#8FA9E0; }}
.cv-blue {{ position:absolute; left:66mm; top:0; width:144mm; height:297mm; background:#1F4FC0; z-index:1; }}
.cv-frame {{ position:absolute; left:71.1mm; top:5.1mm; width:133.8mm; height:286.8mm;
             border:0.7pt solid rgba(255,255,255,.62); z-index:6; }}
.cv-head {{ position:absolute; left:69.6mm; top:19.1mm; width:129.4mm; text-align:center; z-index:4; }}
.cv-head .h1 {{ font-family:'Noto Sans Arabic'; font-weight:900; font-size:14.6pt; color:#fff; line-height:1.25; }}
.cv-head .h2 {{ font-family:'Noto Sans Arabic'; font-weight:600; font-size:8.8pt; color:#E6EDFF;
                margin-top:4.6mm; line-height:1.25; text-align:right; padding-right:1.5mm; }}
.cv-rule {{ position:absolute; left:87.5mm; top:33.6mm; width:101mm; height:0.4pt;
            background:rgba(255,255,255,.5); z-index:4; }}
.cv-mid {{ position:absolute; left:69mm; top:115.1mm; width:128.5mm; text-align:center; z-index:4; }}
.cv-mid .k {{ font-family:'Noto Sans Arabic'; font-weight:700; font-size:9.7pt; color:#EAF0FF; line-height:1.3; }}
.cv-mid .code {{ font-family:'Noto Sans Arabic'; font-weight:900; font-size:16.3pt; color:#fff;
                 margin-top:6.4mm; letter-spacing:0.3mm; line-height:1.2; }}
.cv-mid .title {{ font-family:'Noto Sans Arabic'; font-weight:900; font-size:43pt; color:#fff;
                  margin-top:7.4mm; line-height:1.16; }}
.cv-mid .title2 {{ font-family:'Noto Sans Arabic'; font-weight:900; font-size:24pt; color:#fff;
                   margin-top:0.4mm; line-height:1.16; }}
.cv-mid .ul {{ width:29.3mm; height:1pt; background:rgba(255,255,255,.9); margin:3.4mm auto 0; }}
.cv-cut {{ position:absolute; left:66mm; top:181.7mm; width:144mm; height:115.3mm; background:#E9E9E9; z-index:2;
           clip-path:polygon(0 27.5mm, 144mm 0, 144mm 115.3mm, 0 115.3mm); }}
.cv-cut .c1 {{ position:absolute; right:9.5mm; top:52.8mm; font-family:'Noto Sans Arabic'; font-weight:900;
               font-size:12.8pt; color:#1B2A44; }}
.cv-cut .c2 {{ position:absolute; right:9.5mm; top:62.3mm; font-family:'Noto Sans Arabic'; font-weight:600;
               font-size:11.6pt; color:#2B3A55; }}
.cv-foot {{ position:absolute; left:69mm; top:265.6mm; width:128.5mm; height:0; z-index:5; }}
.cv-foot .f1 {{ position:absolute; top:3.9mm; right:0; font-family:'Noto Sans Arabic'; font-weight:600;
                font-size:9.7pt; color:#33415C; white-space:nowrap; }}
.cv-foot .f2 {{ position:absolute; top:12.7mm; right:0; font-family:'Noto Sans Arabic'; font-weight:900;
                font-size:13.2pt; color:#12233F; white-space:nowrap; }}
.cv-foot .line {{ position:absolute; top:0; right:0; width:101mm; height:0.4pt; background:#9AA3B2; }}
"""


def cover_html():
    logo = base64.b64encode(open(os.path.join(HERE, "logo.png"), "rb").read()).decode()
    return f"""
<div class="cover">
  <div class="cv-blue"></div>
  <div class="cv-frame"></div>
  <div class="cv-head">
    <div class="h1">المعهد العالي للحاسبات وإدارة الأعمال بالزرقا - دمياط</div>
    <div class="h2">الفرقة الثانية — الفصل الدراسي الأول (2026 / 2027)</div>
  </div>
  <div class="cv-rule"></div>
  <div class="cv-mid">
    <div class="k">المراجعة النهائية الشاملة في:</div>
    <div class="code">{CODE}</div>
    <div class="title">دراسات اقتصادية</div>
    <div class="title2">باللغة الإنجليزية</div>
    <div class="ul"></div>
  </div>
  <div class="cv-cut">
    <div class="c1">تشمل هذه المذكرة:</div>
    <div class="c2">شرح مبسط للمنهج بالكامل &bull; أمثلة وتطبيقات عملية</div>
  </div>
  <div class="cv-foot">
    <div class="line"></div>
    <div class="f1">شعبة / قسم: نظم المعلومات الإدارية &nbsp;|&nbsp; الفرقة: الثانية (الفصل الدراسي الأول)</div>
    <div class="f2">إعداد وتنسيق: الطالب / ياسين عماد محمد رأفت</div>
  </div>
  <div class="cv-side">
    <img class="cv-logo" src="data:image/png;base64,{logo}">
    <div class="cv-code">{CODE}</div>
    <div class="cv-cname">دراسات اقتصادية باللغة الإنجليزية</div>
    <div class="cv-uline"></div>
  </div>
</div>"""


if __name__ == "__main__":
    main()

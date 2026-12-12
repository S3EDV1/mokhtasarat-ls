# -*- coding: utf-8 -*-
"""Build the LS216 summary PDF: measure blocks in Chrome, pack into A4 pages, print."""
import base64, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from toc_c import CSS as TOC_CSS, render_page
from content_a import L1, L2, L3
from content_b import L4, L5, L6
from content_c import L7
from content_d import ANCHORS, REVIEW, PAGES as REVIEW_PAGES, build_review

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

# content blocks after table splitting; the review blocks are rebuilt from the real pagination
CONTENT = BLOCKS[:-len(REVIEW)]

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
BLUE = "#2D8490"
INK = "#111827"
PANEL = "#F4F1EA"
BAND = "#F2E3D4"
FOOT = "#DDE8FC"

COURSE = "دراسات اقتصادية باللغة الإنجليزية"
CODE = "LS216"

AR_NUM = {1: "١", 2: "٢", 3: "٣", 4: "٤", 5: "٥", 6: "٦", 7: "٧"}

CSS = f"""
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{ margin:0; padding:0; }}
body {{ font-family:'Noto Sans Arabic',sans-serif; color:{INK};
        -webkit-font-smoothing:antialiased; }}
.page {{ position:relative; width:210mm; height:297mm; overflow:hidden; background:#fff;
         page-break-after:always; break-after:page; }}
.page.last {{ page-break-after:auto; break-after:auto; }}
.band {{ position:absolute; top:0; left:0; width:210mm; height:18.34mm; background:#F2E3D4; z-index:3; }}
.badge {{ position:absolute; z-index:5; top:3.2mm; left:7mm; background:#0F2E6B; border-radius:1.8mm;
          padding:1.2mm 3.2mm 1.3mm; width:28.2mm; min-width:28.2mm; text-align:center; }}
.badge .b1 {{ font-family:'Noto Kufi Arabic'; font-weight:900; font-size:8.5pt; color:#fff; line-height:1.05; }}
.badge .b2 {{ font-family:'Noto Kufi Arabic'; font-weight:700; font-size:6pt; color:#fff; opacity:.92; }}
.badgeright {{ position:absolute; z-index:5; top:4.0mm; right:7mm; font-family:'Noto Kufi Arabic';
               font-weight:700; font-size:7.2pt; color:#0F2E6B; }}
.content {{ position:absolute; top:21.6mm; left:16mm; right:15.5mm; bottom:11.4mm; z-index:2; }}
.foot {{ position:absolute; bottom:0; left:0; width:210mm; height:9.17mm; background:#DDE8FC; border-top:0.5pt solid #B9CBEC; z-index:3; }}
.foot .fl {{ position:absolute; left:8mm; top:1.9mm; font-family:'Noto Kufi Arabic'; font-weight:700;
             font-size:7pt; color:#0F2E6B; }}
.foot .fl b {{ font-weight:900; font-size:8.5pt; }}
.foot .fr {{ position:absolute; right:8mm; top:2.4mm; font-family:'Noto Kufi Arabic'; font-weight:700;
             font-size:7.2pt; color:#0F2E6B; }}
.rail {{ position:absolute; right:9.6mm; top:26mm; width:1.5mm; height:250mm; background:{BLUE};
         border-radius:1mm; z-index:1; }}
.railtxt {{ position:absolute; left:200.2mm; top:276mm; transform:rotate(-90deg); transform-origin:0 0;
            white-space:nowrap; font-family:'Noto Sans Arabic'; font-size:7pt; color:#A2A8B6;
            letter-spacing:0.2mm; z-index:1; }}
.blob {{ position:absolute; border-radius:50%; z-index:0; }}
.secwrap {{ border-bottom:0.75pt solid {NAVY}; padding-bottom:1.6mm; margin:0.4mm 0 3.8mm 0; text-align:right; }}
.sec {{ display:inline-block; max-width:100%; background:{NAVY}; color:#fff; font-family:'Noto Kufi Arabic'; font-weight:900;
        font-size:14.2pt; padding:1.4mm 5mm 1.9mm; border-radius:2.4mm; }}
.pillwrap {{ border-bottom:0.6pt solid #D8C7AC; padding-bottom:1.1mm; margin:0 0 2.2mm 0; text-align:right; }}
.pill {{ display:inline-block; background:{NAVY}; color:#fff; font-family:'Noto Kufi Arabic'; font-weight:800;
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
table.t td.term {{ color:#2D8490; font-family:'Noto Kufi Arabic'; font-weight:800; }}
table.t td.en {{ font-family:'Liberation Serif'; color:{INK}; text-align:center; direction:ltr; }}
table.t td.num {{ text-align:center; font-family:'Noto Sans Arabic'; font-weight:800; color:{BLUE}; width:5%; }}
.term {{ background:#EDF5F6; border-right:1.1mm solid #2D8490; border-radius:1mm;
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
.note.eq {{ text-align:center; direction:ltr; unicode-bidi:plaintext; font-family:'Liberation Serif',serif; font-weight:600; background:#F2F6FC; border:0.5pt solid #DCD3C0; border-right:2pt solid #2D8490; }}
.note {{ background:#F3F8F8; border-right:1.1mm solid #2D8490; border-radius:1mm; padding:1.6mm 2.8mm;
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
body, .railtxt {{ font-family:'Noto Sans Arabic',sans-serif !important; }}
.sec, .pill, table.t th, table.t td.term, .tar, .kvt .cap, .cv-head .h1, .cv-mid .title, .cv-mid .title2 {{ font-family:'Noto Kufi Arabic',sans-serif !important; }}
.definition{{background:#EDF5F6;border-right:1.1mm solid #2D8490;border-radius:1mm;padding:1.6mm 2.8mm}}
.example{{background:#F5F8FC;border:0.5pt solid #DCD3C0;border-top:2pt solid #2D8490;border-radius:1mm;padding:1.6mm 2.8mm}}
.rail{{opacity:.55}}
.eg{{background:#F5F8FC;border-right:0.7mm solid #2D8490;padding:0.8mm 1.8mm;margin-top:0.8mm}}
.formula,.equation,.math-block{{direction:ltr;unicode-bidi:plaintext;text-align:center;font-family:'Liberation Serif',serif;font-weight:600;background:#F2F6FC;border:0.5pt solid #DCD3C0;border-right:2pt solid #2D8490;border-radius:1mm;padding:1.6mm 2.8mm;line-height:1.55}}
.note.eq{{background:#F2F6FC;border:0.5pt solid #DCD3C0;border-right:2pt solid #2D8490;text-align:center;direction:ltr;unicode-bidi:plaintext;font-family:'Liberation Serif',serif;font-weight:600}}
.formula-inline,.math-inline{{direction:ltr;unicode-bidi:isolate;font-family:'Liberation Serif',serif;font-weight:600;color:#0F2E6B}}
.eqn{{direction:ltr;unicode-bidi:isolate;white-space:nowrap;font-family:'Liberation Serif',serif;font-weight:600;color:#0F2E6B}}
bdi[dir="ltr"]{{direction:ltr;unicode-bidi:isolate;font-family:'Liberation Serif',serif}}
bdi.en-nowrap{{white-space:nowrap}}
.en,.ten,.ten-def,td.en{{direction:ltr;unicode-bidi:isolate}}

"""


EQ_FORMULA = "GNE = GDP + M \u2212 X"
EQ_RE = re.compile(re.escape(EQ_FORMULA) + r"(\u002e)?")


def _eq(m):
    tail = m.group(1) or ""
    return f'<span class="eqn">{EQ_FORMULA}{tail}</span>'


def esc(s):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return EQ_RE.sub(_eq, s)


_TOK = re.compile(
    r"\([ \t]*(?:[A-Za-z0-9\u20ac$\u00a3][A-Za-z0-9 \t.,'\u2019\-\u2013/&%\u20ac$\u00a3]*)[ \t]*\)"
    r"|[A-Za-z][A-Za-z0-9]*(?:[ \t.:;'\u2019\-\u2013/&]*[A-Za-z0-9]+)*"
    r"|[\u20ac$\u00a3]?\d[\d,.]*%?")
_SKIPBLK = re.compile(r"(<(?:style|script|pre|code)\b[^>]*>.*?</(?:style|script|pre|code)>)", re.S)


def _iso_text(t):
    if not t.strip():
        return t
    items = []

    def stash(m):
        s0 = m.group(0)
        words = s0.split()
        cls = ' class="en-nowrap"' if (len(words) <= 3 and len(s0) <= 30) else ""
        items.append(f'<bdi dir="ltr"{cls}>{s0}</bdi>')
        return "\x00%d\x00" % (len(items) - 1)

    t2 = _TOK.sub(stash, t)
    # لا تترك المصطلح الإنجليزي القصير وحده في بداية/نهاية سطر: الصقه بالكلمة العربية اللي قبله
    def glue(m):
        i = int(m.group(1))
        if 'en-nowrap' in items[i]:
            return "\u00a0\x00%d\x00" % i
        return m.group(0)
    t2 = re.sub(r"(?<=[\u0600-\u06FF])\s+\x00(\d+)\x00", lambda m: glue(m), t2)
    return re.sub(r"\x00(\d+)\x00", lambda m: items[int(m.group(1))], t2)


def iso(html):
    """يعزل المصطلح الإنجليزي (والأرقام) عن النص العربي باتجاه LTR."""
    out = []
    for i, chunk in enumerate(_SKIPBLK.split(html)):
        if i % 2:
            out.append(chunk)
            continue
        for j, piece in enumerate(re.split(r"(<[^>]*>)", chunk)):
            out.append(piece if j % 2 else _iso_text(piece))
    return "".join(out)


def _render_block(b):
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
        h += f'<div class="eg"><b>ببساطة: </b>{esc(b["eg"])}</div></div>'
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
        direction = "ltr" if b.get("eq") else "rtl"
        mark = "" if b.get("eq") else "\u200f"
        return f'<div class="{cls}" dir="{direction}">{mark}{esc(b["text"])}</div>'
    raise ValueError(t)


def render_block(b):
    return iso(_render_block(b))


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


PX_MM = 96 / 25.4


def paginate(blocks):
    """Measure the blocks in Chrome, pack them into A4 pages, return the pages."""
    probe = {"t": "sec", "lec": 1, "text": "المحاضرة ١ (تكملة): " + sub_title(1)}
    H = measure(blocks + [probe])
    SEC_H = H[-1]
    H = H[:-1]
    avail = (297 - 21.6 - 11.4 - 1.8) * PX_MM

    # كل شريط "تكملة" ممكن يطلع في صفحة: ارتفاعه بيتغير حسب عدد سطور عنوانه،
    # فبنقيس كل واحد منهم بدل ما نفترض ارتفاع ثابت (الافتراض ده هو اللي كان
    # بيخلي جدول آخر الصفحة يتقطع).
    _keys, _bars = [], []
    for _lec in sorted({LEC[j] for j in range(len(blocks))}):
        _subs = [None] + [b["text"] for j, b in enumerate(blocks)
                          if b["t"] == "pill" and LEC[j] == _lec]
        for _sub in _subs:
            _keys.append((_lec, _sub or ""))
            _bars.append(synth_bar(_lec, _sub))
    BAR_H = dict(zip(_keys, measure(_bars)))

    def bar_h(lec, sub):
        return BAR_H.get((lec, sub or ""), SEC_H)

    pages, cur, i = [], None, 0
    while i < len(blocks):
        b, h = blocks[i], H[i]
        if cur is None:
            cur = {"items": [], "used": 0.0, "lec": LEC[i], "synth": b["t"] != "sec", "sub": None}
            if cur["synth"]:
                cur["used"] = bar_h(LEC[i], b["text"] if b["t"] == "pill" else None)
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
        while len(pages[-2]["items"]) > 1 and blocks[pages[-2]["items"][-1]]["t"] in ("sec", "pill"):
            i = pages[-2]["items"].pop()
            pages[-2]["used"] -= H[i]
            pages[-1]["items"].insert(0, i)
            pages[-1]["used"] += H[i]

    # إعادة حساب ارتفاع كل صفحة من البلوكات الفعلية + شريطها، ودفع أي بلوك
    # زايد للصفحة اللي بعدها بدل ما يتقطع عند حد الصفحة.
    def recompute():
        for pg in pages:
            first = blocks[pg["items"][0]] if pg["items"] else None
            pg["sub"] = first["text"] if first is not None and first["t"] == "pill" else None
            pg["used"] = sum(H[j] for j in pg["items"])
            if pg["synth"]:
                pg["used"] += bar_h(pg["lec"], pg["sub"])

    recompute()
    guard = 0
    while True:
        over = next((p for p, pg in enumerate(pages) if pg["used"] > avail + 0.5), None)
        if over is None:
            break
        guard += 1
        if guard > 200:
            raise SystemExit("build stopped: could not fit the blocks into pages")
        pg = pages[over]
        move = [pg["items"].pop()]
        while pg["items"] and blocks[move[-1]]["t"] == "pill":
            move.insert(0, pg["items"].pop())
        if not pg["items"]:
            raise SystemExit("build stopped: a single block is taller than a page: "
                             f"{blocks[move[0]].get('t')} lec={blocks[move[0]].get('lec')}")
        if over + 1 == len(pages):
            pages.append({"items": [], "used": 0.0, "lec": LEC[move[0]], "synth": True, "sub": None})
        for k in move:
            pages[over + 1]["items"].insert(0, k)
        recompute()

    return pages, avail


def anchor_pages(blocks, pages):
    """Map every review key to the physical page its anchor term actually landed on."""
    out = {}
    for key, title in ANCHORS.items():
        idx = next((j for j, b in enumerate(blocks) if b.get("ar") == title), None)
        if idx is None:
            raise SystemExit(f"build stopped: review anchor '{key}' not found in content: {title}")
        page = next((p for p, pg in enumerate(pages, start=3) if idx in pg["items"]), None)
        if page is None:
            raise SystemExit(f"build stopped: review anchor '{key}' ({title}) landed on no page")
        out[key] = page
    return out


def main():
    pages, avail = paginate(BLOCKS)
    actual = anchor_pages(BLOCKS, pages)
    if actual != REVIEW_PAGES:
        # rebuild the review table from the real pagination, then re-check it is stable
        BLOCKS[:] = CONTENT + build_review(actual)
        pages, avail = paginate(BLOCKS)
        again = anchor_pages(BLOCKS, pages)
        if again != actual:
            raise SystemExit("build stopped: review page numbers are unstable between passes: "
                             f"{actual} -> {again}")
        diff = {k: {"review_pages.json": REVIEW_PAGES.get(k), "actual": actual[k]}
                for k in actual if REVIEW_PAGES.get(k) != actual[k]}
        raise SystemExit("build stopped: review_pages.json does not match the real pagination. "
                         f"Mismatched keys: {json.dumps(diff, ensure_ascii=False)}. "
                         f"Set review_pages.json to {json.dumps(actual, ensure_ascii=False)} and rebuild.")

    n = len(pages) + 2
    html = [f'<!doctype html><html dir="rtl"><head><meta charset="utf-8"><style>{CSS}{cover_css()}{TOC_CSS}</style></head><body>']
    html.append(cover_html())

    # TOC-C page 2, with page numbers taken from the final in-memory pagination.
    rng = {}
    for physical_page, pg in enumerate(pages, start=3):
        lecs = {LEC[i] for i in pg["items"]} or {pg["lec"]}
        for lecture in lecs:
            rng.setdefault(lecture, physical_page)
    toc_rows = [(i, sub_title(lecture), rng[lecture]) for i, lecture in enumerate(sorted(rng), 1)]
    html.append(iso(render_page([("المحاضرات", toc_rows)], f"{CODE} · {COURSE}",
                                f"{COURSE} · {CODE}", page_number=2, card_height=104, gap=34)))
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
    # Interior pages use clean white paper; the fixed side rail carries the accent.
    return ""


def cover_css():
    return """
.cover { position:relative; width:595.28pt; height:841.89pt; overflow:hidden; background:#fff;
         page-break-after:always; break-after:page; }
.cv-grey { position:absolute; left:135pt; top:0; width:460pt; height:842pt; background:#E6E7EB; }
.cv-panel { position:absolute; left:135pt; top:0; width:460pt; height:842pt; background:#1D4ED7;
            clip-path: polygon(0 0, 100% 0, 100% 61.08%, 0 71.65%); }
.cv-f1 { position:absolute; left:14.1pt; top:14.4pt; width:431.5pt; height:700pt;
         border:0.6pt solid rgba(255,255,255,.22); border-bottom:0; }
.cv-f2 { position:absolute; left:20.6pt; top:20.6pt; width:418.8pt; height:700pt;
         border:0.6pt solid rgba(255,255,255,.22); border-bottom:0; }
.cv-logo { position:absolute; left:20.9pt; top:30.7pt; width:93pt; }
.cv-inst { position:absolute; top:57.5pt; right:35.6pt; font-family:'Noto Sans Arabic'; font-weight:700;
           font-size:15.9pt; line-height:1; color:#FFFFFF; white-space:nowrap; }
.cv-year { position:absolute; top:86pt; right:35.4pt; font-family:'Noto Sans Arabic'; font-weight:400;
           font-size:11.1pt; line-height:1; color:rgba(255,255,255,.9); white-space:nowrap; }
.cv-rule1 { position:absolute; top:117.2pt; left:149.1pt; width:431.5pt; height:0.7pt; background:rgba(255,255,255,.42); }
.cv-pre { position:absolute; top:266.9pt; right:34.6pt; font-family:'Noto Sans Arabic'; font-weight:700;
          font-size:12pt; line-height:1; color:rgba(255,255,255,.92); white-space:nowrap; }
.cvcode { position:absolute; top:297.8pt; right:36.8pt; font-family:'Liberation Serif'; font-weight:700;
          font-size:17.5pt; line-height:1; color:#FFFFFF; white-space:nowrap;
          background:transparent; border:0; padding:0; }
.cv-title { position:absolute; top:338pt; left:135pt; width:460pt; font-family:'Noto Kufi Arabic';
            font-weight:900; font-size:53.5pt; line-height:1.1; color:#FFFFFF; text-align:center;
            white-space:nowrap; }
.cv-inc { position:absolute; top:670.7pt; right:34.3pt; font-family:'Noto Sans Arabic'; font-weight:700;
          font-size:12.9pt; line-height:1; color:#1A2430; white-space:nowrap; }
.cv-inc2 { position:absolute; top:700.3pt; right:34.3pt; font-family:'Noto Sans Arabic'; font-weight:400;
           font-size:11.9pt; line-height:1; color:#1A2430; white-space:nowrap; }
.cv-rule2 { position:absolute; top:724pt; left:170.7pt; width:388.3pt; height:0.65pt; background:#D0D1D5; }
.cv-sec { position:absolute; top:736pt; right:34.3pt; font-family:'Noto Sans Arabic'; font-weight:400;
          font-size:10.6pt; line-height:1; color:#393E46; white-space:nowrap; }
.cv-name { position:absolute; top:758pt; right:34.2pt; font-family:'Noto Sans Arabic'; font-weight:700;
           font-size:14pt; line-height:1; color:#1A2430; white-space:nowrap; }
.cv-footcode { position:absolute; top:780pt; left:25pt; text-align:left;
               font-family:'Liberation Serif'; font-weight:700; font-size:34pt; line-height:1; color:#1D4ED7; }
.cv-footsub { position:absolute; top:822pt; left:25pt; text-align:left;
              font-family:'Noto Sans Arabic'; font-weight:600; font-size:7.9pt; color:#0C1425; line-height:1.25; white-space:nowrap; }
.cv-footrule { position:absolute; top:813.5pt; left:40.15pt; width:61.5pt; height:2.8pt; background:rgba(29,78,215,.47); }
"""


TITLE_LINES = ["دراسات اقتصادية", "باللغة الإنجليزية"]
TITLE_SIZE = 45.5
TRULE_TOP = 454.0


def cover_html():
    logo = base64.b64encode(open(os.path.join(HERE, "institute_logo.png"), "rb").read()).decode()
    title = "<br>".join(TITLE_LINES)
    return f"""
<div class="cover">
  <div class="cv-grey"></div>
  <div class="cv-panel"><div class="cv-f1"></div><div class="cv-f2"></div></div>
  <img class="cv-logo" src="data:image/png;base64,{logo}">
  <div class="cv-inst">المعهد العالي للحاسبات وإدارة الأعمال بالزرقا - دمياط</div>
  <div class="cv-year">الفرقة الثانية - الفصل الدراسي الأول (<span dir="ltr">2026 / 2027</span>)</div>
  <div class="cv-rule1"></div>
  <div class="cv-pre">المراجعة النهائية الشاملة في:</div>
  <div class="cvcode">{CODE}</div>
  <div class="cv-title" style="font-size:{TITLE_SIZE}pt">{title}</div>
  <div class="cv-inc">تشمل هذه المذكرة:</div>
  <div class="cv-inc2">شرح مبسط للمنهج بالكامل &bull; أمثلة وتطبيقات عملية</div>
  <div class="cv-rule2"></div>
  <div class="cv-sec">شعبة / قسم: نظم المعلومات الإدارية &nbsp;|&nbsp; الفرقة: الثانية (الفصل الدراسي الأول)</div>
  <div class="cv-name">إعداد وتنسيق: الطالب / ياسين عماد محمد رأفت</div>
  <div class="cv-footcode">{CODE}</div>
  <div class="cv-footsub">دراسات اقتصادية باللغة الإنجليزية</div>
  <div class="cv-footrule"></div>
</div>"""


if __name__ == "__main__":
    main()

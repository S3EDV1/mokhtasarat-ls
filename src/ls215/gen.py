# -*- coding: utf-8 -*-
"""LS212 summary builder: measure -> paginate (atom level) -> render -> print."""
import html, json, os, re, subprocess

W, H = 595.0, 842.0
C_TOP, C_BOT = 58.0, 812.0
CONTENT_H = 750.0
GAP_BLK = 3.4
SEC_GAP = 10.0
PX2PT = 0.75
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE
LOGO = os.path.join(HERE, "institute_logo.png")
CODE = "LS215"
SUBJ = "القانون التجاري"
CHROME = "/usr/bin/google-chrome"

def esc(t):
    return html.escape(t, quote=False)

def inline(t):
    t = esc(t)
    t = re.sub(r"`([^`]+)`", r'<code class="ic">\1</code>', t)
    t = t.replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>")
    t = t.replace("[[L]]", '<span dir="ltr" style="unicode-bidi:isolate">').replace("[[/L]]", "</span>")
    return t

bdi = inline


def definition(text):
    return f'<div class="definition">{bdi(text)}</div>'


def example(text):
    return f'<div class="example">{bdi(text)}</div>'


def equation(text):
    return f'<div class="formula" dir="ltr">{esc(text)}</div>'

CSS = """
@page { size: 595pt 842pt; margin: 0; }
* { box-sizing: border-box; }
html, body { margin:0; padding:0; }
body { background:#fff; font-family:'Noto Sans Arabic',sans-serif; font-size:7pt; color:#20242B;
       -webkit-font-smoothing:antialiased; }
.page.sheet { position:relative; width:595pt; height:841.4pt; overflow:hidden;
        background:#fff; page-break-after:always; break-after:page; }
.page.sheet:last-child { page-break-after:auto; break-after:auto; }
.band { position:absolute; top:0; left:0; width:595pt; height:52pt; background:#F2E3D3; }
.badge { position:absolute; top:9pt; left:20pt; width:80pt; padding:4pt 0 4.5pt;
         background:#0F2E6B; border-radius:5pt; text-align:center; color:#fff; line-height:1.42; }
.badge b { display:block; font-family:'Noto Kufi Arabic',sans-serif; font-weight:700; font-size:7pt; }
.badge span { display:block; font-family:'Noto Kufi Arabic',sans-serif; font-weight:400; font-size:7pt; opacity:.92; }
.cardbg { position:absolute; top:56pt; left:16pt; width:563pt; height:756pt;
          background:#fff; border-radius:2pt; }
.tab { position:absolute; right:0; top:64pt; width:4.5pt; height:150pt; background:#7A62B3;
       border-radius:2pt 0 0 2pt; opacity:.85; }
.deco { position:absolute; top:0; left:0; }
.content { position:absolute; top:58pt; left:30pt; width:535pt; }
.foot { position:absolute; bottom:0; left:0; width:595pt; height:26pt; background:#DDE8FC;
        display:flex; align-items:center; justify-content:space-between;
        padding:0 20pt; font-size:7pt; color:#0F2E6B; border-top:0.5pt solid #B9CBEC; }
.foot .fr { font-family:'Noto Kufi Arabic',sans-serif; font-weight:700; }
.foot .fl { font-family:'Noto Kufi Arabic',sans-serif; font-weight:600; }
.header-meta { position:absolute; top:13pt; right:20pt; z-index:5; color:#0F2E6B; font:700 7pt 'Noto Kufi Arabic',sans-serif; }

.sec { margin:0 0 9pt 0; }
.bar { display:inline-block; background:#0F2E6B; color:#fff; font-weight:700; font-size:7pt;
       padding:3pt 11pt 3.6pt; border-radius:8pt; line-height:1.42; }
.head { text-align:right; }
.line { position:relative; height:1.4pt; margin-top:2pt; background:#0F2E6B; opacity:.9; }
.line::after { content:''; position:absolute; right:0; top:-2.2pt; width:5pt; height:5.6pt;
               background:#7A62B3; }
.body { display:flex; flex-direction:column; gap:3pt; margin-top:3.5pt; }
.blk { margin:0; }

ul.b { list-style:none; margin:0; padding:0 10pt 0 0; }
ul.b li { position:relative; padding:0; margin:0 0 1.2pt 0; line-height:1.42; }
ul.b li:last-child { margin-bottom:0; }
ul.b li::before { content:'-'; position:absolute; right:-10pt; top:0; color:#0F2E6B; }

.kv { display:flex; align-items:flex-start; gap:4pt; margin-bottom:1.6pt; line-height:1.42; }
.kv:last-child { margin-bottom:0; }
.kv .t { flex:0 0 auto; background:#fff; border:0.5pt solid #DCD3C0; border-radius:3pt;
         color:#7A62B3; font-weight:700; padding:0 5pt; }
.kv .d { flex:1 1 auto; }
.kv .d::before { content:'◀'; color:#7A62B3; font-size:5.5pt; margin-left:3pt; vertical-align:1pt; }

table.tb { width:100%; border-collapse:separate; border-spacing:0 1pt; margin:0; }
table.tb thead th { background:#0F2E6B; color:#fff; border:0.5pt solid #0F2E6B; font-weight:700; font-size:7pt;
                    padding:2.4pt 5pt; text-align:right; }
table.tb thead th:first-child { border-radius:0 4pt 4pt 0; }
table.tb thead th:last-child { border-radius:4pt 0 0 4pt; }
table.tb tbody td { background:#F5F1EA; border:0.5pt solid #DCD3C0; padding:2pt 5pt; font-size:7pt; text-align:right;
                    vertical-align:top; line-height:1.42; }
table.tb tbody tr td:first-child { border-radius:0 4pt 4pt 0; }
table.tb tbody tr td:last-child { border-radius:4pt 0 0 4pt; }
td.ltr, th.ltr { direction:ltr; text-align:left; font-family:'Liberation Serif'; }
td.mono, th.mono { direction:ltr; text-align:left; font-family:'Liberation Mono'; }

.code { direction:ltr; text-align:left; background:#F3F6FD; border:0.5pt solid #DCD3C0; border-left:2pt solid #0F2E6B;
        border-radius:3pt; padding:3pt 6pt; font-family:'Liberation Mono',monospace; font-size:7pt;
        line-height:1.48; white-space:pre; color:#1A2233; }
.out { direction:ltr; text-align:left; background:#F3F6FD; border:0.5pt solid #DCD3C0; border-left:2pt solid #0F2E6B; border-radius:3pt;
       padding:3pt 6pt; font-family:'Liberation Mono'; font-size:7pt; line-height:1.48;
       white-space:pre; }
.out .lbl { font-family:'Noto Sans Arabic',sans-serif; color:#0F2E6B; font-weight:700; direction:rtl;
            display:inline-block; margin-left:5pt; }

.cards { display:flex; gap:4pt; }
.cards .c { flex:1 1 0; background:#fff; border:0.5pt solid #E2D9C7; border-top:2pt solid #0F2E6B;
            border-radius:3pt; padding:2.5pt 6pt; line-height:1.42; }
.cards .c b { color:#0F2E6B; display:block; font-weight:700; }

.note { background:#FDF4E8; border-right:2.5pt solid #C08A45; border-radius:2pt;
        padding:2.6pt 7pt 3pt; line-height:1.42; }
.note b { color:#8A5A1E; }
 .kv { background:#F8F6FB; border-right:2pt solid #7A62B3; padding-right:4pt; }
 .kv .t { background:#F3F0FA; border-color:#D8CFEA; color:#7A62B3; }
 .cards .c { border-top-color:#7A62B3; }
 .note { background:#F7F5FA; border-right:2.5pt solid #7A62B3; }
 .note b { color:#7A62B3; }
 .definition { background:#F3F0FA; border-right:2.5pt solid #7A62B3; border-radius:2pt; padding:2.6pt 7pt 3pt; }
 .example { background:#F5F3FA; border:0.5pt solid #DDD6EB; border-top:2pt solid #7A62B3; border-radius:3pt; padding:3pt 6pt; }
 .formula,.equation,.math-block,.note.eq { background:#F5F3FA; border:0.7pt solid #DDD6EB; border-right:2.5pt solid #7A62B3; border-radius:3pt; padding:3pt 7pt; direction:ltr; unicode-bidi:plaintext; text-align:center; font-family:'Liberation Serif',serif; font-weight:600; }
.sub { display:inline-block; background:#E7EEFB; color:#0F2E6B; font-weight:700;
       border-radius:7pt; padding:1pt 8pt 1.4pt; }
.subln { text-align:right; }

.pyr { display:flex; flex-direction:column; align-items:center; gap:1.4pt; }
.pyr div { text-align:center; color:#fff; font-weight:700; border-radius:2pt; padding:1.6pt 0 2pt; }

code.ic { font-family:'Liberation Mono',monospace; font-size:7pt; background:#F3F6FD; border:0.5pt solid #DCD3C0; border-radius:2pt;
          padding:0 2pt; direction:ltr; unicode-bidi:isolate; }

.cover { background:#FFFFFF; }
/* ---- الغلاف: مواصفات الغلاف الموحّد (cover_spec.md) ---- */
.cv-grey { position:absolute; top:0; left:135pt; width:460pt; height:842pt; background:#E6E7EB; }
.cv-panel { position:absolute; top:0; left:135pt; width:460pt; height:842pt; background:#1D4ED7;
            clip-path:polygon(0 0, 100% 0, 100% 61.08%, 0 71.65%); }
.cv-f1 { position:absolute; left:14.1pt; top:14.4pt; width:431.5pt; height:700pt;
         border:0.6pt solid rgba(255,255,255,.22); border-bottom:none; }
.cv-f2 { position:absolute; left:20.6pt; top:20.6pt; width:418.8pt; height:700pt;
         border:0.6pt solid rgba(255,255,255,.22); border-bottom:none; }
.cv-logo { position:absolute; top:30.7pt; left:20.9pt; width:93pt; }
.cv-inst { position:absolute; top:57.5pt; right:35.6pt; color:#FFFFFF; font-family:'Noto Sans Arabic';
           font-weight:700; font-size:15.9pt; line-height:1; white-space:nowrap; }
.cv-year { position:absolute; top:86pt; right:35.4pt; color:rgba(255,255,255,.9);
           font-family:'Noto Sans Arabic'; font-weight:400; font-size:11.1pt; line-height:1; white-space:nowrap; }
.cv-rule1 { position:absolute; top:117.2pt; left:149.1pt; width:431.5pt; height:0.7pt;
            background:rgba(255,255,255,.42); }
.cv-pre { position:absolute; top:266.9pt; right:34.6pt; color:rgba(255,255,255,.92);
          font-family:'Noto Sans Arabic'; font-weight:700; font-size:12pt; line-height:1; white-space:nowrap; }
.cvcode { position:absolute; top:297.8pt; right:36.8pt; color:#FFFFFF; font-family:'Liberation Serif';
          font-weight:700; font-size:17.5pt; line-height:1; letter-spacing:0; white-space:nowrap;
          background:transparent; border:0; padding:0; }
.cv-title { position:absolute; top:338pt; left:135pt; width:460pt; color:#FFFFFF;
            font-family:'Noto Kufi Arabic',sans-serif; font-weight:900; font-size:50.9pt;
            line-height:1.1; text-align:center; }
.cv-inc { position:absolute; top:670.7pt; right:34.3pt; color:#1A2430; font-family:'Noto Sans Arabic';
          font-weight:700; font-size:12.9pt; line-height:1; white-space:nowrap; }
.cv-inc2 { position:absolute; top:700.3pt; right:34.3pt; color:#1A2430; font-family:'Noto Sans Arabic';
           font-weight:400; font-size:11.9pt; line-height:1; white-space:nowrap; }
.cv-rule2 { position:absolute; top:724pt; left:170.7pt; width:388.3pt; height:0.65pt; background:#D0D1D5; }
.cv-sec { position:absolute; top:736pt; right:34.3pt; color:#393E46; font-family:'Noto Sans Arabic';
          font-weight:400; font-size:10.6pt; line-height:1; white-space:nowrap; }
.cv-name { position:absolute; top:758pt; right:34.2pt; color:#1A2430; font-family:'Noto Sans Arabic';
           font-weight:700; font-size:14pt; line-height:1; white-space:nowrap; }
.cv-footcode { position:absolute; top:780pt; left:25pt; text-align:left; color:#1D4ED7;
               font-family:'Liberation Serif'; font-weight:700; font-size:34pt; line-height:1;
               letter-spacing:0; white-space:nowrap; background:transparent; border:0; padding:0; }
.cv-footsub { position:absolute; top:822pt; left:25pt; text-align:left; color:#0C1425;
              font-family:'Noto Sans Arabic'; font-weight:600; font-size:9.5pt; line-height:1.25; white-space:nowrap; }
.cv-footrule { position:absolute; top:813.5pt; left:40.85pt; width:61.5pt; height:2.8pt;
               background:rgba(29,78,215,.47); }
/* Unified Arabic typography: Sans body, Kufi headings. */
body, .out .lbl { font-family:'Noto Sans Arabic',sans-serif !important; }
.bar, .sub, .cv-title { font-family:'Noto Kufi Arabic',sans-serif !important; }

"""

DECO = """<svg class="deco" width="595" height="842" viewBox="0 0 595 842" xmlns="http://www.w3.org/2000/svg">
<rect x="589" y="52" width="6" height="764" fill="#7A62B3" opacity="0.55"/>
<rect x="585" y="64" width="4" height="146" fill="#7A62B3" opacity="0.45"/>
</svg>"""

AR_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
def ar_num(n):
    return str(n).translate(AR_DIGITS)

# ---------------------------------------------------------------- blocks
def atoms_of(b):
    if b[0] == "t":
        return len(b[2])
    if b[0] == "b":
        return len(b[1])
    if b[0] == "kv":
        return len(b[1])
    return 1

def r_block(b, a0=0, a1=None):
    k = b[0]
    n = atoms_of(b)
    a1 = n if a1 is None else a1
    if k == "b":
        lis = "".join(f'<li data-atom="{i}">{bdi(x)}</li>' for i, x in enumerate(b[1][a0:a1]))
        return f'<ul class="b">{lis}</ul>'
    if k == "kv":
        rows = "".join(f'<div class="kv" data-atom="{i}"><span class="t">{bdi(t)}</span>'
                       f'<span class="d">{bdi(d)}</span></div>'
                       for i, (t, d) in enumerate(b[1][a0:a1]))
        return f"<div>{rows}</div>"
    if k == "t":
        head, rows = b[1], b[2][a0:a1]
        aligns = b[3] if len(b) > 3 else None
        ths = ""
        for i, h in enumerate(head):
            cls = f' class="{aligns[i]}"' if aligns and aligns[i] else ""
            ths += f"<th{cls}>{bdi(h)}</th>"
        trs = ""
        for ri, r in enumerate(rows):
            tds = ""
            for i, c in enumerate(r):
                cls = f' class="{aligns[i]}"' if aligns and aligns[i] else ""
                tds += f"<td{cls}>{bdi(c)}</td>"
            trs += f'<tr data-atom="{a0 + ri}">{tds}</tr>'
        return f'<table class="tb"><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table>'
    if k == "c":
        body = esc("\n".join(b[1]))
        s = f'<div class="code">{body}</div>'
        if len(b) > 2 and b[2]:
            out = esc("\n".join(b[2]))
            s += (f'<div class="out" style="margin-top:2pt">'
                  f'<span class="lbl">الناتج:</span>{out}</div>')
        return s
    if k == "o":
        return f'<div class="out"><span class="lbl">الناتج:</span>{esc(b[1])}</div>'
    if k == "cd":
        cs = "".join(f'<div class="c"><b>{bdi(t)}</b>{bdi(d)}</div>' for t, d in b[1])
        return f'<div class="cards">{cs}</div>'
    if k == "n":
        return f'<div class="note">{bdi(b[1])}</div>'
    if k == "sub":
        return f'<div class="subln"><span class="sub">{bdi(b[1])}</span></div>'
    if k == "pyr":
        items = b[1]
        widths = [46, 68, 92] if len(items) == 3 else [40 + i * 18 for i in range(len(items))]
        colors = ["#0F2E6B", "#7A62B3", "#A18DCB", "#C9BCE2"]
        divs = "".join(
            f'<div style="width:{widths[i]}%;background:{colors[min(i, 3)]}">{bdi(t)}</div>'
            for i, t in enumerate(items))
        return f'<div class="pyr">{divs}</div>'
    raise ValueError(k)

def r_section(sec, cont=False, parts=None, idx=0, bare=False, stretch=0.0, last_sec=False):
    """parts: list of (block_idx, a0, a1) to render; None = whole section"""
    if bare:
        title = "تكملة المحاضرة السابقة"
    else:
        title = sec["title"] + (" (تكملة)" if cont else "")
    if parts is None:
        parts = [(i, 0, atoms_of(b)) for i, b in enumerate(sec["blocks"])]
    n = len(parts)
    out = []
    for k, (bi, a0, a1) in enumerate(parts):
        st = ""
        if stretch > 0 and not (last_sec and k == n - 1):
            st = f' style="margin-bottom:{stretch:.1f}pt"'
        out.append(f'<div class="blk" data-blk="{bi}"{st}>{r_block(sec["blocks"][bi], a0, a1)}</div>')
    blocks = "".join(out)
    return (f'<div class="sec" data-i="{idx}">'
            f'<div class="head"><div class="bar">{bdi(title)}</div>'
            f'<div class="line"></div></div>'
            f'<div class="body">{blocks}</div></div>')

# ---------------------------------------------------------------- pages
def page_html(body, lec_label, page_no, cover=False):
    if cover:
        return f'<div class="page sheet cover">{body}</div>'
    foot = (f'<div class="foot"><span class="fr">{CODE} · {SUBJ}</span>'
            f'<span class="fl">{lec_label} | صفحة {ar_num(page_no)}</span></div>')
    return (f'<div class="page sheet">{DECO}<div class="band"></div><div class="cardbg"></div><div class="tab"></div>'
            f'<div class="badge"><b>الملخص</b><span>{lec_label}</span></div>'
            f'<div class="header-meta">{CODE} · {SUBJ}</div>'
            f'<div class="content">{body}</div>{foot}</div>')

def cover_html():
    return f"""
<div class="cv-grey"></div>
<div class="cv-panel">
  <div class="cv-f1"></div>
  <div class="cv-f2"></div>
</div>
<img class="cv-logo" src="file://{LOGO}">
<div class="cv-inst">المعهد العالي للحاسبات وإدارة الأعمال بالزرقا - دمياط</div>
<div class="cv-year">الفرقة الثانية، الفصل الدراسي الأول <span dir="ltr" style="unicode-bidi:isolate">(2026 / 2027)</span></div>
<div class="cv-rule1"></div>
<div class="cv-pre">المراجعة النهائية الشاملة في:</div>
<div class="cvcode">{CODE}</div>
<div class="cv-title">القانون التجاري</div>
<div class="cv-inc">تشمل هذه المذكرة:</div>
<div class="cv-inc2">شرح مبسط للمنهج بالكامل • أمثلة وتطبيقات عملية</div>
<div class="cv-rule2"></div>
<div class="cv-sec">شعبة / قسم: نظم المعلومات الإدارية | الفرقة: الثانية (الفصل الدراسي الأول)</div>
<div class="cv-name">إعداد وتنسيق: الطالب / ياسين عماد محمد رأفت</div>
<div class="cv-footcode">{CODE}</div>
<div class="cv-footrule"></div>
<div class="cv-footsub">القانون التجاري</div>
"""

def doc(body):
    return (f'<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
            f'<style>{CSS}</style></head><body>{body}</body></html>')

# ---------------------------------------------------------------- measure
def measure(sections):
    body = "".join(r_section(s, idx=i) for i, s in enumerate(sections))
    js = """
<script>
window.addEventListener('load', function(){
 document.fonts.ready.then(function(){
  var out = [];
  document.querySelectorAll('.sec').forEach(function(s){
    var sec = {head: s.querySelector('.head').getBoundingClientRect().height, blocks: []};
    s.querySelectorAll('.body > .blk').forEach(function(b){
      var blk = {h: b.getBoundingClientRect().height, kind: '', atoms: [], thead: 0};
      var tb = b.querySelector('table.tb');
      if (tb) {
        blk.kind = 't';
        var th = tb.querySelector('thead');
        blk.thead = th ? th.getBoundingClientRect().height : 0;
        tb.querySelectorAll('tbody tr').forEach(function(tr){
          blk.atoms.push(tr.getBoundingClientRect().height);
        });
      } else if (b.querySelector('ul.b')) {
        blk.kind = 'b';
        b.querySelectorAll('ul.b li').forEach(function(li){
          blk.atoms.push(li.getBoundingClientRect().height);
        });
      } else if (b.querySelector('.kv')) {
        blk.kind = 'kv';
        b.querySelectorAll('.kv').forEach(function(r){
          blk.atoms.push(r.getBoundingClientRect().height);
        });
      } else if (b.querySelector('.subln')) {
        blk.kind = 'sub';
        blk.atoms.push(blk.h);
      } else {
        blk.kind = 'x';
        blk.atoms.push(blk.h);
      }
      sec.blocks.push(blk);
    });
    out.push(sec);
  });
  var d = document.createElement('div'); d.id='MEASURE';
  d.textContent = JSON.stringify(out); document.body.appendChild(d);
 });
});
</script>"""
    path = f"{OUT}/measure.html"
    open(path, "w", encoding="utf-8").write(doc(f'<div style="width:535pt">{body}{js}</div>'))
    r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
                        "--virtual-time-budget=9000", "--dump-dom", f"file://{path}"],
                       capture_output=True, text=True)
    m = re.search(r'<div id="MEASURE">(.*?)</div>', r.stdout, re.S)
    if not m:
        print(r.stdout[-1500:], r.stderr[-800:])
        raise SystemExit("measure failed")
    raw = json.loads(html.unescape(m.group(1)))
    out = []
    for si, sec in enumerate(raw):
        src = sections[si]["blocks"]
        blocks = []
        for bi, b in enumerate(sec["blocks"]):
            atoms = [a * PX2PT for a in b["atoms"]]
            head = b["thead"] * PX2PT
            h = b["h"] * PX2PT
            if b["kind"] == "t" and atoms:
                sp = (h - head - sum(atoms)) / (len(atoms) + 1)
                sp = max(sp, 0.0)
            elif b["kind"] in ("b", "kv") and len(atoms) > 1:
                sp = (h - sum(atoms)) / (len(atoms) - 1)
                sp = max(sp, 0.0)
            else:
                sp = 0.0
            keep = False
            sb = src[bi] if bi < len(src) else None
            if sb is not None and sb[0] == "sub" and "خريطة المحاضرة" in sb[1]:
                keep = True
            blocks.append({"kind": b["kind"], "h": h, "atoms": atoms,
                           "head": head, "sp": sp, "keep": keep})
        out.append({"head": sec["head"] * PX2PT, "blocks": blocks})
    return out

# ---------------------------------------------------------------- paginate
def block_height(b, a0, a1):
    k = a1 - a0
    if k <= 0:
        return 0.0
    if b["kind"] == "t":
        return b["head"] + sum(b["atoms"][a0:a1]) + b["sp"] * (k + 1)
    if b["kind"] in ("b", "kv"):
        return sum(b["atoms"][a0:a1]) + b["sp"] * (k - 1)
    return b["h"]

def paginate(sections, meas):
    pages, cur, used = [], [], 0.0

    def flush():
        nonlocal cur, used
        if cur:
            pages.append(cur)
        cur, used = [], 0.0

    MIN_START = 95.0
    for si, (sec, m) in enumerate(zip(sections, meas)):
        head = m["head"]
        blocks = m["blocks"]
        sec_total = sum(block_height(b, 0, len(b["atoms"])) for b in blocks) + GAP_BLK * max(0, len(blocks) - 1) + SEC_GAP
        if used > 0 and (CONTENT_H - used) < head + 3.5 + min(sec_total, MIN_START):
            flush()
        bi, a0 = 0, 0
        cont = False
        while bi < len(blocks):
            avail = CONTENT_H - used - head - 3.5 - SEC_GAP
            # try to place as many atoms as possible
            placed = []
            b = blocks[bi]
            while bi < len(blocks):
                b = blocks[bi]
                n = len(b["atoms"])
                if a0 == 0:
                    # first atom must fit with head already accounted
                    need = block_height(b, 0, 1) + (SEC_GAP if not placed else GAP_BLK)
                    if b.get("kind") == "sub" and bi + 1 < len(blocks):
                        nb = blocks[bi + 1]
                        if b.get("keep"):
                            need += block_height(nb, 0, len(nb["atoms"])) + GAP_BLK
                        else:
                            need += block_height(nb, 0, 1) + GAP_BLK
                    if need > avail:
                        break
                # how many atoms fit
                k = 0
                hh = 0.0
                for j in range(a0, n):
                    cand = block_height(b, a0, j + 1)
                    add = cand - hh
                    if (GAP_BLK if (placed or hh) else 0) + add + hh <= avail and cand <= avail:
                        hh = cand
                        k = j + 1 - a0
                    else:
                        break
                if k == 0:
                    break
                # avoid ugly 1-atom remainder for long blocks
                if k < n - a0 and (n - a0) >= 4 and (n - a0 - k) < 2:
                    k = n - a0 - 2
                    if k <= 0:
                        break
                placed.append((bi, a0, a0 + k))
                avail -= block_height(b, a0, a0 + k) + (GAP_BLK if len(placed) > 1 else 0)
                if a0 + k < n:
                    a0 = a0 + k
                    break
                bi += 1
                a0 = 0
            if not placed:
                if not cur:
                    # nothing fits on an empty page: force one atom
                    placed = [(bi, a0, a0 + 1)]
                    a0 += 1
                    if a0 >= len(blocks[bi]["atoms"]):
                        bi += 1
                        a0 = 0
                else:
                    flush()
                    continue
            cur.append((si, cont, placed))
            h = head + 3.5 + SEC_GAP
            for idx, (b_, x, y) in enumerate(placed):
                h += block_height(blocks[b_], x, y) + (GAP_BLK if idx else 0)
            used += h
            cont = True
            if bi < len(blocks) or a0 > 0:
                flush()
    flush()
    return pages

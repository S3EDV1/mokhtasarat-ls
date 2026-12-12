# -*- coding: utf-8 -*-
"""LS212 summary builder: measure -> paginate (atom level) -> render -> print."""
import html, json, re, subprocess

W, H = 595.0, 842.0
C_TOP, C_BOT = 58.0, 768.0
CONTENT_H = C_BOT - C_TOP - 8.0    # 746 (8pt safety above the footer)
GAP_BLK = 2.6
SEC_GAP = 6.0
PX2PT = 0.75
OUT = "/downloads/ls212"
CHROME = "/usr/bin/google-chrome"

def esc(t):
    return html.escape(t, quote=False)

RUN = re.compile(r"""[A-Za-z0-9_ \t=+\-*/^%<>!&|.,()\[\]{}"'$#~:;?]{1,200}""")

def wrap_latin(text):
    def rep(m):
        s = m.group(0)
        if not re.search(r"[A-Za-z]", s):
            return s
        core = s.strip()
        if not core:
            return s
        lead = s[:len(s) - len(s.lstrip())]
        trail = s[len(s.rstrip()):]
        pre = ""
        sep = ""
        mm = re.match(r"^[.:;\u060c]+", core)
        if mm and re.search(r"[A-Za-z]", core[mm.end():]):
            pre = mm.group(0)
            core = core[mm.end():].strip()
            sep = " "
        if not core:
            return s
        return f'{lead}{pre}{sep}<bdi dir="ltr" style="unicode-bidi:isolate">{core}</bdi>{trail}'
    return RUN.sub(rep, text)


AR_DIG = re.compile("[\u0660-\u0669]+:?")


def isolate_digits(html):
    return AR_DIG.sub(lambda m: f'<span dir="rtl" style="unicode-bidi:isolate">{m.group(0)}</span>', html)

def inline(t):
    t = esc(t)
    t = t.replace("&lt;b&gt;", "\x01").replace("&lt;/b&gt;", "\x02")
    parts = t.split("`")
    out = []
    for i, part in enumerate(parts):
        if i % 2 == 0:
            out.append(wrap_latin(part))
        else:
            out.append(f'<code class="ic">{part}</code>')
    t = "".join(out)
    return isolate_digits(t).replace("\x01", "<b>").replace("\x02", "</b>")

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
body { background:#fff; font-family:'Noto Sans Arabic',sans-serif; font-size:7.6pt; color:#20242B;
       -webkit-font-smoothing:antialiased; }
.page { position:relative; width:595pt; height:841.4pt; overflow:hidden;
        background:#fff; page-break-after:always; break-after:page; }
.page:last-child { page-break-after:auto; break-after:auto; }
.band { position:absolute; top:0; left:0; width:595pt; height:51.84pt; background:#F2E3D3; }
.badge { position:absolute; top:9pt; left:20pt; width:80pt; padding:4pt 0 4.5pt;
         background:#0F2E6B; border-radius:5pt; text-align:center; color:#fff; line-height:1.40; }
.badge b { display:block; font-family:'Noto Kufi Arabic',sans-serif; font-weight:700; font-size:7.6pt; }
.badge span { display:block; font-family:'Noto Kufi Arabic',sans-serif; font-weight:400; font-size:7.6pt; opacity:.92; }
.cardbg { position:absolute; top:56pt; left:16pt; width:563pt; height:756pt;
          background:#fff; border-radius:2pt; }
.tab { position:absolute; right:0; top:64pt; width:4.5pt; height:150pt; background:#2E8B78;
       border-radius:2pt 0 0 2pt; opacity:.85; }
.deco { position:absolute; top:0; left:0; }
.content { position:absolute; top:58pt; left:30pt; width:535pt; }
.foot { position:absolute; bottom:0; left:0; width:595pt; height:26pt; background:#DDE8FC;
        display:flex; align-items:center; justify-content:space-between;
        padding:0 20pt; font-size:7.2pt; color:#0F2E6B; border-top:0.5pt solid #B9CBEC; }
.foot .fr { font-family:'Noto Kufi Arabic',sans-serif; font-weight:700; }
.foot .fl { font-family:'Noto Kufi Arabic',sans-serif; font-weight:600; }
.header-meta { position:absolute; top:13pt; right:20pt; z-index:5; color:#0F2E6B; font:700 7.2pt 'Noto Kufi Arabic',sans-serif; }

.sec { margin:0 0 8pt 0; }
.bar { display:inline-block; background:#0F2E6B; color:#fff; font-weight:700; font-size:7.6pt;
       padding:3pt 11pt 3.6pt; border-radius:8pt; line-height:1.4; }
.head { text-align:right; }
.line { position:relative; height:1.4pt; margin-top:2pt; background:#0F2E6B; opacity:.9; }
.line::after { content:''; position:absolute; right:0; top:-2.2pt; width:5pt; height:5.6pt;
               background:#2E8B78; }
.body { display:flex; flex-direction:column; gap:3pt; margin-top:4pt; }
.blk { margin:0; }

ul.b { list-style:none; margin:0; padding:0 10pt 0 0; }
ul.b li { position:relative; padding:0; margin:0 0 1.2pt 0; line-height:1.62; }
ul.b li:last-child { margin-bottom:0; }
.fixnote { font-size:7pt; color:#8A5A1E; line-height:1.45; margin:1pt 0 1.6pt;
            border-right:2pt solid #C08A45; padding-right:5pt; }
ul.b li::before { content:'-'; position:absolute; right:-10pt; top:0; color:#0F2E6B; }

.kv { display:flex; align-items:flex-start; gap:4pt; margin-bottom:1.25pt; line-height:1.48; }
.kv:last-child { margin-bottom:0; }
.kv .t { flex:0 0 auto; background:#fff; border:0.5pt solid #DCD3C0; border-radius:3pt;
         color:#2E8B78; font-weight:700; padding:0 5pt; }
.kv .d { flex:1 1 auto; }
.kv .d::before { content:'◀'; color:#2E8B78; font-size:8.5pt; margin-left:3pt; vertical-align:1pt; }

table.tb { width:100%; border-collapse:separate; border-spacing:0 1pt; margin:0; }
table.tb thead th { background:#0F2E6B; color:#fff; border:0.5pt solid #0F2E6B; font-weight:700; font-size:7.6pt;
                    padding:2.4pt 5pt; text-align:right; }
table.tb thead th:first-child { border-radius:0 4pt 4pt 0; }
table.tb thead th:last-child { border-radius:4pt 0 0 4pt; }
table.tb tbody td { background:#F5F1EA; border:0.5pt solid #DCD3C0; padding:2pt 5pt; font-size:7.6pt; text-align:right;
                    vertical-align:top; line-height:1.55; }
table.tb tbody tr td:first-child { border-radius:0 4pt 4pt 0; }
table.tb tbody tr td:last-child { border-radius:4pt 0 0 4pt; }
td.ltr, th.ltr { direction:ltr; text-align:left; font-family:'Liberation Serif'; }
td.auto, th.auto { direction:ltr; text-align:left; unicode-bidi:isolate; }
td.mono, th.mono { direction:ltr; text-align:left; font-family:'Liberation Mono'; }

.code { direction:ltr; text-align:left; background:#F3F6FD; border:0.5pt solid #DCD3C0; border-left:2pt solid #0F2E6B;
        border-radius:3pt; padding:3pt 6pt; font-family:'Liberation Mono',monospace; font-size:7pt;
        line-height:1.48; color:#1A2233; }
.ccont { font-size:7.6pt; color:#0F2E6B; font-weight:700; margin:0 0 1.5pt; }
.code .ln { white-space:pre; min-height:11.2pt; }
.code .ln:empty { height:11.2pt; }
.codewrap { display:flex; gap:8pt; align-items:flex-start; }
.codewrap-code { flex:1 1 auto; min-width:0; }
.codewrap .outwrap { flex:0 0 auto; max-width:45%; }
.outwrap { text-align:right; }
.out { display:inline-flex; align-items:flex-start; gap:5pt; background:#F3F6FD; border:0.5pt solid #DCD3C0; border-left:2pt solid #0F2E6B;
       border-radius:3pt; padding:3pt 6pt; }
.out .lbl { flex:0 0 auto; color:#0F2E6B; font-weight:700; font-size:7.6pt; }
.out .olines { flex:1 1 auto; direction:ltr; text-align:left; white-space:pre;
               font-family:'Liberation Mono',monospace; font-size:7pt; line-height:1.48; }

.cards { display:flex; gap:4pt; }
.cards .c { flex:1 1 0; background:#fff; border:0.5pt solid #E2D9C7; border-top:2pt solid #0F2E6B;
            border-radius:3pt; padding:1.6pt 6pt; line-height:1.45; }
.cards .c b { color:#0F2E6B; display:block; font-weight:700; }

.note { background:#FDF4E8; border-right:2.5pt solid #C08A45; border-radius:2pt;
        padding:2.6pt 7pt 3pt; line-height:1.6; }
.note { background:#F2F8F6; border-right:2.5pt solid #2E8B78; }
.note b { color:#2E8B78; }
 .kv { background:#F6FAF8; border-right:2pt solid #2E8B78; padding-right:4pt; }
 .kv .t { background:#EDF7F4; border-color:#B9D8CF; color:#2E8B78; }
 .cards .c { border-top-color:#2E8B78; }
 .definition { background:#EDF7F4; border-right:2.5pt solid #2E8B78; border-radius:2pt; padding:2.6pt 7pt 3pt; }
 .example { background:#F2F6FC; border:0.5pt solid #D8E3F2; border-top:2pt solid #2E8B78; border-radius:3pt; padding:3pt 6pt; }
 .formula,.equation,.math-block,.note.eq { background:#F2F6FC; border:0.7pt solid #B9D8CF; border-right:2.5pt solid #2E8B78; border-radius:3pt; padding:3pt 7pt; direction:ltr; unicode-bidi:plaintext; text-align:center; font-family:'Liberation Serif',serif; font-weight:600; }
.sub { display:inline-block; background:#E7EEFB; color:#0F2E6B; font-weight:700;
       border-radius:7pt; padding:1pt 8pt 1.4pt; }
.subln { text-align:right; }

.pyr { display:flex; flex-direction:column; align-items:center; gap:1.4pt; }
.pyr div { text-align:center; color:#fff; font-weight:700; border-radius:2pt; padding:1.6pt 0 2pt; }

code.ic { font-family:'Liberation Mono',monospace; font-size:7pt; background:#F3F6FD; border:0.5pt solid #DCD3C0; border-radius:2pt;
          padding:0 2pt; direction:ltr; unicode-bidi:isolate; }

.cover { background:#FFFFFF; }
.cv-grey { position:absolute; top:0; left:135pt; width:460pt; height:842pt; background:#E6E7EB; }
.cv-panel { position:absolute; top:0; left:135pt; width:460pt; height:842pt; background:#1D4ED7;
            clip-path:polygon(0 0, 100% 0, 100% 61.08%, 0 71.65%); }
.cv-f1 { position:absolute; left:14.1pt; top:14.4pt; width:431.5pt; height:700pt;
         border:0.6pt solid rgba(255,255,255,.22); border-bottom:none; }
.cv-f2 { position:absolute; left:20.6pt; top:20.6pt; width:418.8pt; height:700pt;
         border:0.6pt solid rgba(255,255,255,.22); border-bottom:none; }
.cv-logo { position:absolute; top:30.7pt; left:20.9pt; width:93pt; }
.cv-inst { position:absolute; top:57.5pt; right:35.6pt; color:#fff; font-family:'Noto Sans Arabic';
           font-weight:700; font-size:15.9pt; line-height:1; white-space:nowrap; }
.cv-year { position:absolute; top:86pt; right:35.4pt; color:rgba(255,255,255,.9);
           font-family:'Noto Sans Arabic'; font-weight:400; font-size:11.1pt; line-height:1; white-space:nowrap; }
.cv-rule1 { position:absolute; top:117.2pt; left:149.1pt; width:431.5pt; height:0.7pt;
            background:rgba(255,255,255,.42); }
.cv-pre { position:absolute; top:266.9pt; right:34.6pt; color:rgba(255,255,255,.92);
          font-family:'Noto Sans Arabic'; font-weight:700; font-size:12pt; line-height:1; white-space:nowrap; }
.cv-code { position:absolute; top:297.8pt; right:36.8pt; color:#fff; font-family:'Liberation Serif';
           font-weight:700; font-size:17.5pt; line-height:1; letter-spacing:0; white-space:nowrap; }
.cv-title { position:absolute; top:338pt; left:135pt; width:460pt; color:#fff; font-family:'Noto Sans Arabic';
            font-weight:900; font-size:46pt; line-height:1.1; text-align:center; }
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
               letter-spacing:0; white-space:nowrap; }
.cv-footsub { position:absolute; top:822pt; left:25pt; width:105pt; text-align:left;
              color:#0C1425; font-family:'Noto Sans Arabic'; font-weight:600; font-size:9.5pt;
              line-height:1.25; white-space:normal; }
.cv-footrule { position:absolute; top:813.5pt; left:40.55pt; width:61.5pt; height:2.8pt;
               background:rgba(29,78,215,.47); }
/* Unified Arabic typography: Sans body, Kufi headings. */
body, .out .lbl { font-family:'Noto Sans Arabic',sans-serif !important; }
.bar, .sub, .cv-title { font-family:'Noto Kufi Arabic',sans-serif !important; }

"""

DECO = """<svg class="deco" width="595" height="842" viewBox="0 0 595 842" xmlns="http://www.w3.org/2000/svg">
<circle cx="46" cy="742" r="132" fill="#F1E4D2" opacity="0.55"/>
<circle cx="572" cy="300" r="118" fill="#F5EDDF" opacity="0.55"/>
</svg>"""

AR = re.compile(r'[\u0600-\u06FF]')
AR_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
def ar_num(n):
    return str(n).translate(AR_DIGITS)

# ---------------------------------------------------------------- blocks
def atoms_of(b):
    if b[0] == "t":
        return len(b[2])
    if b[0] == "b":
        return len(b[1])
    if b[0] == "c":
        return len(b[1]) + (1 if (len(b) > 2 and b[2]) else 0)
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
        a1 = len(b[1]) if a1 is None else a1
        rows = "".join(f'<div class="kv"><span class="t">{bdi(t)}</span>'
                       f'<span class="d">{bdi(d)}</span></div>' for t, d in b[1][a0:a1])
        return f"<div>{rows}</div>"
    if k == "t":
        head, rows = b[1], b[2][a0:a1]
        aligns = b[3] if len(b) > 3 else None
        ths = ""
        for i, h in enumerate(head):
            cls = f' class="{aligns[i]}"' if aligns and aligns[i] else (
                ' class="auto"' if h and not AR.search(h) else "")
            ths += f"<th{cls}>{bdi(h)}</th>"
        trs = ""
        for ri, r in enumerate(rows):
            tds = ""
            for i, c in enumerate(r):
                cls = f' class="{aligns[i]}"' if aligns and aligns[i] else (
                    ' class="auto"' if c and not AR.search(c) else "")
                tds += f"<td{cls}>{bdi(c)}</td>"
            trs += f'<tr data-atom="{a0 + ri}">{tds}</tr>'
        return f'<table class="tb"><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table>'
    if k == "c":
        lines = b[1]
        has_out = len(b) > 2 and bool(b[2])
        nl = len(lines)
        out_html = ""
        if has_out:
            out = esc("\n".join(b[2]))
            out_html = (f'<div class="outwrap" style="margin-top:2pt"><div class="out">'
                        f'<span class="lbl">الناتج:</span>'
                        f'<span class="olines">{out}</span></div></div>')
        if a0 >= nl:
            return out_html
        seg = lines[a0:min(a1, nl)]
        inner = "".join(f'<div class="ln" data-atom="{a0 + i}">{esc(t)}</div>'
                        for i, t in enumerate(seg))
        html_ = f'<div class="code">{inner}</div>'
        if a0 > 0:
            html_ = '<div class="ccont" dir="rtl">(تكملة)</div>' + html_
        if a1 > nl:
            if len(b) > 3 and b[3] and "side" in b[3] and a0 == 0:
                return (f'<div class="codewrap"><div class="codewrap-code">{html_}</div>'
                        f'{out_html}</div>')
            html_ += out_html
        return html_
    if k == "fn":
        return '<div class="fixnote">' + bdi(" ".join(b[1])) + '</div>'
    if k == "o":
        return (f'<div class="outwrap"><div class="out"><span class="lbl">الناتج:</span>'
                f'<span class="olines">{esc(b[1])}</span></div></div>')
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
        colors = ["#0F2E6B", "#2E8B78", "#5DA99A", "#A7D2C7"]
        divs = "".join(
            f'<div style="width:{widths[i]}%;background:{colors[min(i, 3)]}">{bdi(t)}</div>'
            for i, t in enumerate(items))
        return f'<div class="pyr">{divs}</div>'
    raise ValueError(k)

def r_section(sec, cont=False, parts=None, idx=0):
    """parts: list of (block_idx, a0, a1) to render; None = whole section"""
    title = sec["title"] + (" \u200f(تكملة)\u200f" if cont else "")
    if parts is None:
        parts = [(i, 0, atoms_of(b)) for i, b in enumerate(sec["blocks"])]
    blocks = "".join(
        f'<div class="blk" data-blk="{bi}">{r_block(sec["blocks"][bi], a0, a1)}</div>'
        for (bi, a0, a1) in parts)
    return (f'<div class="sec" data-i="{idx}">'
            f'<div class="head"><div class="bar">{bdi(title)}</div>'
            f'<div class="line"></div></div>'
            f'<div class="body">{blocks}</div></div>')

# ---------------------------------------------------------------- pages
def page_html(body, lec_label, page_no, cover=False):
    if cover:
        return f'<div class="page cover">{body}</div>'
    foot = (f'<div class="foot"><span class="fr">LS212 · البرمجة الهيكلية المتقدمة</span>'
            f'<span class="fl">{lec_label} | صفحة {ar_num(page_no)}</span></div>')
    return (f'<div class="page"><div class="band"></div>{DECO}<div class="cardbg"></div><div class="tab"></div>'
            f'<div class="badge"><b>الملخص</b><span>{lec_label}</span></div>'
            f'<div class="header-meta">LS212 · البرمجة الهيكلية المتقدمة</div>'
            f'<div class="content">{body}</div>{foot}</div>')

def cover_html():
    return """
<div class="cv-grey"></div>
<div class="cv-panel">
  <div class="cv-f1"></div>
  <div class="cv-f2"></div>
</div>
<img class="cv-logo" src="file:///downloads/ls212png/institute_logo.png">
<div class="cv-inst">المعهد العالي للحاسبات وإدارة الأعمال بالزرقا - دمياط</div>
<div class="cv-year">الفرقة الثانية - الفصل الدراسي الأول <span dir="ltr" style="unicode-bidi:isolate">(2026 / 2027)</span></div>
<div class="cv-rule1"></div>
<div class="cv-pre">المراجعة النهائية الشاملة في:</div>
<div class="cv-code">LS212</div>
<div class="cv-title">البرمجة الهيكلية<br>المتقدمة</div>
<div class="cv-inc">تشمل هذه المذكرة:</div>
<div class="cv-inc2">شرح مبسط للمنهج بالكامل • أمثلة وتطبيقات عملية</div>
<div class="cv-rule2"></div>
<div class="cv-sec">شعبة / قسم: نظم المعلومات الإدارية | الفرقة: الثانية (الفصل الدراسي الأول)</div>
<div class="cv-name">إعداد وتنسيق: الطالب / ياسين عماد محمد رأفت</div>
<div class="cv-footcode">LS212</div>
<div class="cv-footsub">البرمجة الهيكلية المتقدمة</div>
<div class="cv-footrule"></div>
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
      } else if (b.querySelector('.kv')) {
        blk.kind = 'kv';
        b.querySelectorAll('.kv').forEach(function(r){
          blk.atoms.push(r.getBoundingClientRect().height);
        });
      } else if (b.querySelector('ul.b')) {
        blk.kind = 'b';
        b.querySelectorAll('ul.b li').forEach(function(li){
          blk.atoms.push(li.getBoundingClientRect().height);
        });
      } else if (b.querySelector('.code')) {
        blk.kind = 'c';
        b.querySelectorAll('.code .ln').forEach(function(ln){
          blk.atoms.push(ln.getBoundingClientRect().height);
        });
        var o = b.querySelector('.out');
        if (o) { blk.atoms.push(o.getBoundingClientRect().height + 2); }
        var cd = b.querySelector('.code');
        blk.thead = cd ? 7 : 0;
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
    for sec in raw:
        blocks = []
        for b in sec["blocks"]:
            atoms = [a * PX2PT for a in b["atoms"]]
            head = b["thead"] * PX2PT
            h = b["h"] * PX2PT
            if b["kind"] == "t" and atoms:
                sp = (h - head - sum(atoms)) / (len(atoms) + 1)
                sp = max(sp, 0.0)
            elif b["kind"] == "c":
                sp = 0.0
            elif b["kind"] == "b" and len(atoms) > 1:
                sp = (h - sum(atoms)) / (len(atoms) - 1)
                sp = max(sp, 0.0)
            else:
                sp = 0.0
            blocks.append({"kind": b["kind"], "h": h, "atoms": atoms,
                           "head": head, "sp": sp})
        out.append({"head": sec["head"] * PX2PT, "blocks": blocks})
    return out

# ---------------------------------------------------------------- paginate
def block_height(b, a0, a1):
    k = a1 - a0
    if k <= 0:
        return 0.0
    if b["kind"] == "t":
        return b["head"] + sum(b["atoms"][a0:a1]) + b["sp"] * (k + 1)
    if b["kind"] == "b":
        return sum(b["atoms"][a0:a1]) + b["sp"] * (k - 1)
    if b["kind"] == "c":
        if b.get("side") and a0 == 0 and a1 >= len(b["atoms"]) and len(b["atoms"]) > 1:
            return max(7.0 + sum(b["atoms"][:-1]), b["atoms"][-1])
        return 7.0 + sum(b["atoms"][a0:a1])
    return b["h"]

def paginate(sections, meas):
    global SECTIONS_KIND
    SECTIONS_KIND = [[b[0] for b in sec["blocks"]] for sec in sections]
    for sec, m in zip(sections, meas):
        for bi, mb in enumerate(m["blocks"]):
            sb = sec["blocks"][bi]
            mb["flags"] = (sb[3] or "") if len(sb) > 3 else ""
            mb["keep"] = "keep" in mb["flags"]
            mb["side"] = "side" in mb["flags"]
    CODE_SPLITS = {}
    for _si, _sec in enumerate(sections):
        for _bi, _sb in enumerate(_sec["blocks"]):
            if _sb[0] != "c":
                continue
            _ls = [str(x) for x in _sb[1]]
            _v = []
            for _i in range(1, len(_ls)):
                _a = _ls[_i].strip(); _p = _ls[_i-1].strip()
                _start_ok = _a != "" and not _a.startswith(("}", ")")) and not _a.startswith("return") and not _a.startswith("else")
                _end_ok = _p == "" or _p.endswith((";", "{", "}")) or _p.startswith("//")
                if _start_ok and _end_ok and _i >= 2 and len(_ls) - _i >= 2:
                    _v.append(_i)
            CODE_SPLITS[(_si, _bi)] = _v
    pages, cur, used = [], [], 0.0

    def flush():
        nonlocal cur, used
        if cur:
            pages.append(cur)
        cur, used = [], 0.0

    for si, (sec, m) in enumerate(zip(sections, meas)):
        head = m["head"]
        blocks = m["blocks"]
        _page_had = bool(cur)
        bi, a0 = 0, 0
        cont = False
        while bi < len(blocks):
            avail = CONTENT_H - used - head - 3.5
            # try to place as many atoms as possible
            placed = []
            b = blocks[bi]
            while bi < len(blocks):
                b = blocks[bi]
                n = len(b["atoms"])
                if a0 == 0:
                    # first atom must fit with head already accounted
                    if block_height(b, 0, 1) + (SEC_GAP if not placed else GAP_BLK) > avail:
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
                if k < (n - a0) and b.get("keep"):
                    k = 0
                if k < (n - a0) and b["kind"] == "t" and n <= 6:
                    k = 0
                if not placed and a0 == 0 and k < n:
                    if block_height(b, 0, k) < 80.0:
                        k = 0
                if k == 0:
                    break
                # avoid ugly remainders
                tot = n - a0
                if k < tot:
                    if b["kind"] == "c":
                        _all = CODE_SPLITS.get((si, bi), [])
                        _valid = [v for v in _all if a0 < v <= a0 + k]
                        if not _valid:
                            k = 0
                            break
                        _ls2 = [str(x) for x in sections[si]["blocks"][bi][1]]
                        _blank = [v for v in _valid if _ls2[v-1].strip() == ""]
                        k = (max(_blank) if _blank else max(_valid)) - a0
                    elif tot >= 4 and (tot - k) < 2:
                        k = tot - 2
                    elif tot >= 4 and k < 2:
                        k = 0
                    if k <= 0:
                        break
                placed.append((bi, a0, a0 + k))
                avail -= block_height(b, a0, a0 + k) + (GAP_BLK if len(placed) > 1 else 0)
                if a0 + k < n:
                    a0 = a0 + k
                    break
                bi += 1
                a0 = 0
            if _page_had and placed:
                _ph = sum(block_height(blocks[_b], _x, _y) for (_b, _x, _y) in placed) + GAP_BLK * max(0, len(placed) - 1)
                if _ph < 60.0 and (bi < len(blocks) or a0 > 0):
                    placed = []
            # never leave a bare sub-label at the bottom of a page
            if placed and SECTIONS_KIND[si][placed[-1][0]] == "sub":
                if bi < len(blocks) or a0 > 0:
                    bi, a0 = placed[-1][0], 0
                    placed.pop()
                    if not placed:
                        flush()
                        continue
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

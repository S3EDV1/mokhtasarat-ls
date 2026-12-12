# -*- coding: utf-8 -*-
"""Page shell + block builders for the LS214 notebook."""

MARKS = ('<svg class="marks" width="128" height="26" viewBox="0 0 128 26">'
         '<path d="M6 18 L30 8" style="stroke:var(--accent)" stroke-width="2.6" stroke-linecap="round"/>'
         '<path d="M14 24 L32 17" style="stroke:var(--accent)" stroke-width="2.4" stroke-linecap="round"/>'
         '<path d="M44 9 l3 6 6 1 -5 4 1 6 -5 -3 -5 3 1 -6 -5 -4 6 -1z" style="fill:var(--accent)"/>'
         '<circle cx="72" cy="15" r="4.6" fill="none" style="stroke:var(--acc2)" stroke-width="2.2"/>'
         '<path d="M86 20 L106 6" style="stroke:var(--acc2)" stroke-width="2.4" stroke-linecap="round"/>'
         '<circle cx="116" cy="18" r="3" style="fill:var(--accent)"/></svg>')

ORN = '<div class="orn">' + ('<span>الملخص</span><i></i>' * 9) + '</div>'


def page(body, foot_r, foot_l, tab_a="الملخص", tab_b="", gap=11):
    return (
        '<div class="sheet"><div class="pg">'
        '<div class="hband"></div>'
        '<div class="edge"></div>'
        '<div class="blob1"></div><div class="blob2"></div><div class="blob3"></div>'
        + ORN +
        f'<div class="mk"><div class="a">{tab_a}</div><div class="b">{tab_b}</div></div>'
        f'<div class="header-meta">LS214 · {foot_r.split("•")[-1].strip()}</div>'
        f'<div class="in" id="fitw"><div id="fit" style="row-gap:{gap:.2f}px">{body}</div></div>'
        f'<div class="foot"><div class="r">{foot_r}</div><div class="l">{foot_l}</div></div>'
        '</div></div>'
    )


def doc(pages, title):
    from pathlib import Path
    import sys
    root = Path(__file__).resolve().parent
    sys.path.insert(0, str(root))
    from toc_shared import CSS as TOC_CSS
    css = (root / 'styles.css').read_text(encoding='utf-8') + chr(10) + TOC_CSS
    th = (root / 'theme.css').read_text(encoding='utf-8')
    tpl = (root / 'template.html').read_text(encoding='utf-8')
    return (tpl.replace('{{TITLE}}', title)
               .replace('{{CSS}}', css + '\n' + th)
               .replace('{{BODY}}', '\n'.join(pages)))


# ---------------------------------------------------------------- blocks
def h1(t):
    return f'<div class="h1"><div class="bar"><span>{t}</span></div></div><div class="hair"></div>'


def h2(t, gr=False):
    cls = 'h2 gr' if gr else 'h2'
    return f'<div class="{cls}"><div class="bar"><span>{t}</span></div><div class="l"></div></div>'


def lead(t):
    return f'<div class="lead">{t}</div>'


def rules(items):
    out = ''.join(f'<div class="rule"><span class="ar">◂</span><span>{i}</span></div>' for i in items)
    return f'<div class="rules">{out}</div>'


AR = '٠١٢٣٤٥٦٧٨٩'


def ltr(t):
    """Isolate a numeric/LTR fragment so bidi does not reorder it."""
    return f'<span dir="ltr" style="unicode-bidi:isolate">{t}</span>'


def arnum(n):
    return ''.join(AR[int(c)] for c in str(n))


def numlist(items, start=1):
    out = ''
    for n, i in enumerate(items, start):
        out += (f'<div class="rule"><span class="ar" style="min-width:26px">{arnum(n)}.</span>'
                f'<span>{i}</span></div>')
    return f'<div class="rules">{out}</div>'


def box(t, lb=''):
    kind = 'definition' if 'تعريف' in lb else ('example' if 'مثال' in lb else '')
    lab = f'<span class="lb">{lb} </span>' if lb else ''
    return f'<div class="box {kind}">{lab}{t}</div>'


def definition(t):
    return box(t, 'التعريف')


def example(t):
    return box(t, 'مثال')


def equation(t):
    return f'<div class="formula" dir="ltr">{t}</div>'


def dash(t):
    return f'<div class="dash note">{t}</div>'


def toc_page(entries, num, course='', badge=None):
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from toc_shared import render_page
    lec = [(i + 1, sub or name, pg) for i, (name, sub, pg) in enumerate(e for e in entries if e[0].startswith('محاضرة'))]
    sec = [(i + 1, sub or name, pg) for i, (name, sub, pg) in enumerate(e for e in entries if e[0].startswith('سكشن'))]
    groups = [('المحاضرات', lec), ('السكاشن', sec)]
    # grow the cards so the index page does not end in a blank band
    n = len(lec) + len(sec)
    ch = min(76, max(58, int((1606 - 231 - max(0, n - 2) * 7) / max(n, 1))))
    return render_page(groups, badge or course, 'فهرس المحتويات', page_number=num, card_height=ch)


def table(head, rows, kcol='', w='206px'):
    """head: list of column headers (besides the key col); rows: list of (key, [cells])."""
    head = list(head)
    if head and kcol and head[0] == kcol:   # guard: key column must not be repeated
        head = head[1:]
    out = ''
    if head:
        cells = ''.join(f'<span>{c}</span>' for c in [kcol] + list(head))
        n = len(head) + 1
        out += (f'<div class="rt head"><div class="v" style="display:grid;'
                f'grid-template-columns:{w} repeat({n-1},1fr)">{cells}</div></div>')
    for row in rows:
        k, cells = row[0], list(row[1:])
        c = ''.join(f'<span>{x}</span>' for x in cells)
        out += (f'<div class="r"><div class="k"><i></i>{k}</div>'
                f'<div class="v" style="grid-template-columns:repeat({len(cells)},1fr)">{c}</div></div>')
    return f'<div class="rt">{out}</div>'


def pills(items, sep='←'):
    parts = []
    for n, i in enumerate(items):
        if n:
            parts.append(f'<span class="a">{sep}</span>')
        parts.append(f'<span class="p">{i}</span>')
    return f'<div class="pills">{"".join(parts)}</div>'


def cards(items, cols=3):
    """items: list of (title, text)."""
    out = ''
    for t, x in items:
        out += (f'<div style="background:var(--card);border-radius:12px;padding:8px 12px">'
                f'<b style="font-family:\'Noto Sans Arabic\';font-weight:800;font-size:14.1px;'
                f'color:var(--deep2)">{t}</b>'
                f'<div style="font-size:14.1px;line-height:1.5;margin-top:2px">{x}</div></div>')
    return f'<div style="display:grid;grid-template-columns:repeat({cols},1fr);gap:8px">{out}</div>'


def table_split(head, rows, kcol='', w='206px', per=5):
    """Split a long table into chunks that each fit comfortably on a page."""
    out = []
    for i in range(0, len(rows), per):
        out.append(('table', table(head, rows[i:i + per], kcol=kcol, w=w)))
    return out


def rules_split(items, per=7):
    return [('rules', rules(items[i:i + per])) for i in range(0, len(items), per)]

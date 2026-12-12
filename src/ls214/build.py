# -*- coding: utf-8 -*-
"""Measure -> pack -> render -> print for the LS214 notebook (fixed 7pt body)."""
import json, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shell import doc, page, h1, h2, lead, rules, numlist, box, dash, table, pills, cards, toc_page

CHROME = '/usr/bin/google-chrome'
CAP_H = 1439          # inner height of .in  (1697 - 118 top - 140 bottom)
GAP = 13              # #fit row-gap
CONTENT_W = 1008      # 1200 - 96*2
KEEP = ('h1', 'h2')   # blocks that must not end a page
LAST = {}             # pages + per-page part labels from the latest build()

MEASURE_JS = """
<script>
window.addEventListener('load',function(){setTimeout(function(){
 var out=[];document.querySelectorAll('#fit>.blk').forEach(function(e){
   out.push(Math.ceil(e.getBoundingClientRect().height));});
 var ovf=[];document.querySelectorAll('#fit .blk *').forEach(function(e){
   if(e.scrollWidth>e.clientWidth+2){ovf.push((e.className||'')+':'+e.scrollWidth+'/'+e.clientWidth);}});
 document.title=JSON.stringify({h:out,ovf:ovf.slice(0,8)});
},1200);});
</script>
"""


def _children(html, cls):
    """Return balanced top-level children of the given class (list of html strings)."""
    out = []
    tok = '<div class="' + cls + '"'
    pos = 0
    while True:
        k = html.find(tok, pos)
        if k < 0:
            break
        depth, p = 0, k
        while p < len(html):
            if html.startswith('<div', p):
                depth += 1
                p = html.find('>', p) + 1
            elif html.startswith('</div>', p):
                depth -= 1
                p += 6
                if depth == 0:
                    break
            else:
                p += 1
        out.append(html[k:p])
        pos = p
    return out


def split_blocks(blocks, max_rows=4, max_rules=4):
    """Break long tables / rule lists into page-friendly chunks so packing fills pages."""
    out = []
    for kind, html in blocks:
        if kind == 'rules':
            kids = _children(html, 'rule')
            if len(kids) > max_rules:
                for i in range(0, len(kids), max_rules):
                    out.append(('rules', '<div class="rules">' + ''.join(kids[i:i + max_rules]) + '</div>'))
                continue
        if kind == 'table':
            kids = _children(html, 'r')
            if len(kids) > max_rows:
                heads = _children(html, 'rt head')
                head = heads[0] if heads else ''
                for i in range(0, len(kids), max_rows):
                    out.append(('table', '<div class="rt">' + head + ''.join(kids[i:i + max_rows]) + '</div>'))
                continue
        out.append((kind, html))
    return out


def _wrap(blocks):
    out = []
    for k, html in blocks:
        out.append(f'<div class="blk" data-k="{k}">{html}</div>')
    return out


def measure(blocks, tag='m'):
    css = open('/downloads/kit214/styles.css', encoding='utf-8').read()
    th = open('/downloads/kit214/theme.css', encoding='utf-8').read()
    body = ''.join(_wrap(blocks))
    html = ('<!DOCTYPE html><html dir="rtl" lang="ar"><head><meta charset="utf-8">'
            '<style>' + css + th + '</style></head><body>'
            '<div class="pg"><div class="in" id="fitw"><div id="fit">' + body +
            '</div></div></div>' + MEASURE_JS + '</body></html>')
    p = f'/tmp/{tag}.html'
    open(p, 'w', encoding='utf-8').write(html)
    r = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-sandbox',
                        '--virtual-time-budget=9000', '--window-size=1200,1697',
                        '--dump-dom', 'file://' + p], capture_output=True, text=True, timeout=180)
    m = re.search(r'<title>(.*?)</title>', r.stdout, re.S)
    if not m:
        raise RuntimeError('measure failed: ' + r.stdout[-300:])
    d = json.loads(m.group(1).replace('&quot;', '"'))
    return d['h'], d['ovf']


def pack(blocks, heights):
    pages, cur, used = [], [], 0
    for i, (b, h) in enumerate(zip(blocks, heights)):
        add = h + (GAP if cur else 0)
        if cur and used + add > CAP_H:
            # a section bar needs at least two blocks under it on the same page
            k = None
            for idx in range(len(cur) - 1, -1, -1):
                if blocks[cur[idx]][0] in KEEP:
                    k = idx
                    break
            if k is not None and k > 0 and (len(cur) - 1 - k) < 2:
                moved = cur[k:]
                pages.append(cur[:k])
                cur = moved
                used = sum(heights[j] for j in cur) + GAP * max(0, len(cur) - 1)
                add = h + (GAP if cur else 0)
            else:
                pages.append(cur)
                cur, used = [], 0
                add = h
        cur.append(i)
        used += add
    if cur:
        pages.append(cur)
    return pages


def fill_pct(page_blocks, heights):
    tot = sum(heights[i] for i in page_blocks) + GAP * max(0, len(page_blocks) - 1)
    return round(tot / CAP_H * 100, 1)


def build(blocks, out_pdf, title, course, lectures, cover_html=None, verbose=True, do_split=True,
          toc=None, render=True, extra_offset=0):
    if do_split:
        expanded, lab = [], []
        for i, b in enumerate(blocks):
            for nb in split_blocks([b]):
                expanded.append(nb); lab.append(lectures[i])
        blocks = expanded
        lectures = {i: lab[i] for i in range(len(blocks))}
    heights, ovf = measure(blocks)
    if ovf:
        print('OVERFLOW RISK:', ovf)
    pages = pack(blocks, heights)
    # orphan guard: never end a page with a section bar that has < 2 blocks under it
    for _n in range(len(pages) - 1):
        _p = pages[_n]
        _k = None
        for _idx in range(len(_p) - 1, -1, -1):
            if blocks[_p[_idx]][0] in KEEP:
                _k = _idx
                break
        if _k is not None and (len(_p) - 1 - _k) < 2:
            _moved = _p[_k:]
            pages[_n] = _p[:_k]
            pages[_n + 1] = _moved + pages[_n + 1]
    pages = [p for p in pages if p]
    fills = [fill_pct(p, heights) for p in pages]
    # page label: a part that starts on the page takes the page when it fills a
    # real share of it (>=30%); otherwise the part that fills most of the page wins.
    plabels = []
    for p in pages:
        w, order = {}, []
        for i in p:
            L = lectures.get(i, '')
            if L not in w:
                w[L] = 0.0; order.append(L)
            w[L] += heights[i]
        used = sum(w.values()) or 1.0
        if len(order) > 1 and w[order[-1]] >= 0.30 * used:
            best = order[-1]
        else:
            best = order[0]
            for L in order:
                if w[L] > w[best]:
                    best = L
        plabels.append(best)
    firsts = {}
    for n, p in enumerate(pages):
        for i in p:
            firsts.setdefault(lectures.get(i, ''), n)
    LAST['pages'], LAST['plabels'], LAST['firsts'] = pages, plabels, firsts
    sheets = []
    if cover_html:
        sheets.append(cover_html)
    off = len(sheets) + extra_offset
    if toc:
        sheets.append(toc_page(toc, off + 1, course))
        off = len(sheets) + extra_offset
    for n, p in enumerate(pages):
        if len(p) > 1 and blocks[p[-1]][0] in KEEP:
            print('WARN orphan bar at end of page', n + 2, blocks[p[-1]][0])
        lec = plabels[n]
        # merge table chunks of the same origin that landed on this page
        parts = []
        for i in p:
            k, h = blocks[i]
            if parts and k == 'table' and parts[-1][0] == 'table':
                prev = parts[-1][1]
                kids = _children(h, 'r')
                add = ''.join(kids)
                parts[-1] = ('table', prev.replace('</div></div></div>', '</div></div>') if False else prev)
                # rebuild: keep first head, append rows before the final closing </div>
                idx = prev.rfind('</div>')
                parts[-1] = ('table', prev[:idx] + add + '</div>')
            else:
                parts.append((k, h))
        used = sum(heights[i] for i in p) + GAP * max(0, len(p) - 1)
        left = max(0.0, CAP_H - used)
        ngap = max(1, len(parts) - 1)
        gap = min(GAP + left / ngap, 34)
        body = ''.join(h for k, h in parts)
        page_label = f'{lec} | صفحة <b>{str(n+1+off).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))}</b>'
        sheets.append(page(body, course, page_label, 'الملخص', lec, gap=gap))
    html = doc(sheets, title)
    open('/downloads/kit214/ls214.html', 'w', encoding='utf-8').write(html)
    if not render:
        return pages, fills
    subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-sandbox',
                    '--no-pdf-header-footer', '--virtual-time-budget=12000',
                    '--run-all-compositor-stages-before-draw',
                    '--print-to-pdf=' + out_pdf, 'file:///downloads/kit214/ls214.html'],
                   check=True, capture_output=True, timeout=300)
    if verbose:
        for n, f in enumerate(fills):
            print(f'page {n+1+off:3d} fill {f:5.1f}%  blocks {len(pages[n]):3d}  {lectures.get(pages[n][0],"")}')
        print('TOTAL pages (with cover):', len(sheets))
    return pages, fills

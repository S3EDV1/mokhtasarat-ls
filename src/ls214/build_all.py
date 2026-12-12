# -*- coding: utf-8 -*-
import sys, json, re, os, subprocess
sys.path.insert(0, '/downloads/kit214')
import build, cover
import c1, c2, c3, c4, c6, c7, c8
import secA, secB, secC, secD, secE

PARTS = [
    ('محاضرة ١', c1.BLOCKS),
    ('محاضرة ٢', c2.BLOCKS),
    ('محاضرة ٣', c3.BLOCKS),
    ('محاضرة ٤', c4.BLOCKS),
    ('محاضرة ٥', c6.BLOCKS),
    ('محاضرة ٦', c7.BLOCKS),
    ('محاضرة ٧', c8.BLOCKS),
    ('سكشن ١', secA.S1),
    ('سكشن ٢', secA.S2),
    ('سكشن ٣', secB.S3),
    ('سكشن ٤', secB.S4),
    ('سكشن ٥', secC.S5),
    ('سكشن ٦', secD.S6),
    ('سكشن ٧', secD.S7),
    ('سكشن ٨', secE.S8),
    ('سكشن ٩', secE.S9),
]

blocks, labels = [], []
for name, bs in PARTS:
    for b in bs:
        blocks.append(b)
        labels.append(name)

COURSE = 'LS214 • إدارة الإنتاج (I)'


def _run(toc=None, render=True, extra_offset=0):
    return build.build(
        blocks, '/downloads/kit214/ls214.pdf', 'LS214 - إدارة الإنتاج', COURSE,
        {i: labels[i] for i in range(len(blocks))},
        cover_html=cover.cover(code='LS214', title='إدارة الإنتاج', sub='إدارة الإنتاج (1)'),
        toc=toc, render=render, extra_offset=extra_offset)


def _standalone_index(entries):
    """Print the index page on its own, then splice it in after the cover.

    Kept separate because Chrome fragments a fixed-height, transformed page
    block and drops its tail when other sheets follow it in the same document.
    """
    import pymupdf
    from shell import toc_page
    html = open('/downloads/kit214/ls214.html', encoding='utf-8').read()
    head = html[:html.index('<body>') + 6]
    open('/downloads/kit214/toc_page.html', 'w', encoding='utf-8').write(
        head + toc_page(entries, 2, COURSE) + '</body></html>')
    subprocess.run([build.CHROME, '--headless=new', '--disable-gpu', '--no-sandbox',
                    '--no-pdf-header-footer', '--virtual-time-budget=12000',
                    '--run-all-compositor-stages-before-draw',
                    '--print-to-pdf=/downloads/kit214/toc_page.pdf',
                    'file:///downloads/kit214/toc_page.html'],
                   check=True, capture_output=True, timeout=300)
    doc = pymupdf.open('/downloads/kit214/ls214.pdf')
    doc.insert_pdf(pymupdf.open('/downloads/kit214/toc_page.pdf'), start_at=1)
    doc.save('/downloads/kit214/ls214_final.pdf')
    doc.close()
    os.replace('/downloads/kit214/ls214_final.pdf', '/downloads/kit214/ls214.pdf')


if __name__ == '__main__':
    p1, _ = _run(toc=None, render=False)
    first = {L: n + 3 for L, n in build.LAST['firsts'].items()}
    subs = {}
    for name, bs in PARTS:
        for k, h in bs:
            if k == 'h1':
                m = re.search(r'<span>(.*?)</span>', h, re.S)
                if m:
                    t = re.sub('<[^>]+>', '', m.group(1)).strip()
                    t = re.sub(r'^(المحاضرة|محاضرة|السكشن|سكشن)\s*[٠-٩\d]+\s*[:：]\s*', '', t)
                    subs[name] = t
                break
    entries = [(name, subs.get(name, ''), first[name]) for name, _ in PARTS if name in first]
    print('TOC:', entries)
    pages, fills = _run(toc=None, extra_offset=1)
    _standalone_index(entries)
    print('final pages:', len(__import__('pymupdf').open('/downloads/kit214/ls214.pdf')))
    json.dump({'fills': fills, 'blocks': len(blocks)}, open('/downloads/kit214/fills.json', 'w'))

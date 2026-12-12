# -*- coding: utf-8 -*-
import sys, json, re
sys.path.insert(0, '/downloads/kit')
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

def _run(toc=None, render=True):
    return build.build(
        blocks, '/downloads/kit/ls214.pdf', 'LS214 - إدارة الإنتاج',
        'LS214 • إدارة الإنتاج (I)', {i: labels[i] for i in range(len(blocks))},
        cover_html=cover.cover(code='LS214', title='إدارة الإنتاج', sub='إدارة الإنتاج (1)'),
        toc=toc, render=render)


if __name__ == '__main__':
    p1, _ = _run(toc=None, render=False)
    first = {}
    for n, L in enumerate(build.LAST['plabels']):
        first.setdefault(L, n + 3)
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
    pages, fills = _run(toc=entries)
    json.dump({'fills': fills, 'blocks': len(blocks)}, open('/downloads/kit/fills.json', 'w'))

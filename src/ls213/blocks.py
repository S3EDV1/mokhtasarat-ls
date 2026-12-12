import fitz
import sys

d = fitz.open(sys.argv[1])
pno = int(sys.argv[2]) - 1
p = d[pno]
H = p.rect.height
items = []
for b in p.get_text('blocks'):
    if not b[4].strip():
        continue
    items.append((round(b[1], 1), round(b[3], 1), b[4].strip().replace('\n', ' ')[:50]))
items.sort()
prev = None
for y0, y1, t in items:
    gap = '' if prev is None else '  gap=%.1f' % (y0 - prev)
    print('y %6.1f-%6.1f%s  %s' % (y0, y1, gap, t))
    prev = y1

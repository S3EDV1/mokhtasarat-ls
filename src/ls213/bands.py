import sys
import numpy as np
from PIL import Image

path = sys.argv[1]
im = np.array(Image.open(path).convert('RGB')).astype(int)
H, W, _ = im.shape
sx = 1200 / W
sy = 1697 / H
white = (im.min(axis=2) > 200)
dark = (im.max(axis=2) < 110)


def bands(mask, y0, y1, x0, x1, minpx=6):
    sub = mask[int(y0 / sy):int(y1 / sy), int(x0 / sx):int(x1 / sx)]
    rows = sub.sum(axis=1)
    out = []
    cur = None
    for i, v in enumerate(rows):
        if v > minpx:
            cur = [i, i] if cur is None else [cur[0], i]
        else:
            if cur:
                out.append(cur)
                cur = None
    if cur:
        out.append(cur)
    res = []
    for a, b in out:
        seg = sub[a:b + 1]
        cols = np.where(seg.any(axis=0))[0]
        res.append((round((int(y0 / sy) + a) * sy), round((int(y0 / sy) + b) * sy),
                    round((int(x0 / sx) + cols.min()) * sx), round((int(x0 / sx) + cols.max()) * sx)))
    return res


print('BLUE:')
for r in bands(white, 60, 1000, 280, 1195):
    print('  y%d-%d x%d-%d w=%d h=%d' % (r[0], r[1], r[2], r[3], r[3] - r[2], r[1] - r[0]))
print('GREY:')
for r in bands(dark, 1300, 1690, 280, 1195):
    print('  y%d-%d x%d-%d w=%d h=%d' % (r[0], r[1], r[2], r[3], r[3] - r[2], r[1] - r[0]))

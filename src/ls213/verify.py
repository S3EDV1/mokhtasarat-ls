import sys
import fitz


def report(pdf, verbose=True):
    d = fitz.open(pdf)
    print('pages', d.page_count)
    rows = []
    for i, p in enumerate(d):
        H = p.rect.height
        W = p.rect.width
        blocks = [b for b in p.get_text('blocks') if b[4].strip()]
        if not blocks:
            rows.append((i + 1, 0, 0, 0, 'EMPTY'))
            continue
        # ignore footer band text (bottom ~ 7%) for the content box
        content = [b for b in blocks if b[1] < H * 0.925]
        foot = [b for b in blocks if b[1] >= H * 0.925]
        y0 = min(b[1] for b in content) if content else 0
        y1 = max(b[3] for b in content) if content else 0
        # content area: top 8.4% .. 92.5%
        top = H * (55/842.0)
        bot = H * (805/842.0)
        fill = (y1 - top) / (bot - top) if y1 > top else 0
        flag = ''
        if y1 > bot + 2:
            flag += 'OVERFLOW '
        if fill < 0.80:
            flag += 'SHORT '
        rows.append((i + 1, round(fill * 100), round(y0), round(y1), flag))
    if verbose:
        for r in rows:
            print('p%-3d fill=%3d%%  y=%d..%d  %s' % r)
    return rows


if __name__ == '__main__':
    report(sys.argv[1])

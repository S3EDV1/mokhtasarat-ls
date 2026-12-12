import re, subprocess, glob, os
from PIL import Image

PDF = "/tmp/b216/LS216.pdf"
# ---- margins from text bboxes ----
xml = subprocess.run(["pdftotext", "-bbox", PDF, "-"], capture_output=True, text=True).stdout
pages = re.findall(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', xml, re.S)
print("page  width  left  right  (pt, text ink only)")
for i, (w, h, body) in enumerate(pages, 1):
    xs = [float(m) for m in re.findall(r'xMin="([\d.]+)"', body)]
    xe = [float(m) for m in re.findall(r'xMax="([\d.]+)"', body)]
    if not xs:
        print(f"{i:>3}  no text"); continue
    W = float(w)
    print(f"{i:>3}  {W:.1f}  {min(xs):5.1f}  {W-max(xe):5.1f}")

# ---- emptiness: lowest ink row in content box, blobs excluded ----
for f in glob.glob("/tmp/emp-*.png"):
    os.remove(f)
subprocess.run(["pdftoppm", "-r", "100", "-png", PDF, "/tmp/emp"], check=True)
files = sorted(glob.glob("/tmp/emp-*.png"))
res = []
for i, f in enumerate(files, 1):
    im = Image.open(f).convert("L")
    px = im.load()
    W, H = im.size
    lowest = 0
    for y in range(H - 1, -1, -1):
        hit = False
        for x in range(60, min(772, W)):
            if px[x, y] < 200:
                hit = True; break
        if hit:
            lowest = y; break
    pct = (1124 - lowest) / 1039 * 100
    res.append(f"{i:02d}:{pct:.0f}%")
print(" ".join(res))

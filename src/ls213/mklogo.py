from PIL import Image, ImageDraw
import numpy as np

im = Image.open('/downloads/build/logo.png').convert('RGBA')
w, h = im.size
# crop to the emblem's outer ring
c = im.crop((int(w * 0.075), int(h * 0.075), int(w * 0.925), int(h * 0.925)))
W, H = c.size
mask = Image.new('L', (W * 4, H * 4), 0)
d = ImageDraw.Draw(mask)
d.ellipse((6, 6, W * 4 - 6, H * 4 - 6), fill=255)
mask = mask.resize((W, H), Image.LANCZOS)
a = np.array(c)
a[:, :, 3] = np.minimum(a[:, :, 3], np.array(mask))
Image.fromarray(a, 'RGBA').save('/downloads/build/logo_c.png')
print('logo_c', Image.open('/downloads/build/logo_c.png').size)

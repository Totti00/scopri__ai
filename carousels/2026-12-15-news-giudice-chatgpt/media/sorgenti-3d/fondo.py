import sys
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGBA')
W, H = 1080, 900
y, x = np.mgrid[0:H, 0:W]
# fondo nero con un alone blu (#2340FF) dietro la testa
d = np.sqrt(((x - 520) / 520) ** 2 + ((y - 330) / 420) ** 2)
g = np.clip(1 - d, 0, 1) ** 1.6 * 0.55
bg = np.stack([35 * g, 64 * g, 255 * g], -1)
base = Image.fromarray(bg.astype(np.uint8), 'RGB').convert('RGBA')
im = im.convert('RGBa').resize((W, H), Image.LANCZOS).convert('RGBA') if im.size != (W, H) else im
base.alpha_composite(im)
base.convert('RGB').save(out, quality=95)

#!/usr/bin/env python3
"""Contact sheet of a frames folder: python3 -I contact.py <framesDir> <out.jpg> [--every 15] [--fps 30] [--sub 1] [--cols 6]"""
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
a = sys.argv[1:]; d, out = a[0], a[1]
def opt(k, v):
    return type(v)(a[a.index('--' + k) + 1]) if '--' + k in a else v
every, fps, sub, cols = opt('every', 15), opt('fps', 30), opt('sub', 1), opt('cols', 6)
files = sorted(glob.glob(os.path.join(d, 'f_*.png')))
pick = [f for f in files if int(os.path.basename(f)[2:7]) % (every * sub) == 0] or files[::max(1, len(files)//24)]
tw, th = 270, 480; rows = (len(pick) + cols - 1) // cols
sheet = Image.new('RGB', (cols * (tw + 8) + 8, rows * (th + 30) + 8), (40, 40, 44)); dr = ImageDraw.Draw(sheet)
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18)
except Exception: font = ImageFont.load_default()
for k, f in enumerate(pick):
    im = Image.open(f).convert('RGB').resize((tw, th), Image.LANCZOS)
    x, y = 8 + (k % cols) * (tw + 8), 8 + (k // cols) * (th + 30)
    sheet.paste(im, (x, y)); idx = int(os.path.basename(f)[2:7])
    dr.text((x + 4, y + th + 4), f't={idx / (fps * sub):.2f}s  #{idx}', fill=(230, 230, 235), font=font)
sheet.save(out, quality=88); print(out, len(pick), 'frames')

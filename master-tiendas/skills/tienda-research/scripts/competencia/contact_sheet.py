# -*- coding: utf-8 -*-
"""Hoja de contacto: grilla de miniaturas con indice numerico."""
import sys, os, glob
from PIL import Image, ImageDraw

src, dst = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 5
cell = 300

files = []
for ext in ('*.jpg', '*.png', '*.webp'):
    files += glob.glob(os.path.join(src, ext))
files = sorted(files)

rows = (len(files) + cols - 1) // cols
sheet = Image.new('RGB', (cols * cell, rows * (cell + 20)), 'white')
dr = ImageDraw.Draw(sheet)

for i, f in enumerate(files):
    im = Image.open(f).convert('RGB')
    im.thumbnail((cell - 8, cell - 8))
    x = (i % cols) * cell + (cell - im.size[0]) // 2
    y = (i // cols) * (cell + 20) + 20
    sheet.paste(im, (x, y))
    dr.text(((i % cols) * cell + 4, (i // cols) * (cell + 20) + 4),
            '%d %s' % (i + 1, os.path.basename(f)[:34]), fill='black')

sheet.save(dst, quality=85)
print('OK', dst, sheet.size, len(files), 'imagenes')
for i, f in enumerate(files, 1):
    print(i, os.path.basename(f))

# -*- coding: utf-8 -*-
"""Hoja de revisión de clips de Grok: 4 cuadros por clip (0,5 · 2 · 3,5 · fin-0,6 s), 6 clips por hoja.
Uso desde la carpeta del batch: python ../_comun/hoja_clips.py [carpeta=tomas] → ../_rev/<batch>_clips_N.jpg"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

car = sys.argv[1] if len(sys.argv) > 1 else 'tomas'
b = os.path.basename(os.getcwd())[:2]
OLA = os.path.dirname(os.getcwd()); TMP = os.path.join(OLA, '_rev', '_fr'); os.makedirs(TMP, exist_ok=True)
f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fuente.ttf'), 26)
clips = sorted([c for c in os.listdir(car) if c.endswith('.mp4')], key=lambda s: (s[0] != 'H', s))
W, H = 216, 384
for k in range(0, len(clips), 6):
    grp = clips[k:k + 6]
    S = Image.new('RGB', (W * 4 + 90, H * len(grp)), 'black'); d = ImageDraw.Draw(S)
    for i, c in enumerate(grp):
        p = os.path.join(car, c)
        D = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).strip())
        d.text((6, i * H + 10), c[:-4], fill='yellow', font=f)
        for j, t in enumerate([0.5, 2.0, 3.5, max(0.6, D - 0.6)]):
            fr = os.path.join(TMP, 'x.jpg')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.2f' % t, '-i', p, '-frames:v', '1', '-vf', 'scale=%d:%d' % (W, H), fr])
            if os.path.exists(fr):
                S.paste(Image.open(fr).convert('RGB'), (90 + j * W, i * H)); os.remove(fr)
    out = os.path.join(OLA, '_rev', '%s_clips_%d.jpg' % (b, k // 6))
    S.save(out, quality=80); print(out)

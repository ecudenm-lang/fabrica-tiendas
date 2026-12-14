# -*- coding: utf-8 -*-
"""tiras.py — hojas de contacto de un video o de una carpeta de clips, para MIRAR antes de mostrar nada.
  python <skill>/scripts/tiras.py <video.mp4> [--fps 1] [--zona]        → _tiras/<video>/hoja_NN.jpg (30 cuadros por hoja, con tiempo)
  python <skill>/scripts/tiras.py tomas/ [--fps 2]                       → una hoja por clip (_tiras/tomas/<clip>.jpg)
  --zona dibuja las líneas de zona segura de Reels: y 290 (arriba recorta el feed 4:5), y 1250 (abajo tapan descripción
         y botones), x 930 entre y 900-1500 (botones). Nada importante fuera de esa zona.
1 fps para el ritmo; 2 fps para clips de Grok (caras que cambian, gente que aparece, fundidos, pouch deformado); 6 fps para parpadeos."""
import os, subprocess, sys

args = sys.argv[1:]
if not args:
    print(__doc__); sys.exit(1)
FPS = args[args.index('--fps') + 1] if '--fps' in args else '1'
ZONA = '--zona' in args
src = args[0]
LINEAS = (",drawbox=x=0:y=290:w=1080:h=4:color=correo@ejemplo.com:t=fill,drawbox=x=0:y=1250:w=1080:h=4:color=correo@ejemplo.com:t=fill,"
          "drawbox=x=930:y=900:w=4:h=600:color=correo@ejemplo.com:t=fill") if ZONA else ''


def hoja(video, salida_patron, por_hoja=30, ancho=216):
    os.makedirs(os.path.dirname(salida_patron), exist_ok=True)
    vf = ("fps=%s,scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2%s,scale=%d:-2,"
          "drawtext=text='%%{pts\\:hms}':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=correo@ejemplo.com,tile=10x%d") % (
        FPS, LINEAS, ancho, max(1, por_hoja // 10))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-vf', vf, '-q:v', '4', salida_patron], check=True)


if os.path.isdir(src):
    for f in sorted(os.listdir(src)):
        if f.endswith('.mp4'):
            hoja(os.path.join(src, f), os.path.join('_tiras', os.path.basename(os.path.normpath(src)), f[:-4] + '_%02d.jpg'), por_hoja=20)
    print('hojas en _tiras/%s/' % os.path.basename(os.path.normpath(src)))
else:
    nom = os.path.splitext(os.path.basename(src))[0]
    hoja(src, os.path.join('_tiras', nom, 'hoja_%02d.jpg'))
    print('hojas en _tiras/%s/ — ábrelas con Read y míralas de verdad' % nom)

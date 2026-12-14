# -*- coding: utf-8 -*-
"""analiza_ref.py — desarma el anuncio de referencia para calcarlo plano por plano. Correr desde la carpeta del video.
  python <skill>/scripts/analiza_ref.py <ruta/al/anuncio.mp4> [--umbral 0.28]
Salidas en ref/:
  ref.mp4            copia del anuncio
  ref.scribe.json    transcripción por palabra con hablantes (Scribe, diarize)
  _cortes.json       [[inicio, fin], …] de cada plano (detector de escena de ffmpeg; descarta planos < 0,15 s)
  _guion.txt         por plano: tiempo, duración, quién habla y lo que se dice
  P01.jpg … Pnn.jpg  un cuadro del MEDIO de cada plano a tamaño completo (sirve de referencia de composición)
  _hojas/hoja_NN.jpg hojas de contacto numeradas, 12 planos por hoja (para mirarlas tú y para el artifact)
Después: mirar las hojas, leer _guion.txt, separar la música si hace falta (demucs --two-stems=vocals ref/ref.mp4)."""
import io, json, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import scribe, dur, ff

args = sys.argv[1:]
if not args:
    print(__doc__); sys.exit(1)
UMBRAL = '0.28'
if '--umbral' in args:
    i = args.index('--umbral'); UMBRAL = args[i + 1]; del args[i:i + 2]
R = os.path.join(os.getcwd(), 'ref'); os.makedirs(R, exist_ok=True)
REF = os.path.join(R, 'ref.mp4')
if os.path.abspath(args[0]) != os.path.abspath(REF):
    shutil.copy(args[0], REF)

sc = scribe(REF, cache=os.path.join(R, 'ref.scribe.json'), idioma=None, diarizar=True)

out = subprocess.run(['ffmpeg', '-hide_banner', '-i', REF, '-vf', "select='gt(scene,%s)',showinfo" % UMBRAL, '-an', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
cortes = [0.0] + [float(m) for m in re.findall(r'pts_time:([\d.]+)', out)]
D = dur(REF)
planos = [(a, b) for a, b in zip(cortes, cortes[1:] + [D]) if b - a > 0.15]
json.dump(planos, io.open(os.path.join(R, '_cortes.json'), 'w'), indent=0)

ws = [w for w in sc['words'] if w['type'] == 'word']
voces = sorted({w.get('speaker_id') for w in ws})
lin = ['idioma: %s · %.1f s · %d planos · voces: %s\n' % (sc.get('language_code'), D, len(planos), voces)]
for i, (a, b) in enumerate(planos, 1):
    t = ' '.join(w['text'] for w in ws if a <= w['start'] < b)
    hab = sorted({w.get('speaker_id') for w in ws if a <= w['start'] < b})
    lin.append('P%02d %6.2f-%6.2f (%4.1fs) %s  %s' % (i, a, b, b - a, hab, t))
io.open(os.path.join(R, '_guion.txt'), 'w', encoding='utf-8').write('\n'.join(lin) + '\n')
print('\n'.join(lin))

H = os.path.join(R, '_hojas'); F = os.path.join(R, '_fr'); os.makedirs(H, exist_ok=True); os.makedirs(F, exist_ok=True)
for i, (a, b) in enumerate(planos, 1):
    m = '%.2f' % ((a + b) / 2)
    ff('-ss', m, '-i', REF, '-frames:v', '1', '-q:v', '2', os.path.join(R, 'P%02d.jpg' % i))
    ff('-ss', m, '-i', REF, '-frames:v', '1', '-vf',
       "scale=240:-2,drawtext=text='P%02d':x=6:y=6:fontsize=28:fontcolor=yellow:box=1:boxcolor=black" % i, os.path.join(F, 'p%03d.jpg' % i))
for k in range(0, len(planos), 12):
    ff('-start_number', str(k + 1), '-i', os.path.join(F, 'p%03d.jpg'), '-frames:v', '1', '-vf', 'tile=6x2',
       os.path.join(H, 'hoja_%02d.jpg' % (k // 12 + 1)))
print('\nhojas:', sorted(os.listdir(H)), '· cuadros por plano en ref/Pnn.jpg')
print('Mira las hojas ANTES de escribir el guion: quién habla, estilo, dónde aparece el producto, cómo cierra.')

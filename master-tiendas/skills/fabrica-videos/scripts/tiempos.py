# -*- coding: utf-8 -*-
"""tiempos.py — instala las tomas habladas en Remotion y escribe remotion/src/tiempos.json. Correr desde la carpeta del video.
  python <skill>/scripts/tiempos.py [--sin-velocidad] [--cola 0.3]
Por cada toma de jobs.json (tomas/<n>.mp4, ya con STS si corresponde):
  Scribe (caché tomas/<n>.scribe.json) → silencio de cabeza a 0,15 s → corte 0,3 s tras la ÚLTIMA palabra del guion
  (si Grok repitió la frase, corta donde termina la primera vez) → velocidad PAREJA por toma hacia 3,9 palabras/s
  (0,95-1,12x; nunca «atempo por pedacito») → cadena de voz → 30 fps CFR 1080×1920 en remotion/public/clips/<n>.mp4.
Los clips MUDOS (texto vacío en jobs.json) se instalan a 1,0x, enteros, recortando 0,4 s de cola (Grok a veces blanquea el final).
Avisa: palabras que faltan, toma que dijo de más, clip HORIZONTAL (no se estira: rehacer o recortar al centro), tono raro.
Corrige nombres que Scribe escribe mal con plan.FIX_SUBS = {'Vitaliz': 'Marca1', …}."""
import io, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import scribe, dur, tamano, norm, carga_plan

args = sys.argv[1:]
PAREJO = '--sin-velocidad' not in args
COLA = float(args[args.index('--cola') + 1]) if '--cola' in args else 0.3
OBJ = 3.9
plan = carga_plan()
FIX = getattr(plan, 'FIX_SUBS', {})
TOM = 'tomas'; PUB = os.path.join('remotion', 'public', 'clips'); SRC = os.path.join('remotion', 'src')
os.makedirs(PUB, exist_ok=True)
JOBS = json.load(io.open('jobs.json', encoding='utf-8'))
VOZ = 'highpass=f=80,lowpass=f=11000,deesser,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,alimiter=limit=0.5,loudnorm=I=-16:TP=-1.5'


def arregla(t):
    for a, b in FIX.items():
        if t.startswith(a) and not t.startswith(b):
            return b + t[len(a):]
    return t


beats, avisos = [], []
for j in JOBS:
    n = j['n']; src = os.path.join(TOM, n + '.mp4'); out = os.path.join(PUB, n + '.mp4')
    if not os.path.exists(src):
        avisos.append(n + ': falta la toma'); continue
    w, h = tamano(src)
    if w > h:
        avisos.append('%s: llegó HORIZONTAL %dx%d — no estirar; rehacer con grok-imagine-video-1-5-preview o crop=ih*9/16:ih' % (n, w, h))
    if not j.get('texto'):                                 # clip mudo
        D = max(0.5, dur(src) - 0.4)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-map', '0:v:0', '-t', '%.3f' % D, '-an', '-vf',
                        'fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920', '-c:v', 'libx264', '-crf', '16',
                        '-pix_fmt', 'yuv420p', '-g', '15', out], check=True)
        beats.append({'id': n, 'dur': round(D, 3), 'palabras': []}); print('%-4s %5.2fs  mudo' % (n, D)); continue
    ws = [x for x in scribe(src, cache=os.path.join(TOM, n + '.scribe.json'))['words'] if x['type'] == 'word']
    if not ws:
        avisos.append(n + ': Scribe no oyó nada (¿toma muda? borrar la caché y repetir)'); continue
    guion = [norm(x) for x in j['texto'].split() if norm(x)]
    fin_i = len(ws) - 1; ult = guion[-2:]
    for i in range(len(ws) - 1):
        if i >= len(guion) * 0.6 and [norm(ws[i]['text']), norm(ws[i + 1]['text'])] == ult:
            fin_i = i + 1; break
    ws = ws[:fin_i + 1]
    dicho = [norm(x['text']) for x in ws]
    falta = [g for g in guion if g not in dicho]
    if len(falta) > max(1, len(guion) // 10): avisos.append('%s: no dijo %s' % (n, falta))
    if len(dicho) > len(guion) * 1.15: avisos.append('%s: dijo de más (%d vs %d palabras)' % (n, len(dicho), len(guion)))
    cab = max(0.0, ws[0]['start'] - 0.15)
    VEL = round(min(1.12, max(0.95, OBJ * (ws[-1]['end'] - ws[0]['start']) / max(1, len(ws)))), 2) if PAREJO else 1.0
    corte = min(dur(src) - cab, ws[-1]['end'] - cab + COLA)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % cab, '-i', src, '-t', '%.3f' % corte, '-map', '0:v:0', '-map', '0:a:0',
                    '-vf', 'setpts=PTS/%.2f,fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920' % VEL,
                    '-af', 'atempo=%.2f,%s,afade=t=out:st=%.3f:d=0.1' % (VEL, VOZ, corte / VEL - 0.1),
                    '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-g', '15', '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', out], check=True)
    pal = [[arregla(x['text']), round((x['start'] - cab) / VEL, 3), round((x['end'] - cab) / VEL, 3)] for x in ws]
    beats.append({'id': n, 'dur': round(corte / VEL, 3), 'palabras': pal})
    print('%-4s %5.2fs  %.2fx  %s' % (n, corte / VEL, VEL, ' '.join(p[0] for p in pal)[:100]))

t = 0.0
for b in beats:                       # inicio acumulado: lo usan lib.ts y render_tramos.py
    b['ini'] = round(t, 3); t += b['dur']
io.open(os.path.join(SRC, 'tiempos.json'), 'w', encoding='utf-8').write(json.dumps({'beats': beats}, ensure_ascii=False, indent=1))
print('\ntotal %.1f s · %d tomas → remotion/src/tiempos.json' % (sum(b['dur'] for b in beats), len(beats)))
print('\nAVISOS:' if avisos else '\nsin avisos'); [print('  ' + a) for a in avisos]

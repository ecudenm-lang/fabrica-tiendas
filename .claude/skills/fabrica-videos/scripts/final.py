# -*- coding: utf-8 -*-
"""final.py — render por tramos + música + loudness + verificación con Scribe + copia a Descargas. Correr desde la carpeta del video.
  python <skill>/scripts/final.py --nombre VT_LOSARTAN_MARCA1_MX_v1.mp4 [--cambio P13] [--bajo 15] [P05 P17 … | --todo]
Música (en _musica/):
  · lugubre.mp3 sola                → una pista todo el video
  · lugubre.mp3 + esperanza.mp3     → lúgubre bajo el problema/villano y cruce a esperanza en el beat --cambio
                                      (donde aparece la solución o el producto). Es lo que el usuario pidió en los calcos.
  · sin _musica/                    → solo voz
La música va --bajo dB por debajo de la voz (medido en LUFS, no a ojo; 13-16 dB), con fundidos. Salida final a -14 LUFS.
Al final transcribe el video con Scribe y lo compara con el guion de plan.py: debe dar ≥ 98 %.
El resto de los argumentos (beats a forzar, --todo, --audio) pasan a render_tramos.py."""
import difflib, io, json, os, re, shutil, subprocess, sys, time, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import scribe, dur, lufs, ff, carga_plan

AQUI = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
def opt(n, d=None):
    if n in args:
        i = args.index(n); v = args[i + 1]; del args[i:i + 2]; return v
    return d
NOMBRE = opt('--nombre'); CAMBIO = opt('--cambio'); BAJO = float(opt('--bajo', '15'))
if not NOMBRE:
    print(__doc__); sys.exit(1)
plan = carga_plan()
dst = os.path.join(os.path.expanduser('~'), 'Downloads', NOMBRE)
if os.path.exists(dst):
    raise SystemExit('Ya existe %s: sube la versión (_v2, _v3…), las anteriores no se pisan.' % dst)
OUT = '_render'; os.makedirs(OUT, exist_ok=True)
crudo = os.path.join(OUT, 'crudo.mp4'); t0 = time.time()
subprocess.run([sys.executable, '-u', os.path.join(AQUI, 'render_tramos.py'), crudo, '--concurrency', os.environ.get('FAB_CONC', '3')] + args, check=True)   # FAB_CONC=1 si la PC anda corta de memoria
print('render %.0f s' % (time.time() - t0), flush=True)

TOT = dur(crudo); lv = lufs(crudo); fin = os.path.join(OUT, 'final.mp4')
m1, m2 = os.path.join('_musica', 'lugubre.mp3'), os.path.join('_musica', 'esperanza.mp3')
if not os.path.exists(m1):
    ff('-i', crudo, '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5', '-c:a', 'aac', '-b:a', '192k', fin)
elif not os.path.exists(m2) or not CAMBIO:
    g = lv - BAJO - lufs(m1)
    fc = ('[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=%.2fdB,afade=t=in:d=0.5,afade=t=out:st=%.2f:d=1.2[m];'
          '[0:a]aformat=sample_rates=48000:channel_layouts=stereo[v];[v][m]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5[a]') % (g, max(0, TOT - 1.2))
    ff('-i', crudo, '-stream_loop', '-1', '-i', m1, '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac',
       '-b:a', '192k', '-ar', '48000', '-t', '%.3f' % TOT, fin)
else:
    B = json.load(io.open(os.path.join('remotion', 'src', 'tiempos.json'), encoding='utf-8'))['beats']
    cambio = next(b['ini'] for b in B if b['id'] == CAMBIO)
    g1, g2 = lv - BAJO - lufs(m1), lv - BAJO - lufs(m2)
    fc = ("[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g1}dB,afade=t=out:st={c}:d=0.6,highpass=f=60[m1];"
          "[2:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={g2}dB,afade=t=in:d=0.6,afade=t=out:st={fo}:d=1.2,adelay={dl}|{dl}[m2];"
          "[0:a]aformat=sample_rates=48000:channel_layouts=stereo[v];"
          "[v][m1][m2]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5[a]").format(
        g1=round(g1, 2), g2=round(g2, 2), c=round(cambio - 0.3, 2), fo=round(max(0.0, TOT - cambio - 1.2), 2), dl=int(max(0, cambio - 0.3) * 1000))
    ff('-i', crudo, '-stream_loop', '-1', '-i', m1, '-stream_loop', '-1', '-i', m2, '-filter_complex', fc, '-map', '0:v', '-map', '[a]',
       '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.3f' % TOT, fin)


def n2(s): return re.sub(r'[^a-z0-9 ]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())


oido = n2(scribe(fin, idioma='es').get('text', '')).split()
guion = n2(' '.join(x[2] for x in plan.ESCENAS if x[2])).split()
pct = 100 * difflib.SequenceMatcher(None, oido, guion).ratio()
shutil.copy(fin, dst)
print('listo · %.1f s · %.1f LUFS · Scribe %.1f %% del guion%s · %s' % (TOT, lufs(fin), pct, '' if pct >= 98 else '  ← BAJO, revisar', dst))
print('Falta: tiras (tiras.py) y revisa_cortes.py MIRADAS de verdad antes de mostrarlo.')

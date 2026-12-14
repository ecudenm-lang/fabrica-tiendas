# -*- coding: utf-8 -*-
"""narrador.py — voz en off de UNA sola toma con ElevenLabs v3 (modo B: nadie habla a cámara, VSL de mecanismo, endoscopio).
Correr desde la carpeta del video.
  python <skill>/scripts/narrador.py [--voz ziigB5Dny14v5lDIHo0x] [--seed 7] [--tag "[energetic, fast-paced documentary narration]"]
Lee las líneas de plan.ESCENAS (en orden; las vacías = plano sin voz). plan.SECCIONES opcional = [('P01','P14'), …]: entre
secciones va un párrafo (pausa natural). Todo el guion va en UNA llamada: mismo timbre de principio a fin. SIN atempo.
Después: pausas de más de 0,45 s se recortan a 0,35 s, cadena de limpieza y tiempos por plano.
Salidas en _voz/: una.mp3 (cruda), voz.wav (limpia), tiempos.json = {total, planos:{P01:[ini,fin]}, palabras:[[txt,ini,fin]]}.
El inicio de cada plano = su primera palabra − 0,08 s. Si una palabra sale rara, otra --seed (o esa frase aparte por TTS)."""
import base64, io, json, os, re, subprocess, sys, urllib.request, urllib.error
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import llave, carga_plan

args = sys.argv[1:]
def opt(n, d=None):
    if n in args:
        i = args.index(n); v = args[i + 1]; del args[i:i + 2]; return v
    return d
VOZ = opt('--voz', 'ziigB5Dny14v5lDIHo0x')
SEED = opt('--seed'); TAG = opt('--tag', '[energetic, fast-paced documentary narration]').strip() + ' '
SR = 44100; MAX, DEJA = 0.45, 0.35
plan = carga_plan()
OUT = '_voz'; os.makedirs(OUT, exist_ok=True)
ORDEN = [p for p, _, _, _ in plan.ESCENAS]; LINEA = {p: l for p, _, l, _ in plan.ESCENAS}
SECC = getattr(plan, 'SECCIONES', [(ORDEN[0], ORDEN[-1])])

txt, offs = '', []
for a, z in SECC:
    if txt: txt += '\n\n'
    for p in ORDEN[ORDEN.index(a):ORDEN.index(z) + 1]:
        if not LINEA[p]: continue
        if txt and not txt.endswith('\n'): txt += ' '
        offs.append((p, len(txt))); txt += LINEA[p]
print(len(txt), 'caracteres')
body = {'text': TAG + txt, 'model_id': 'eleven_v3', 'voice_settings': {'stability': 0.5, 'similarity_boost': 0.8}}
if SEED: body['seed'] = int(SEED)
r = urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/%s/with-timestamps?output_format=mp3_44100_192' % VOZ,
                           data=json.dumps(body).encode(), headers={'xi-api-key': llave('ELEVENLABS_API_KEY'), 'Content-Type': 'application/json'})
try:
    j = json.loads(urllib.request.urlopen(r, timeout=900).read())
except urllib.error.HTTPError as e:
    raise SystemExit('ERROR %s %s' % (e.code, e.read()[:400]))
mp3 = os.path.join(OUT, 'una.mp3'); open(mp3, 'wb').write(base64.b64decode(j['audio_base64']))
al = j['alignment']
if ''.join(al['characters']).startswith(TAG):
    al = {k: v[len(TAG):] for k, v in al.items()}
st, en = al['character_start_times_seconds'], al['character_end_times_seconds']
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', mp3, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                 capture_output=True).stdout, np.float32).copy()
ps = [(m.group(), st[m.start()], en[m.end() - 1], m.start()) for m in re.finditer(r'\S+', txt)]
dueno = lambda o: [p for p, oo in offs if oo <= o][-1]

a0 = max(0.0, ps[0][1] - 0.06); z0 = min(len(x) / SR, ps[-1][2] + 0.4); cortes = []
for p1, p2 in zip(ps, ps[1:]):
    g = p2[1] - p1[2]
    if g > MAX:
        m = (p1[2] + p2[1]) / 2; q = g - DEJA; cortes.append((m - q / 2, m + q / 2))
piezas, prev = [], int(a0 * SR)
for c0, c1 in cortes:
    piezas.append(x[prev:int(c0 * SR)]); prev = int(c1 * SR)
piezas.append(x[prev:int(z0 * SR)])
y = piezas[0]
for k in piezas[1:]:
    n = min(220, len(y), len(k)); y[-n:] *= np.linspace(1, 0, n); k = k.copy(); k[:n] *= np.linspace(0, 1, n); y = np.concatenate([y, k])
mueve = lambda s: s - a0 - sum(min(max(0, s - c0), c1 - c0) for c0, c1 in cortes)
tmp = os.path.join(OUT, '_cruda.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', tmp], input=y.tobytes(), check=True)
CADENA = ('highpass=f=70,afftdn=nf=-45:nr=10,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,'
          'agate=threshold=0.012:ratio=4:attack=5:release=180:range=0.05,alimiter=limit=0.95,loudnorm=I=-16:TP=-1.5')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', CADENA, '-ar', str(SR), os.path.join(OUT, 'voz.wav')], check=True)
total = round(len(y) / SR, 3)
pal = [[w, round(mueve(s), 3), round(mueve(e), 3)] for w, s, e, o in ps]
ini = {}
for (w, s, e, o), q in zip(ps, pal):
    ini.setdefault(dueno(o), max(0.0, q[1] - 0.08))
ini[ORDEN[0]] = 0.0
lista = [p for p in ORDEN if p in ini]
planos = {p: [round(ini[p], 3), round(ini[lista[i + 1]] if i + 1 < len(lista) else total, 3)] for i, p in enumerate(lista)}
io.open(os.path.join(OUT, 'tiempos.json'), 'w', encoding='utf-8').write(json.dumps({'total': total, 'planos': planos, 'palabras': pal}, ensure_ascii=False, indent=0))
print('total %.1f s · %d palabras · %.2f pal/s · %d pausas acortadas' % (total, len(pal), len(pal) / total, len(cortes)))
print('Planos sin voz (línea vacía) NO tienen tiempo propio: insertar su silencio a mano si la ref tiene un plano mudo.')

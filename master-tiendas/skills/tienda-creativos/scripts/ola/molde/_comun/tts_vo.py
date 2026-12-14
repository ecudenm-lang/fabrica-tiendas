# -*- coding: utf-8 -*-
"""tts_vo.py — voz en off de las tomas MUDAS que tienen línea (vo=<personaje>): TTS de ElevenLabs con la voz elegida del
personaje (VOZ_ID en plan_comun.py), con marcas de tiempo por carácter para los subtítulos.
Correr DESDE la carpeta del batch:  python -u ../_comun/tts_vo.py [H1a P03 …] [--v3]
Salida: _audio/tts_<id>.mp3 + _audio/tts_<id>.json ({palabras: [[texto, ini, fin]], dur}). No repaga lo que ya existe.
--v3 usa eleven_v3 (narradora de B4); por defecto eleven_multilingual_v2 (mismo modelo que las muestras aprobadas)."""
import base64, importlib.util, io, json, os, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plan_comun import VOZ_ID
_spec = importlib.util.spec_from_file_location('plan_batch', os.path.join(os.getcwd(), 'plan.py'))
plan = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(plan)   # el plan.py DEL BATCH, no el de _comun

args = sys.argv[1:]
V3 = '--v3' in args
args = [a for a in args if a != '--v3']
KEY = os.environ['ELEVENLABS_API_KEY']
os.makedirs('_audio', exist_ok=True)
n = 0
for t in plan.TOMAS:
    if args and t['id'] not in args:
        continue
    if not (t.get('vo') and t.get('linea')):
        continue
    mp3, js = '_audio/tts_%s.mp3' % t['id'], '_audio/tts_%s.json' % t['id']
    if os.path.exists(mp3) and os.path.exists(js):
        continue
    vid = VOZ_ID[t['vo']]
    texto = t['linea'] if not V3 else '[warm, intimate storytelling] ' + t['linea']
    body = {'text': texto, 'model_id': 'eleven_v3' if V3 else 'eleven_multilingual_v2',
            'voice_settings': {'stability': 0.5, 'similarity_boost': 0.8}}
    r = urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/%s/with-timestamps?output_format=mp3_44100_192' % vid,
                               data=json.dumps(body).encode(), headers={'xi-api-key': KEY, 'Content-Type': 'application/json'})
    d = json.loads(urllib.request.urlopen(r, timeout=180).read())
    open(mp3, 'wb').write(base64.b64decode(d['audio_base64']))
    al = d.get('normalized_alignment') or d['alignment']
    chars, ini, fin = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    palabras, w, wi = [], '', None
    for c, a, b in zip(chars, ini, fin):
        if c.strip() and not (c == '[' or (w.startswith('[') and not w.endswith(']'))):
            if wi is None: wi = a
            w += c; wf = b
        elif c == '[' or w.startswith('['):
            w += c
            if c == ']': w, wi = '', None
        else:
            if w and wi is not None: palabras.append([w, round(wi, 3), round(wf, 3)])
            w, wi = '', None
    if w and wi is not None and not w.startswith('['): palabras.append([w, round(wi, 3), round(wf, 3)])
    json.dump({'palabras': palabras, 'dur': round(fin[-1], 3), 'voz': vid}, io.open(js, 'w', encoding='utf-8'), ensure_ascii=False)
    n += 1
    print(t['id'], t['vo'], '%.1fs' % fin[-1], len(palabras), 'palabras', flush=True)
print('listo', n, 'tomas nuevas')

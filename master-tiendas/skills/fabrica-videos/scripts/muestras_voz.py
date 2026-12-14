# -*- coding: utf-8 -*-
"""muestras_voz.py — la MISMA línea dicha por varias voces de ElevenLabs, en una página con reproductores para que el usuario
elija de oído (modo C de la voz). Correr desde la carpeta del video.
  python <skill>/scripts/muestras_voz.py <salida.html> "la línea de prueba" <voice_id>[:nombre] <voice_id>[:nombre] … [--modelo eleven_v3]
  python <skill>/scripts/muestras_voz.py --buscar monster          → busca en la biblioteca compartida y lista voice_id + public_owner_id
  python <skill>/scripts/muestras_voz.py --agregar <public_owner_id> <voice_id> "nombre en la cuenta"
Para STS de prueba sobre una toma real, usar sts.py con la voz elegida sobre un solo clip.
Los mp3 van dentro del HTML en base64 (la página no carga archivos externos). Después: publicar con Artifact y esperar la elección."""
import base64, html, io, json, os, sys, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import llave

AQUI = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
H = lambda: {'xi-api-key': llave('ELEVENLABS_API_KEY'), 'Content-Type': 'application/json'}
if not args:
    print(__doc__); sys.exit(1)
if args[0] == '--buscar':
    q = urllib.parse.quote(' '.join(args[1:]))
    d = json.loads(urllib.request.urlopen(urllib.request.Request('https://api.elevenlabs.io/v1/shared-voices?page_size=30&search=' + q, headers=H())).read())
    for v in d.get('voices', []):
        print('%-22s owner %-66s %s · %s · %s' % (v['voice_id'], v['public_owner_id'], v.get('name'), v.get('accent'), (v.get('description') or '')[:60]))
    sys.exit(0)
if args[0] == '--agregar':
    owner, vid, nombre = args[1], args[2], args[3]
    r = urllib.request.Request('https://api.elevenlabs.io/v1/voices/add/%s/%s' % (owner, vid), data=json.dumps({'new_name': nombre}).encode(), headers=H())
    print(urllib.request.urlopen(r).read().decode()); sys.exit(0)

modelo = 'eleven_multilingual_v2'
if '--modelo' in args:
    i = args.index('--modelo'); modelo = args[i + 1]; del args[i:i + 2]
salida, linea, voces = args[0], args[1], args[2:]
os.makedirs('_muestras', exist_ok=True)
tarjetas = []
for v in voces:
    vid, _, nom = v.partition(':')
    mp3 = os.path.join('_muestras', '%s.mp3' % vid)
    if not os.path.exists(mp3):
        body = {'text': linea, 'model_id': modelo, 'voice_settings': {'stability': 0.5, 'similarity_boost': 0.8, 'style': 0.15}}
        r = urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/%s?output_format=mp3_44100_128' % vid, data=json.dumps(body).encode(), headers=H())
        open(mp3, 'wb').write(urllib.request.urlopen(r, timeout=300).read())
    b64 = base64.b64encode(open(mp3, 'rb').read()).decode()
    tarjetas.append('<article class="plano"><p class="dice">%s</p><p class="mov mono">%s</p><audio controls preload="none" src="data:audio/mpeg;base64,%s" style="width:100%%"></audio></article>'
                    % (html.escape(nom or vid), vid, b64))
    print('muestra', nom or vid)
CSS = io.open(os.path.join(AQUI, '..', 'assets', 'revision.css'), encoding='utf-8').read()
io.open(salida, 'w', encoding='utf-8').write('<title>Muestras de voz</title>\n' + CSS.replace('</style>', '.dice{margin:0;font-size:17px;font-weight:600}\n</style>') +
    '<div class="wrap"><header><p class="eyebrow">Elegir de oído</p><h1>Muestras de voz</h1><p class="lead">«%s»</p></header><div class="planos">%s</div></div>'
    % (html.escape(linea), ''.join(tarjetas)))
print('ok', salida)

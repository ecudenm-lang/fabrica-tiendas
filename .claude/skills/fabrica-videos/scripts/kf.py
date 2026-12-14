# -*- coding: utf-8 -*-
"""kf.py — fichas de personaje y keyframes por kie, leyendo plan.py. Correr desde la carpeta del video.
  python <skill>/scripts/kf.py fichas [villano heroe …]     → fichas/<nombre>.png
  python <skill>/scripts/kf.py escenas [P01 P02 …]          → kf/<id>.png
  opción: --modelo gpt   usa GPT Image 2.5 en kie en vez de nano-banana-2-1 (más «foto», más brillante)
Lo que ya existe NO se pisa: el anterior pasa a <id>_v2.png (el usuario puede querer volver al viejo).
Créditos y URLs quedan en _log_kf.json (de ahí sale el costo que se informa en la entrega).

Qué lee de plan.py (ver assets/plan_ejemplo.py):
  ESTILO, FICHAS = {nombre: {'refs': [...], 'prompt': '...'}}, ESCENAS = [(id, quien, linea, escena), …]
  PRODUCTO = ruta o URL de la foto real del envase (la clave 'producto' en refs)
  opcional kf(pid, quien, linea, escena) -> {'prompt':…, 'refs':[…], 'res':'1K'|'2K'}  para armar cada keyframe a mano
Claves de refs: 'producto' · 'ref:P04' (= ref/P04.jpg, cuadro de la referencia, SOLO como composición) ·
                nombre de una ficha (= fichas/<nombre>.png) · cualquier ruta o URL."""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import kie_sube, kie_lote, carga_plan

PREFIJO = 'Follow this image specification exactly: '      # un prompt que empieza con «{» da HTTP 500 en kie
args = sys.argv[1:]
if not args or args[0] not in ('fichas', 'escenas'):
    print(__doc__); sys.exit(1)
GPT = '--modelo' in args and args[args.index('--modelo') + 1] == 'gpt'
if '--modelo' in args:
    i = args.index('--modelo'); del args[i:i + 2]
modo, ids = args[0], args[1:]
plan = carga_plan()
URLS = '_urls_refs.json'
urls = json.load(io.open(URLS, encoding='utf-8')) if os.path.exists(URLS) else {}


def url(clave):
    if clave == 'producto':
        clave = plan.PRODUCTO
    if clave.startswith('http'):
        return clave
    if clave not in urls:
        if clave.startswith('ref:'):
            ruta = os.path.join('ref', clave[4:] + '.jpg')
        elif os.path.exists(os.path.join('fichas', clave + '.png')):
            ruta = os.path.join('fichas', clave + '.png')
        else:
            ruta = clave
        if not os.path.exists(ruta):
            raise SystemExit('no encuentro la referencia %s (%s)' % (clave, ruta))
        urls[clave] = kie_sube(ruta)
        io.open(URLS, 'w', encoding='utf-8').write(json.dumps(urls, indent=1))
    return urls[clave]


def entrada(prompt, refs, res):
    if GPT:
        d = {'prompt': PREFIJO + prompt, 'aspect_ratio': '9:16', 'resolution': res}
        if refs: d['input_urls'] = [url(r) for r in refs]
        return d
    d = {'prompt': PREFIJO + prompt, 'aspect_ratio': '9:16', 'resolution': res, 'output_format': 'png'}
    if refs: d['image_input'] = [url(r) for r in refs]
    return d


def modelo(con_refs):
    if not GPT:
        return 'nano-banana-2-1'
    return 'gpt-image-2-5-flare-image-to-image' if con_refs else 'gpt-image-2-5-flare-text-to-image'


if modo == 'fichas':
    trab = {k: entrada(v['prompt'], v['refs'], '2K' if 'producto' in v['refs'] else '1K')
            for k, v in plan.FICHAS.items() if not ids or k in ids}
    con = {k for k, v in plan.FICHAS.items() if v['refs']}
    for grupo in (True, False):            # GPT usa un modelo distinto con y sin referencias
        t = {k: v for k, v in trab.items() if (k in con) == grupo}
        if t: kie_lote(t, modelo(grupo), 'fichas', log_path='_log_kf.json')
    for k in trab:                          # la ficha nueva reemplaza a la vieja como referencia
        urls.pop(k, None)
    io.open(URLS, 'w', encoding='utf-8').write(json.dumps(urls, indent=1))
    sys.exit(0)

trab = {}
for pid, quien, linea, escena in plan.ESCENAS:
    if ids and pid not in ids:
        continue
    if hasattr(plan, 'kf'):
        x = plan.kf(pid, quien, linea, escena)
        prompt, refs, res = x['prompt'], x.get('refs', []), x.get('res', '1K')
    else:
        refs = [quien] if quien in getattr(plan, 'FICHAS', {}) else []
        prompt = 'Follow this exact scene. ' + escena + ' ' + plan.ESTILO
        res = '2K' if 'producto' in refs else '1K'
    trab[pid] = (prompt, refs, res)
print(len(trab), 'keyframes')
for grupo in (True, False):
    t = {k: entrada(p, r, s) for k, (p, r, s) in trab.items() if bool(r) == grupo}
    if t: kie_lote(t, modelo(grupo), 'kf', log_path='_log_kf.json')
print('Ahora: revisarlos tú (caras iguales, etiqueta con zoom, manos, nada de texto inventado) y publicar el artifact de revisión.')

# -*- coding: utf-8 -*-
"""21-oct (pedido del usuario: la oferta pasa a «Compra 2, lleva 1 gratis»): la foto del paquete de los advertoriales
mostraba 2 bolsas (el 1+1). Se rehace la misma escena con 3 bolsas, con nano-banana-2-1 en kie
(imagen 1 = la foto actual, imagen 2 = la bolsa de referencia).
  python _pack3.py   → img/pack3_pared.png e img/pack3_arterias.png"""
import io, json, os, sys, time, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
KEY = os.environ['KIE_API_KEY']
API = 'https://api.kie.ai/api/v1'
POUCH = json.load(io.open(r'D:\apify\marca1\pdp_v3\_urls.json', encoding='utf-8'))['vt-pdp3-ref-pouch'].split('?')[0]
FOTOS = {
    'pared': json.load(io.open(os.path.join(HERE, '_urls.json'), encoding='utf-8'))['vt-advar-pack'].split('?')[0],
    'arterias': json.load(io.open(r'D:\apify\marca1\adv_monos\_urls.json', encoding='utf-8'))['vt-advat-pack'].split('?')[0],
}
PROMPT = ('Edit image 1: keep EXACTLY the same scene, background, surface, light, camera angle, the cut black garlic bulb and the loose '
          'amber softgels, but show THREE identical product pouches standing side by side instead of two, evenly spaced, all three '
          'fully visible and the same size. Every pouch is the exact pouch from image 2: same shape, colours and label, label text '
          'reproduced EXACTLY ("Marca1", "Odorless Aged Garlic Extract", "7500mg Equivalent", "Dietary Supplement - 30 SOFTGELS"), '
          'do not rewrite or invent label text. No people, no hands, no extra text, no price tags.')


def api(path, data=None):
    req = urllib.request.Request(API + path, data=json.dumps(data).encode() if data else None,
                                 headers={'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


tareas = {}
for n, u in FOTOS.items():
    j = api('/jobs/createTask', {'model': 'nano-banana-2-1', 'input': {'prompt': PROMPT, 'image_input': [u, POUCH],
                                                                     'aspect_ratio': '1:1', 'resolution': '2K', 'output_format': 'png'}})
    tareas[n] = j['data']['taskId']; print(n, 'tarea', tareas[n], flush=True)
t0 = time.time()
while tareas and time.time() - t0 < 600:
    time.sleep(6)
    for n, tid in list(tareas.items()):
        d = api('/jobs/recordInfo?taskId=' + tid).get('data') or {}
        if d.get('state') == 'success':
            url = json.loads(d['resultJson'])['resultUrls'][0]
            os.makedirs(os.path.join(HERE, 'img'), exist_ok=True)
            open(os.path.join(HERE, 'img', 'pack3_%s.png' % n), 'wb').write(urllib.request.urlopen(url, timeout=180).read())
            print(n, 'ok', d.get('creditsConsumed'), flush=True); del tareas[n]
        elif d.get('state') == 'fail':
            print(n, 'FAIL', d.get('failMsg'), flush=True); del tareas[n]

# -*- coding: utf-8 -*-
"""Genera piezas del spec por kie (nano-banana-2) en vez de Codex. Misma salida: assets/gen/<id>.png.
  python _gen_kie.py <id> [<id>...] [--res 1K|2K]
ref=true adjunta el frasco Livoria alojado en el CDN (image_input). ~20 tareas por lote maximo."""
import io, json, os, sys, time, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path.insert(0, AQUI)
from PIL import Image
import _gen_imagenes as G
KEY = os.environ['KIE_API_KEY']; BASE = 'https://api.kie.ai/api/v1/jobs'
URLS = json.load(io.open(os.path.join(RAIZ, 'assets', '_urls.json'), encoding='utf-8'))
FRASCO_URL = URLS['frasco_ref_png']
AR = {'1:1': '1:1', '3:4': '3:4', '4:5': '4:5', '3:2': '3:2', '4:3': '4:3', '16:10': '16:9', '16:9': '16:9', '9:16': '9:16', '16:9': '16:9', '21:9': '21:9'}


def api(path, data=None):
    req = urllib.request.Request(BASE + path, data=json.dumps(data).encode() if data else None,
                                 headers={'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


def main():
    args = sys.argv[1:]; res = '1K'
    if '--res' in args: i = args.index('--res'); res = args[i + 1]; del args[i:i + 2]
    ids = [a for a in args if not a.startswith('--')]
    tareas = {}
    for pid in ids:
        p = G.PIEZAS[pid]
        prompt = p['prompt'].replace('STYLE_HUMANO', G.SPEC['STYLE_HUMANO']).replace('LABEL', G.SPEC['LABEL'])
        motor = p.get('motor', 'nb2'); res_p = p.get('res', res)
        refs = [URLS[x] for x in p.get('refs', [])] + ([FRASCO_URL] if p['ref'] is True else [])
        if motor == 'gpt25':
            inp = {'prompt': prompt, 'aspect_ratio': AR.get(p['ratio'], '1:1'), 'resolution': res_p}
            if refs: inp['input_urls'] = refs
            modelo = 'gpt-image-2-5-flare-' + ('image-to-image' if refs else 'text-to-image')
        else:
            inp = {'prompt': prompt, 'aspect_ratio': AR.get(p['ratio'], '1:1'), 'resolution': res_p, 'output_format': 'png'}
            if refs: inp['image_input'] = refs
            modelo = 'nano-banana-2'
        j = api('/createTask', {'model': modelo, 'input': inp})
        tid = (j.get('data') or {}).get('taskId')
        if not tid: print(pid, 'FALLO createTask', str(j)[:200]); continue
        tareas[pid] = tid; print(pid, 'task', tid)
    t0 = time.time(); os.makedirs(G.RAW, exist_ok=True)
    while tareas and time.time() - t0 < 600:
        time.sleep(5)
        for pid, tid in list(tareas.items()):
            d = api('/recordInfo?taskId=' + tid).get('data') or {}
            if d.get('state') == 'success':
                url = json.loads(d.get('resultJson') or '{}').get('resultUrls', [None])[0]
                raw = os.path.join(G.RAW, pid + '_kie.png'); open(raw, 'wb').write(urllib.request.urlopen(url, timeout=120).read())
                tam = G.recorta(raw, os.path.join(G.DEST, pid + '.png'), G.PIEZAS[pid]['ratio'])
                print(pid, 'ok', Image.open(raw).size, '->', tam, 'creditos', d.get('creditsConsumed')); del tareas[pid]
            elif d.get('state') == 'fail':
                print(pid, 'FAIL', d.get('failCode'), d.get('failMsg')); del tareas[pid]
    for pid in tareas: print(pid, 'TIMEOUT')


if __name__ == '__main__':
    main()

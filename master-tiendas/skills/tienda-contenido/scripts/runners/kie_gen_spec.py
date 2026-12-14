# -*- coding: utf-8 -*-
"""Genera las piezas de _spec.py en kie. Salida gen/<id>.png (la anterior queda como gen/<id>_vN.png).
  python _gen.py                 → todas las que no estén en gen/
  python _gen.py <id> [<id>...]  → solo esas (rehace aunque existan)
Referencias: 'ref-pouch' sale de pdp_v3/_urls.json; 'advar-*' de _urls.json de esta carpeta."""
import io, json, os, sys, time, urllib.request, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from _spec import PIEZAS

KEY = os.environ['KIE_API_KEY']
API = 'https://api.kie.ai/api/v1'
GEN = os.path.join(HERE, 'gen')
LOG = os.path.join(GEN, '_log.json')
U_PDP = json.load(io.open(r'D:\apify\marca1\pdp_v3\_urls.json', encoding='utf-8'))
U_AQUI = json.load(io.open(os.path.join(HERE, '_urls.json'), encoding='utf-8'))


def api(path, data=None):
    req = urllib.request.Request(API + path, data=json.dumps(data).encode() if data else None,
                                 headers={'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json'})
    for i in range(5):
        try:
            return json.loads(urllib.request.urlopen(req, timeout=60).read())
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            print('  red, reintento', str(e)[:60], flush=True); time.sleep(10)
    raise SystemExit('sin red')


def ref_url(r):
    u = U_PDP['vt-pdp3-' + r] if r == 'ref-pouch' else U_AQUI['vt-' + r]
    return u.split('?')[0]


def main():
    ids = [a for a in sys.argv[1:] if not a.startswith('--')]
    os.makedirs(GEN, exist_ok=True)
    if not ids:
        ids = [k for k in PIEZAS if not os.path.exists(os.path.join(GEN, k + '.png'))]
    log = json.load(io.open(LOG, encoding='utf-8')) if os.path.exists(LOG) else {}
    tareas = {}
    for pid in ids:
        p = PIEZAS[pid]
        refs = [ref_url(r) for r in p.get('refs', [])]
        prompt = 'Follow this image specification exactly: ' + p['prompt']
        if p['motor'] == 'gpt25':
            inp = {'prompt': prompt, 'aspect_ratio': p['ratio'], 'resolution': p['res']}
            if refs: inp['input_urls'] = refs
            modelo = 'gpt-image-2-5-flare-' + ('image-to-image' if refs else 'text-to-image')
        else:
            inp = {'prompt': prompt, 'aspect_ratio': p['ratio'], 'resolution': p['res'], 'output_format': 'png'}
            if refs: inp['image_input'] = refs
            modelo = 'nano-banana-2-1'
        j = api('/jobs/createTask', {'model': modelo, 'input': inp})
        tid = (j.get('data') or {}).get('taskId')
        if not tid:
            print(pid, 'FALLO createTask', str(j)[:300], flush=True); continue
        tareas[pid] = tid; print(pid, modelo, 'tarea', tid, flush=True)
        time.sleep(1)
    t0 = time.time(); total = 0
    while tareas and time.time() - t0 < 900:
        time.sleep(6)
        for pid, tid in list(tareas.items()):
            d = api('/jobs/recordInfo?taskId=' + tid).get('data') or {}
            if d.get('state') == 'success':
                url = json.loads(d.get('resultJson') or '{}').get('resultUrls', [None])[0]
                dest = os.path.join(GEN, pid + '.png')
                if os.path.exists(dest):
                    n = 2
                    while os.path.exists(os.path.join(GEN, '%s_v%d.png' % (pid, n))): n += 1
                    os.replace(dest, os.path.join(GEN, '%s_v%d.png' % (pid, n)))
                open(dest, 'wb').write(urllib.request.urlopen(url, timeout=180).read())
                c = d.get('creditsConsumed') or 0; total += c
                log.setdefault(pid, []).append({'task': tid, 'creditos': c, 'url': url})
                io.open(LOG, 'w', encoding='utf-8').write(json.dumps(log, indent=1, ensure_ascii=False))
                print(pid, 'ok', 'créditos', c, flush=True); del tareas[pid]
            elif d.get('state') == 'fail':
                print(pid, 'FAIL', d.get('failCode'), d.get('failMsg'), flush=True); del tareas[pid]
    for pid in tareas:
        print(pid, 'TIMEOUT', flush=True)
    print('créditos de esta tanda:', total)


if __name__ == '__main__':
    main()

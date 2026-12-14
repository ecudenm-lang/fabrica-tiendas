# -*- coding: utf-8 -*-
"""Abre un link de Mercado Pago (pref_id del checkout) en un Chrome CON VENTANA (no headless), perfil temporal.
Solo mira la pantalla de MP: no paga.   python _prueba_mp_visible.py <url_mp>
"""
import sys, os, json, time, base64, subprocess, tempfile, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\apify\marca4\scripts'); import _mide_movil as M
URL = sys.argv[1]; PUERTO = 9333
perfil = tempfile.mkdtemp(prefix='mpvis_')
p = subprocess.Popen([M.CHROME, '--no-first-run', '--no-default-browser-check', '--remote-debugging-port=%d' % PUERTO,
                      '--user-data-dir=' + perfil, '--window-size=1280,1000', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    obj = None
    for _ in range(60):
        time.sleep(0.5)
        try:
            v = json.loads(urllib.request.urlopen('https://127.0.0.1:%d/json/list' % PUERTO, timeout=3).read())
            pg = [t for t in v if t['type'] == 'page']
            if pg: obj = pg[0]; break
        except Exception:
            pass
    ws = M.WS(obj['webSocketDebuggerUrl']); n = [0]

    def cmd(m, prm=None):
        n[0] += 1; i = n[0]; ws.envia(json.dumps({'id': i, 'method': m, 'params': prm or {}}))
        while True:
            r = json.loads(ws.recibe())
            if r.get('id') == i: return r.get('result', {})

    def js(e):
        return cmd('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'awaitPromise': True}).get('result', {}).get('value')
    cmd('Page.enable'); cmd('Page.navigate', {'url': URL}); time.sleep(18)
    print('URL:', js('location.href'))
    print('--- TEXTO ---'); print((js('document.body.innerText') or '')[:1500])
    png = cmd('Page.captureScreenshot', {'format': 'jpeg', 'quality': 70})['data']
    dst = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'reports', '_mp_visible.jpg')
    open(dst, 'wb').write(base64.b64decode(png)); print('captura', dst)
finally:
    p.terminate()

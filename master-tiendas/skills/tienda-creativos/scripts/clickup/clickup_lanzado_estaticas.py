# -*- coding: utf-8 -*-
"""Comenta en cada madre (#220-#223) los ids del lanzamiento y la pasa a «testeando». Token de El usuario."""
import io, json, os, re, sys, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
RAIZ = os.path.dirname(os.path.abspath(__file__))
TOK = os.environ['CLICKUP_TOKEN']  # SECRETO: antes lo leía de motor-creativos-dtc\\.env (token de Usuario)
PLAN = json.load(io.open(os.path.join(RAIZ, '_PLAN_RT.json'), encoding='utf-8'))
IDS = json.load(io.open(os.path.join(RAIZ, '_LANZAMIENTO_IDS.json'), encoding='utf-8'))
SECO = '--seco' in sys.argv
def api(m, r, c=None):
    req = urllib.request.Request('https://api.clickup.com/api/v2/' + r, method=m, data=json.dumps(c).encode('utf-8') if c is not None else None,
                                 headers={'Authorization': TOK, 'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=60).read() or b'{}')
for a in PLAN['adsets']:
    h = IDS[a['clave']]; tarea = PLAN['_clickup'][str(a['batch'])]
    L = ['🚀 LANZADO · arranca 05/10 06:00 (Chile) · estáticas Cyber del 05-oct',
         'Cuenta ADC12 act_<ID_CUENTA> · campaña RT | Linfático - Most Aware %s' % PLAN['_cbo']['RT'],
         'Página Marca2 + IG · destino PDP /products/marca2-pdp-nueva (CTA Comprar) · público %s' % ('mujeres' if a.get('generos') == [2] else 'abierto'),
         'Adset: %s · %s' % (h['adset_name'], h['adset_id'])]
    for nombre, x in h['ads'].items():
        L.append('%s → ad %s · creative %s' % (nombre, x['ad_id'], x['creative_id']))
    L.append('utm_campaign=marca2_b%d' % a['batch'])
    print('—— %s\n%s' % (tarea, '\n'.join(L)))
    if SECO: continue
    api('POST', 'task/%s/comment' % tarea, {'comment_text': '\n'.join(L), 'notify_all': False})
    api('PUT', 'task/%s' % tarea, {'status': 'testeando'})
    print('   comentado y a «testeando»')

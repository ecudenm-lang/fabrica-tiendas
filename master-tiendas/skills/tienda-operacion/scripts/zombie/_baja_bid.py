# -*- coding: utf-8 -*-
"""Cambia el techo (bid_amount, centavos USD) de TODOS los adsets de «Marca1 · ZOMBIE · MX».
  python _baja_bid.py 1500   → $15 por adset
"""
import io, json, sys, time, urllib.error, urllib.parse, urllib.request, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
T = os.environ['META_TOKEN']  # SECRETO: antes leía secrets\\meta-marca3-token.txt
ZOMBIE = '123456789012345678'
NUEVO = int(sys.argv[1])


def g(p, **q):
    q['access_token'] = T
    return json.loads(urllib.request.urlopen('https://graph.facebook.com/v21.0/%s?%s' % (p, urllib.parse.urlencode(q)), timeout=120).read())


def post(p, campos):
    data = urllib.parse.urlencode({**campos, 'access_token': T}).encode()
    for _ in range(5):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request('https://graph.facebook.com/v21.0/' + p, data=data, method='POST'), timeout=120).read())
        except urllib.error.HTTPError as e:
            crudo = e.read().decode('utf-8', 'replace')
            if e.code in (429, 500, 503) or '"code":17' in crudo.replace(' ', '') or '(#613)' in crudo:
                print('   espera 60 s', crudo[:120]); time.sleep(60); continue
            raise RuntimeError(crudo[:600])
    raise RuntimeError('reintentos agotados')


adsets = g(ZOMBIE + '/adsets', fields='name,effective_status,bid_amount', limit=200)['data']
for a in adsets:
    antes = a.get('bid_amount')
    if str(antes) != str(NUEVO):
        post(a['id'], {'bid_amount': NUEVO})
    print('%-14s %s → %s  %s' % (a['effective_status'], antes, NUEVO, a['name']), flush=True)
    time.sleep(0.5)
print('\nverificación:')
for a in g(ZOMBIE + '/adsets', fields='name,bid_amount', limit=200)['data']:
    if str(a.get('bid_amount')) != str(NUEVO):
        print('  NO QUEDÓ:', a['name'], a.get('bid_amount'))
print('ok', len(adsets), 'adsets')

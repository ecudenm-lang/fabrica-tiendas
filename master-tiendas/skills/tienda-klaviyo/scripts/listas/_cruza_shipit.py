# -*- coding: utf-8 -*-
"""13-nov: cruza los pedidos «no enviados» de Shopify (no_enviados.json) con los envíos de Shipit.
Credenciales SOLO por variables de entorno (no se guardan): SHIPIT_EMAIL, SHIPIT_TOKEN.
  python _cruza_shipit.py   → shipit_envios.json + cruce_shipit.csv + resumen"""
import os, io, sys, json, csv, time, urllib.request
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
AQUI = os.path.dirname(os.path.abspath(__file__))
H = {'Content-Type': 'application/json', 'Accept': 'application/vnd.shipit.v4',
     'X-Shipit-Email': os.environ['SHIPIT_EMAIL'], 'X-Shipit-Access-Token': os.environ['SHIPIT_TOKEN']}
DESDE = '2026-11-05'
envios = []; pag = 1
while True:
    for intento in range(4):
        try:
            d = json.loads(urllib.request.urlopen(urllib.request.Request('https://ejemplo.com' % pag, headers=H), timeout=60).read()); break
        except Exception as e:
            print('  reintento', pag, e); time.sleep(3)
    s = d.get('shipments') or []
    if pag == 1: print('total en Shipit:', d.get('total'))
    if not s: break
    envios += [{k: x.get(k) for k in ('id', 'reference', 'status', 'sub_status', 'courier_status', 'courier_for_client', 'tracking_number',
                                      'created_at', 'operation_date', 'estimated_delivery', 'label_printed', 'is_returned', 'email', 'destiny')} for x in s]
    viejo = min(x['created_at'] for x in s)
    if pag % 10 == 0: print('  pág', pag, len(envios), viejo[:10])
    if viejo[:10] < DESDE: break
    pag += 1; time.sleep(0.3)
json.dump(envios, io.open(os.path.join(AQUI, 'shipit_envios.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('envíos bajados:', len(envios), '· desde', min(x['created_at'] for x in envios)[:10])
print('estados Shipit:', dict(Counter(x['status'] for x in envios).most_common()))

ref = {}
for x in envios:
    r = (x['reference'] or '').strip().upper()
    if r and (r not in ref or x['created_at'] > ref[r]['created_at']): ref[r] = x
ped = [p for p in json.load(io.open(os.path.join(AQUI, 'no_enviados.json'), encoding='utf-8')) if p['pago'] == 'paid' and p['fecha'] >= '2026-11-06']
print('\npedidos de la lista:', len(ped), '· ejemplo nombre Shopify', ped[0]['pedido'], '· ejemplo ref Shipit', next(iter(ref)))
filas = []; c = Counter()
for p in ped:
    s = ref.get(p['pedido'].strip().upper())
    est = s['status'] if s else 'NO_ESTA_EN_SHIPIT'
    c[est] += 1
    filas.append({**p, 'shipit_estado': est, 'shipit_courier_estado': (s or {}).get('courier_status') or '', 'courier': (s or {}).get('courier_for_client') or '',
                  'tracking': (s or {}).get('tracking_number') or '', 'shipit_creado': ((s or {}).get('created_at') or '')[:16], 'etiqueta_impresa': (s or {}).get('label_printed')})
print('\nCRUCE (pedidos de la lista → estado en Shipit):')
for k, v in c.most_common(): print('  %-22s %d' % (k, v))
with io.open(os.path.join(AQUI, 'cruce_shipit.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(filas[0].keys())); w.writeheader(); w.writerows(sorted(filas, key=lambda x: x['fecha']))
print('por fecha de pedido × estado:')
t = Counter((p['fecha'], p['shipit_estado']) for p in filas)
for f_ in sorted({p['fecha'] for p in filas}):
    print('  ', f_, {k: v for (ff, k), v in t.items() if ff == f_})

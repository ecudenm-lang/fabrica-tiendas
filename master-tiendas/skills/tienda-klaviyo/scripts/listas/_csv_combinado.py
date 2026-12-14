# -*- coding: utf-8 -*-
"""13-nov: CSV para Klaviyo = (A) pedidos pagados sin etiqueta en Shipit (no_enviados.json, desde 06-nov)
+ (B) envíos de Shipit en «in_preparation» (etiqueta hecha, sin retiro del courier) de shipit_envios.json.
Nombres de B desde Shopify. Columna estado_envio: sin_etiqueta | etiquetado_esperando_retiro."""
import sys, os, io, json, csv, re, shutil
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\apify\marca2\chile\scripts'); import _cl
AQUI = os.path.dirname(os.path.abspath(__file__))
shop, tok = _cl.token()
A = [x for x in json.load(io.open(os.path.join(AQUI, 'no_enviados.json'), encoding='utf-8')) if x['pago'] == 'paid' and x['fecha'] >= '2026-11-06']
B = [x for x in json.load(io.open(os.path.join(AQUI, 'shipit_envios.json'), encoding='utf-8')) if x['status'] == 'in_preparation']
# pedidos Shopify recientes (nombre → cliente)
info = {}; since = 0
base = 'orders.json?status=any&limit=250&created_at_min=2026-10-25T00:00:00-03:00&fields=id,name,email,created_at,customer,shipping_address,cancelled_at,financial_status'
while True:
    r = _cl.rest(shop, tok, base + '&since_id=%d' % since)['orders']
    if not r: break
    for o in r: info[o['name'].upper()] = o
    since = max(o['id'] for o in r)
    if len(r) < 250: break
print('pedidos Shopify leídos:', len(info))
gente = defaultdict(lambda: {'estados': set(), 'pedidos': [], 'nombre': '', 'apellido': '', 'region': '', 'fecha': '9999', 'courier': [], 'tracking': []})
for x in A:
    g = gente[x['email']]; g['estados'].add('sin_etiqueta'); g['pedidos'].append(x['pedido'])
    g['nombre'] = g['nombre'] or x['nombre']; g['apellido'] = g['apellido'] or x['apellido']; g['region'] = g['region'] or x['region']; g['fecha'] = min(g['fecha'], x['fecha'])
sinmatch = 0; cancel = 0
for s in B:
    ref = re.sub(r'\.\d+L$', '', (s['reference'] or '').strip().upper()); ref = re.sub(r'^(R-|D)', '', ref).replace('R-#', '#')
    o = info.get(ref)
    if o and o.get('cancelled_at'): cancel += 1; continue
    em = ((o or {}).get('email') or s.get('email') or '').strip().lower()
    if not re.match(r'[^@\s]+@[^@\s]+\.[^@\s]+$', em): sinmatch += 1; continue
    c = (o or {}).get('customer') or {}; sa = (o or {}).get('shipping_address') or {}
    g = gente[em]; g['estados'].add('etiquetado_esperando_retiro'); g['pedidos'].append(s['reference'])
    g['nombre'] = g['nombre'] or c.get('first_name') or sa.get('first_name') or ''; g['apellido'] = g['apellido'] or c.get('last_name') or sa.get('last_name') or ''
    g['region'] = g['region'] or sa.get('province') or ''
    if o: g['fecha'] = min(g['fecha'], o['created_at'][:10])
    g['courier'].append(s['courier_for_client'] or ''); g['tracking'].append(s['tracking_number'] or '')
print('in_preparation sin email:', sinmatch, '· cancelados en Shopify (fuera):', cancel)
from collections import Counter
cnt = Counter('+'.join(sorted(g['estados'])) for g in gente.values()); print('personas por estado:', dict(cnt))
out = os.path.join(AQUI, 'klaviyo_esperando_envio_13nov.csv')
with io.open(out, 'w', encoding='utf-8', newline='') as fh:
    w = csv.writer(fh); w.writerow(['Email', 'First Name', 'Last Name', 'estado_envio', 'pedido', 'fecha_pedido', 'courier', 'tracking', 'region'])
    for em in sorted(gente):
        g = gente[em]
        est = 'sin_etiqueta' if 'sin_etiqueta' in g['estados'] else 'etiquetado_esperando_retiro'
        w.writerow([em, g['nombre'].strip().title(), g['apellido'].strip().title(), est, ' '.join(dict.fromkeys(g['pedidos'])),
                    '' if g['fecha'] == '9999' else g['fecha'], ' '.join(dict.fromkeys(filter(None, g['courier']))), ' '.join(filter(None, g['tracking'])), g['region']])
print('filas:', len(gente))
dst = os.path.expanduser(r'~\Downloads\klaviyo_esperando_envio_13nov.csv'); shutil.copy(out, dst); print(dst)

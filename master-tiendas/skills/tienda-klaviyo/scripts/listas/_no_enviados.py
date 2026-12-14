# -*- coding: utf-8 -*-
"""13-nov: pedidos de Marca2 CL que NO han sido enviados (sin fulfillment o parcial, no cancelados).
Guarda no_enviados.json y no_enviados.csv con email, nombre, pedido, fecha, estado de pago."""
import sys, os, io, json, csv, re
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\apify\marca2\chile\scripts'); import _cl
AQUI = os.path.dirname(os.path.abspath(__file__))
shop, tok = _cl.token()
campos = 'id,name,created_at,email,contact_email,phone,financial_status,fulfillment_status,cancelled_at,closed_at,total_price,customer,shipping_address,tags'
url = 'orders.json?status=open&fulfillment_status=unshipped&limit=250&fields=' + campos
todos = []
# paginación por since_id (REST)
since = 0
while True:
    r = _cl.rest(shop, tok, url + '&since_id=%d' % since)['orders']
    if not r: break
    todos += r; since = max(o['id'] for o in r)
    if len(r) < 250: break
url2 = 'orders.json?status=open&fulfillment_status=partial&limit=250&fields=' + campos
todos += _cl.rest(shop, tok, url2)['orders']
todos = [o for o in todos if not o.get('cancelled_at')]
print('pedidos abiertos sin enviar (o parcial):', len(todos))
print('por estado de pago:', dict(Counter(o['financial_status'] for o in todos)))
print('por fulfillment:', dict(Counter(o['fulfillment_status'] for o in todos)))
print('por mes-día de creación:', dict(sorted(Counter(o['created_at'][:10] for o in todos).items())))
filas = []
for o in todos:
    em = (o.get('email') or o.get('contact_email') or '').strip().lower()
    c = o.get('customer') or {}; sa = o.get('shipping_address') or {}
    filas.append({'email': em, 'nombre': (c.get('first_name') or sa.get('first_name') or ''), 'apellido': (c.get('last_name') or sa.get('last_name') or ''),
                  'telefono': o.get('phone') or sa.get('phone') or c.get('phone') or '', 'pedido': o['name'], 'fecha': o['created_at'][:10],
                  'pago': o['financial_status'], 'envio': o['fulfillment_status'] or 'unfulfilled', 'total': o['total_price'],
                  'region': sa.get('province') or '', 'tags': o.get('tags') or ''})
sin = [f for f in filas if not re.match(r'[^@\s]+@[^@\s]+\.[^@\s]+$', f['email'])]
print('sin email válido:', len(sin), [f['pedido'] for f in sin][:20])
emails = sorted({f['email'] for f in filas if f not in sin})
print('emails únicos:', len(emails))
json.dump(filas, io.open(os.path.join(AQUI, 'no_enviados.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
with io.open(os.path.join(AQUI, 'no_enviados.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(filas[0].keys())); w.writeheader(); w.writerows(sorted(filas, key=lambda x: x['fecha']))
print('más viejo:', min(f['fecha'] for f in filas), '· más nuevo:', max(f['fecha'] for f in filas))

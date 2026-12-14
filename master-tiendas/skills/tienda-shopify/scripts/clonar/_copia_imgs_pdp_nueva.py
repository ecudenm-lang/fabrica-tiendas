# -*- coding: utf-8 -*-
"""Copia la galería del producto principal («Gotas MARCA2® -  Suplemento Alimenticio», 1234567890123) al de la
PDP nueva («…Alimenticio.» con punto, 1234567890123, handle marca2-pdp-nueva). Comparte los MISMOS archivos
(fileUpdate referencesToAdd: no duplica nada en Files) y deja el mismo orden. Repetible."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cl
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ORIG, DEST = 'gid://shopify/Product/1234567890', 'gid://shopify/Product/1234567890'
Q = 'query($id:ID!){product(id:$id){media(first:100){nodes{id}}}}'
s, t = _cl.token()
med = lambda pid: [m['id'] for m in _cl.gql(s, t, Q, {'id': pid})['data']['product']['media']['nodes']]
orig, dest = med(ORIG), med(DEST)
faltan = [m for m in orig if m not in dest]
print('original %d · destino %d · faltan %d' % (len(orig), len(dest), len(faltan)))
if faltan:
    r = _cl.gql(s, t, '''mutation($f:[FileUpdateInput!]!){fileUpdate(files:$f){files{id} userErrors{field message code}}}''',
                {'f': [{'id': m, 'referencesToAdd': [DEST]} for m in faltan]})
    print(r['data']['fileUpdate']['userErrors'] or 'agregadas')
    time.sleep(3)
dest = med(DEST)
movs = [{'id': m, 'newPosition': str(i)} for i, m in enumerate(orig) if m in dest]
r = _cl.gql(s, t, '''mutation($id:ID!,$m:[MoveInput!]!){productReorderMedia(id:$id,moves:$m){job{id} mediaUserErrors{message}}}''', {'id': DEST, 'm': movs})
print('orden', r['data']['productReorderMedia']['mediaUserErrors'] or 'ok')
time.sleep(4)
print('destino ahora:', med(DEST) == orig + [m for m in med(DEST) if m not in orig], len(med(DEST)))

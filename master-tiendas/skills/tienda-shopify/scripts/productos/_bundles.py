# -*- coding: utf-8 -*-
"""Monta los tres packs de Marca4 como variantes nativas de Shopify.

POR QUE VARIANTES Y NO KACHING
  Kaching se configura en su propio panel y desde la API no se toca. Las variantes nativas
  hacen el trabajo hoy —se ven, se compran y se miden— y cuando se monte Kaching se pone
  encima sin perder nada.

LA LOGICA DE LA OFERTA, Y NO ES UN DESCUENTO
  Un frasco dura un mes (el material de MX declara «paquete de 4 frascos, para 3-6 meses de
  uso»). La garantia es de 90 dias. Con un solo frasco no se llega ni a la mitad del plazo
  que uno tiene para decidir; el 2+1 da **exactamente los tres meses de la garantia** y los
  dos frascos extra no se pagan. Es el mismo mecanismo del ajo: un pouch = 30 dias,
  garantia 60, el segundo gratis cubre la prueba entera.

EL `compare_at_price` ES EL PRECIO REAL DE ESOS FRASCOS SUELTOS
  3 x 29.990 = 89.970 y 5 x 29.990 = 149.950. No es un precio inflado para fingir descuento:
  es lo que costarian comprados de uno en uno.
"""
import io
import json
import os
import sys
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

CREDS = os.path.expanduser('~/shopify_data/creds.json')  # MARCA: shopify.creds
PRODUCTO = 12345678901234  # MARCA: shopify.producto_id
API = '2025-01'
UNIDAD = 29990

PACKS = [
    ('1 frasco · 1 mes', 1, 29990, None, 'VP-10ML-1'),
    ('2+1 · 3 frascos · 3 meses', 3, 59990, UNIDAD * 3, 'VP-10ML-3'),
    ('3+2 · 5 frascos · 5 meses', 5, 89990, UNIDAD * 5, 'VP-10ML-5'),
]

LOGICA = u"""
<h3>Cuánto necesitas</h3>
<p>Un frasco rinde alrededor de un mes. La garantía es de <strong>90 días</strong>, así que
con un solo frasco no alcanzas ni la mitad del plazo que tienes para decidir.</p>
<ul>
<li><strong>2+1</strong> — pagas dos frascos y te llevas tres. Son los tres meses completos
de la garantía, y los dos extra no los pagas.</li>
<li><strong>3+2</strong> — pagas tres y te llevas cinco. La luteína no se acumula de un mes
para otro: cinco meses seguidos es lo que de verdad se parece a una rutina.</li>
</ul>
"""


def token():
    c = json.load(io.open(CREDS, encoding='utf-8'))
    d = urllib.parse.urlencode({'client_id': c['client_id'],
                                'client_secret': c['client_secret'],
                                'grant_type': 'client_credentials'}).encode()
    r = urllib.request.urlopen(urllib.request.Request(
        'https://%s/admin/oauth/access_token' % c['shop'], data=d), timeout=30)
    return c['shop'], json.loads(r.read())['access_token']


def pide(shop, tok, ruta, datos=None, metodo=None):
    req = urllib.request.Request(
        'https://%s/admin/api/%s/%s' % (shop, API, ruta),
        data=json.dumps(datos).encode('utf-8') if datos is not None else None,
        method=metodo,
        headers={'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=90).read())


def main():
    shop, tok = token()
    actual = pide(shop, tok, 'products/%s.json' % PRODUCTO)['product']

    variantes = []
    for titulo, frascos, precio, tachado, sku in PACKS:
        v = {'option1': titulo, 'price': '%d.00' % precio, 'sku': sku,
             'inventory_management': None, 'requires_shipping': True,
             'weight': 60 * frascos, 'weight_unit': 'g'}
        if tachado:
            v['compare_at_price'] = '%d.00' % tachado
        variantes.append(v)

    cuerpo = actual['body_html']
    if 'Cuánto necesitas' not in cuerpo:
        # La logica va justo despues del modo de empleo, antes de la tabla de ingredientes.
        marca = '<h3>Qué lleva</h3>'
        cuerpo = cuerpo.replace(marca, LOGICA.strip() + '\n\n' + marca) if marca in cuerpo \
            else cuerpo + LOGICA

    r = pide(shop, tok, 'products/%s.json' % PRODUCTO,
             {'product': {'id': PRODUCTO, 'body_html': cuerpo,
                          'options': [{'name': 'Pack'}], 'variants': variantes}},
             metodo='PUT')['product']

    print('producto %s · %s' % (r['id'], r['status']))
    print('opcion: %s' % r['options'][0]['name'])
    for v in r['variants']:
        ahorro = ''
        if v.get('compare_at_price'):
            a = float(v['compare_at_price']) - float(v['price'])
            ahorro = '  ahorra $%s (%d%%)' % (
                '{:,.0f}'.format(a).replace(',', '.'),
                round(a / float(v['compare_at_price']) * 100))
        print('  %-30s $%-9s %s%s' % (
            v['title'], '{:,.0f}'.format(float(v['price'])).replace(',', '.'),
            ('antes $%s' % '{:,.0f}'.format(float(v['compare_at_price'])).replace(',', '.'))
            if v.get('compare_at_price') else '', ahorro))
    print()
    print('https://%s/admin/products/%s' % (shop, PRODUCTO))


if __name__ == '__main__':
    main()

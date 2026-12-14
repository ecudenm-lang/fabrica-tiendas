# -*- coding: utf-8 -*-
"""Devuelve el producto a UNA sola variante: los packs van en Kaching, no en el producto.

POR QUE
  Kaching monta sus ofertas sobre un producto de variante unica. Si el producto ya trae
  variantes «2+1» y «3+2», Kaching acaba ofreciendo packs sobre packs y el carrito suma mal.
  Los tres precios siguen decididos —29.990 / 59.990 / 89.990— pero viven en Kaching.

QUE SE QUEDA
  La seccion «Cuanto necesitas» de la descripcion. No describe variantes: explica **por que**
  el 2+1 es la opcion sensata (un frasco dura un mes, la garantia son 90 dias). Es el
  argumento que hace que el bundle de Kaching se entienda cuando aparezca, y sin el la
  oferta se lee como un descuento cualquiera.
"""
import io
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

CREDS = os.path.expanduser('~/shopify_data/creds.json')  # MARCA: shopify.creds
PRODUCTO = 12345678901234  # MARCA: shopify.producto_id
API = '2025-01'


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
    try:
        return json.loads(urllib.request.urlopen(req, timeout=90).read())
    except urllib.error.HTTPError as e:
        print('HTTP %s -> %s' % (e.code, e.read().decode('utf-8', 'replace')[:400]))
        raise


def main():
    shop, tok = token()
    antes = pide(shop, tok, 'products/%s.json' % PRODUCTO)['product']
    print('antes: %d variantes' % len(antes['variants']))
    for v in antes['variants']:
        print('   %-30s $%s' % (v['title'], v['price']))

    r = pide(shop, tok, 'products/%s.json' % PRODUCTO, {'product': {
        'id': PRODUCTO,
        'options': [{'name': 'Title', 'values': ['Default Title']}],
        'variants': [{
            'option1': 'Default Title',
            'price': '29990.00',
            'sku': 'VP-10ML',
            'inventory_management': None,
            'requires_shipping': True,
            'weight': 60, 'weight_unit': 'g',
        }],
    }}, metodo='PUT')['product']

    print()
    print('ahora: %d variante' % len(r['variants']))
    for v in r['variants']:
        print('   %-30s $%-10s sku %s' % (v['title'], v['price'], v['sku']))
    print()
    print('los packs 2+1 y 3+2 quedan para Kaching')


if __name__ == '__main__':
    main()

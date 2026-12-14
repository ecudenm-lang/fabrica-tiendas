# -*- coding: utf-8 -*-
"""Dos correcciones de idioma en la compra: «carro» -> «carrito» y «You save» -> «Ahorras».

1 · EL BOTON, en DOS sitios
  El texto no esta en un solo lugar: vive en dos settings distintos de la plantilla, y si
  se cambia uno solo la pagina queda diciendo dos cosas.
    · `sticky_add_to_cart_t3Rgf9.settings.button_text`        -> la barra flotante
    · `main.blocks.add_to_cart_Kr8rKx.settings.button_text_override` -> el buy box
  Los dos pasan a **AGREGAR AL CARRITO**.

2 · EL «YOU SAVE» DEL DRAWER, y por que no se traduce a secas
  Esta en `sections/cart-drawer.liquid`, que es una seccion del TEMA y la comparten todos
  los mercados — incluidos los que siguen en ingles (/en-uk del ajo, USA latino). Escribir
  «Ahorras» ahi deja el drawer en espanol para un comprador britanico.

  Se gatea por locale, que es el patron que este tema ya usa en otro sitio
  (`bz_enuk_colors` va con `{% if request.locale.iso_code contains 'en' %}`):
  espanol ve «Ahorras», el resto sigue viendo «You save». Asi no hay que tocar el tema
  global ni duplicar la seccion.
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
TEMA = 123456789012  # MARCA: shopify.tema_id (mejor: el tema publicado, ver conexion/_cl.py tema_main)
API = '2025-01'
PDP = 'templates/product.marca4.json'
DRAWER = 'sections/cart-drawer.liquid'

NUEVO_BOTON = 'AGREGAR AL CARRITO'
VIEJO_SAVE = '<span> You save </span>'
NUEVO_SAVE = ("<span>{% if request.locale.iso_code contains 'es' %}"
              "Ahorras{% else %}You save{% endif %}</span>")


def token():
    c = json.load(io.open(CREDS, encoding='utf-8'))
    d = urllib.parse.urlencode({'client_id': c['client_id'],
                                'client_secret': c['client_secret'],
                                'grant_type': 'client_credentials'}).encode()
    r = urllib.request.urlopen(urllib.request.Request(
        'https://%s/admin/oauth/access_token' % c['shop'], data=d), timeout=30)
    return c['shop'], json.loads(r.read())['access_token']


def asset(shop, tok, key, valor=None):
    base = 'https://%s/admin/api/%s/themes/%s/assets.json' % (shop, API, TEMA)
    if valor is None:
        req = urllib.request.Request(base + '?asset[key]=' + urllib.parse.quote(key),
                                     headers={'X-Shopify-Access-Token': tok})
        return json.loads(urllib.request.urlopen(req, timeout=120).read())['asset']['value']
    req = urllib.request.Request(
        base, data=json.dumps({'asset': {'key': key, 'value': valor}}).encode('utf-8'),
        method='PUT',
        headers={'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=180).read())
    except urllib.error.HTTPError as e:
        print('HTTP %s -> %s' % (e.code, e.read().decode('utf-8', 'replace')[:400]))
        raise


def main():
    shop, tok = token()

    # 1 · el boton, en los dos sitios
    d = json.loads(asset(shop, tok, PDP))
    S = d['sections']
    S['sticky_add_to_cart_t3Rgf9']['settings']['button_text'] = NUEVO_BOTON
    S['main']['blocks']['add_to_cart_Kr8rKx']['settings']['button_text_override'] = NUEVO_BOTON
    crudo = json.dumps(d, ensure_ascii=False, indent=2)
    json.loads(crudo)
    if 'AGREGAR AL CARRO"' in crudo:
        raise SystemExit('queda algun "AL CARRO" suelto, no se publica')
    asset(shop, tok, PDP, crudo)
    print('  sticky y buy box -> %s' % NUEVO_BOTON)

    # 2 · el drawer, gateado por idioma
    v = asset(shop, tok, DRAWER)
    if NUEVO_SAVE in v:
        print('  el drawer ya estaba puesto')
        return
    if v.count(VIEJO_SAVE) != 1:
        raise SystemExit('esperaba 1 «You save» y hay %d — no se toca' % v.count(VIEJO_SAVE))
    v = v.replace(VIEJO_SAVE, NUEVO_SAVE, 1)
    asset(shop, tok, DRAWER, v)
    print('  drawer -> «Ahorras» en español, «You save» en el resto')


if __name__ == '__main__':
    main()

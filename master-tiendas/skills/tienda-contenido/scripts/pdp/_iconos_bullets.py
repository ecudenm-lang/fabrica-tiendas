# -*- coding: utf-8 -*-
"""Cambia los SVG de los cuatro bullets del buy box: eran los del ajo.

EL FALLO
  Los iconos del `benefits_grid` no son un campo de imagen ni un nombre: son **SVG
  embebidos a pelo** en `benefit_N_custom_icon`. Al reescribir los TEXTOS a beneficios de
  vista, los dibujos siguieron siendo los del ajo — un corazon, una gota de colesterol —
  junto a frases sobre la macula. Un icono que no coincide con su texto es peor que no
  tener icono: el lector nota el pegote.

LOS CUATRO, dibujados para lo que dice cada linea
  · nitidez      -> ojo abierto con destello
  · deterioro    -> ojo dentro de un escudo
  · cristalino   -> lente en corte con su reflejo
  · macula       -> circulo de la retina con el punto de la macula marcado

Trazo de 1.7 px, `currentColor` para que herede el verde del tema, y `viewBox 0 0 24 24`
como los originales para no romper el encaje.

TRAMPA (4-sep): los checkbox del schema son BOOLEANOS. La primera version escribio la
cadena 'True' y Shopify la normalizo a false: los SVG quedaron guardados pero apagados, y
el tema pintaba el icono por defecto en los cuatro. Van `True`/`False` de Python.
"""
import io
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

CREDS = os.path.expanduser('~/shopify_data/creds.json')
TEMA = 123456789012
API = '2025-01'
PDP = 'templates/product.marca4.json'

BASE = ('<svg xmlns="https://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" '
        'fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
        'stroke-linejoin="round">%s</svg>')

ICONOS = [
    # 1 · vision mas nitida: ojo abierto + destello
    '<path d="M1.8 12s3.6-6.4 10.2-6.4S22.2 12 22.2 12s-3.6 6.4-10.2 6.4S1.8 12 1.8 12Z"/>'
    '<circle cx="12" cy="12" r="2.6"/>'
    '<path d="M19.2 4.6l.7 1.7 1.7.7-1.7.7-.7 1.7-.7-1.7-1.7-.7 1.7-.7Z"/>',
    # 2 · combate el deterioro: ojo dentro de un escudo
    '<path d="M12 2.4 4.6 5.3v5.5c0 4.6 3.1 8.9 7.4 10.8 4.3-1.9 7.4-6.2 7.4-10.8V5.3Z"/>'
    '<path d="M7.6 11.4s1.9-3 4.4-3 4.4 3 4.4 3-1.9 3-4.4 3-4.4-3-4.4-3Z"/>'
    '<circle cx="12" cy="11.4" r="1.2"/>',
    # 3 · protege el cristalino: lente en corte con reflejo
    '<path d="M12 4.2c4.4 0 7.6 3.4 7.6 7.8s-3.2 7.8-7.6 7.8-7.6-3.4-7.6-7.8S7.6 4.2 12 4.2Z"/>'
    '<path d="M8.4 8.4c1.4-1.3 3-1.9 4.6-1.8"/>'
    '<path d="M6.6 12.4c.2 2.6 2 4.6 4.3 5"/>',
    # 4 · salud macular: retina con la macula marcada
    '<circle cx="12" cy="12" r="8.6"/>'
    '<circle cx="12" cy="12" r="2.9"/>'
    '<circle cx="12" cy="12" r="0.9" fill="currentColor" stroke="none"/>'
    '<path d="M12 3.4v1.6M12 19v1.6M3.4 12H5M19 12h1.6"/>',
]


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
        return json.loads(urllib.request.urlopen(req, timeout=90).read())['asset']['value']
    req = urllib.request.Request(
        base, data=json.dumps({'asset': {'key': key, 'value': valor}}).encode('utf-8'),
        method='PUT',
        headers={'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=120).read())
    except urllib.error.HTTPError as e:
        print('HTTP %s -> %s' % (e.code, e.read().decode('utf-8', 'replace')[:300]))
        raise


def main():
    shop, tok = token()
    d = json.loads(asset(shop, tok, PDP))
    bg = d['sections']['main']['blocks']['benefits_grid_U6wiqL']['settings']
    for i, cuerpo in enumerate(ICONOS, 1):
        bg['benefit_%d_custom_icon' % i] = BASE % cuerpo
        bg['benefit_%d_use_custom_icon' % i] = True   # BOOLEANO: el checkbox convierte la cadena 'True' en False
        bg['benefit_%d_use_image' % i] = False
        print('  icono %d -> %s' % (i, bg['benefit_%d_text' % i]))
    crudo = json.dumps(d, ensure_ascii=False, indent=2)
    json.loads(crudo)
    asset(shop, tok, PDP, crudo)
    print('4 iconos del buy box reemplazados')


if __name__ == '__main__':
    main()

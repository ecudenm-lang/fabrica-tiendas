# -*- coding: utf-8 -*-
"""Rebrandea el tema de la tienda a Marca4: paleta del producto y textos de marca.

DE DONDE SALE LA PALETA
  Del envase. El verde no se elige: se copia del carton, que es lo que el comprador ve en
  los 53 videos y en las 40 fotos. Si el sitio va de otro verde, el envase parece de otra
  marca.

LO QUE HABIA
  El tema venia de canela y de Marca2: marron `#a05c3d`, dorado `#b6974c`, azul `#1773b0`,
  rosa `#f42e75` y un `brand_headline` que decia «Marca2 CL». Todo eso se sustituye.

OJO
  El tema lo comparten el ajo y la canela. Esto es un rebranding TOTAL pedido por el
  usuario —Marca3 se da por muerto— asi que se cambia el global. El backup completo
  esta en `backup_tema/` y se restaura con `--revertir`.
"""
import io
import json
import os
import sys
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

CREDS = os.path.expanduser('~/shopify_data/creds.json')  # MARCA: shopify.creds
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMA = 123456789012  # MARCA: shopify.tema_id (mejor: el tema publicado, ver conexion/_cl.py tema_main)
API = '2025-01'

# La paleta, sacada del carton
VERDE = '#0E5348'        # el verde del envase
VERDE_OSC = '#0A3F36'    # sombra / borde inferior de boton
VERDE_CLA = '#177A69'    # hover
NARANJA = '#E8901A'      # calendula, solo como acento
TINTA = '#12211E'
GRIS = '#3A524D'

# ajuste -> valor nuevo. Solo lo que es de marca; lo estructural no se toca.
CAMBIOS = {
    'brand_headline': 'Marca4',
    # botones globales
    'global_button_background_color': VERDE,
    'global_button_bottom_border_color': VERDE_OSC,
    'global_button_border_color': VERDE,
    'global_button_hover_bg_color': VERDE_CLA,
    'global_button_hover_text_color': '#ffffff',
    'global_button_text_color_primary': '#ffffff',
    # secciones
    'global_section_accent_1_color': VERDE,
    'global_section_accent_2_color': NARANJA,
    'global_section_button_color': VERDE,
    'global_section_button_text_color': '#ffffff',
    'global_section_gradient_color_1': VERDE,
    'global_section_gradient_color_2': VERDE_CLA,
    'global_section_text_color': GRIS,
    # navegacion
    'nav_button_border_color': VERDE,
    'nav_button_icon_color': VERDE,
    'nav_button_icon_color_hover': VERDE_CLA,
    # carrito
    'cart_drawer_accent_color': VERDE,
    'cart_drawer_primary_text_color': TINTA,
    'cart_drawer_fs_icon_active_color': VERDE,
    'cart_drawer_fs_icon_default_color': VERDE_CLA,
    'cart_drawer_progress_active_color': '#BFE3DA',
    'cart_drawer_progress_active_icon_fill_color': VERDE,
    'cart_drawer_discount_bg_color': '#EAF5F1',
    'cart_drawer_discount_icon_color': VERDE,
    'cart_drawer_discount_text_color': VERDE,
    # upsell
    'upsell_button_bg_color': VERDE,
    'upsell_title_color': TINTA,
    'upsell_description_color': GRIS,
    'upsell_variant_text_color': GRIS,
    # banda de prueba social y de descuento
    'social_proof_bg_color': VERDE,
    'social_proof_text_color': '#ffffff',
    'social_proof_icon_color': '#ffffff',
    'discount_banner_gradient_start_color': VERDE_OSC,
    'discount_banner_gradient_end_color': VERDE,
    'discount_banner_text_color': '#ffffff',
}

# Los esquemas de color: solo los que llevaban un color de otra marca.
ESQUEMAS = {
    'scheme-1': {'text': VERDE, 'button': VERDE, 'button_label': '#ffffff'},
    'scheme-5': {'background': VERDE, 'text': '#ffffff', 'button': '#ffffff',
                 'button_label': VERDE},
}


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
        req = urllib.request.Request(base + '?asset[key]=' + key,
                                     headers={'X-Shopify-Access-Token': tok})
        return json.loads(urllib.request.urlopen(req, timeout=90).read())['asset']['value']
    req = urllib.request.Request(
        base, data=json.dumps({'asset': {'key': key, 'value': valor}}).encode('utf-8'),
        method='PUT',
        headers={'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=120).read())


def main():
    shop, tok = token()

    if '--revertir' in sys.argv:
        v = io.open(os.path.join(RAIZ, 'backup_tema', 'config_settings_data.json'),
                    encoding='utf-8').read()
        asset(shop, tok, 'config/settings_data.json', v)
        print('revertido desde el backup')
        return

    d = json.loads(asset(shop, tok, 'config/settings_data.json'))
    cur = d['current']

    tocados = 0
    for k, v in CAMBIOS.items():
        if cur.get(k) != v:
            print('  %-42s %-12s -> %s' % (k, str(cur.get(k))[:12], v))
            cur[k] = v
            tocados += 1

    for nombre, ajustes in ESQUEMAS.items():
        sc = cur.get('color_schemes', {}).get(nombre)
        if not sc:
            continue
        for k, v in ajustes.items():
            if sc['settings'].get(k) != v:
                print('  %-42s %-12s -> %s' % (nombre + '.' + k,
                                               str(sc['settings'].get(k))[:12], v))
                sc['settings'][k] = v
                tocados += 1

    asset(shop, tok, 'config/settings_data.json',
          json.dumps(d, ensure_ascii=False, indent=2))
    print()
    print('%d ajustes cambiados en el tema %s' % (tocados, TEMA))


if __name__ == '__main__':
    main()

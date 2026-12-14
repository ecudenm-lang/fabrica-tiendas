# -*- coding: utf-8 -*-
"""El HOME: fuera el marrón de canela y fuera las fotos del producto viejo.

LO QUE HABIA, Y ES PEOR QUE UN PROBLEMA DE COLOR
  El rebranding del 30-ago toco los ajustes GLOBALES del tema (`settings_data.json`), pero
  el home no vive ahi: cada seccion guarda sus propios colores dentro de
  `templates/index.json`. Por eso la pagina seguia con **`#8b4513`, el marron de la canela**,
  en el titular en italica, el boton, los numeros, los ticks de la comparativa y la insignia
  de «comprador verificado».

  Y lo caro no era el color: eran las **IMAGENES**.
    · el hero era el banner del pouch **CANELA DE CEILAN de Marca3**, con «E-BOOK
      EXCLUSIVO GRATIS», sellos SIN TRANSGENICOS / SIN GLUTEN y **GARANTIA 60 DIAS** —
      cuando toda la tienda dice 90;
    · las tres fotos de resena eran gente sosteniendo pouches de **canela**, con el texto de
      la resena hablando de Marca4;
    · la seccion de cifras ilustraba con **«Una softgel al dia — Facil de tragar»** y un
      punado de capsulas marrones, que es literalmente lo contrario de lo que vende este
      producto: la PDP entera argumenta «sin pastillas».

  Una foto que contradice al texto es peor que no tener foto: el lector no la lee como un
  descuido, la lee como que le estan vendiendo otra cosa.

LO QUE ENTRA
  · Hero -> `G1_hero`, que es la pieza de galeria con la MISMA estructura que el banner que
    sustituye: producto al centro y los tres sellos en columna a la izquierda.
  · Cifras -> `G4_uso`, el modo de uso. Sustituye a las capsulas por el gesto real.
  · Resenas -> tres de las UGC de Chile, elegidas para que la persona cuadre con el nombre y
    la edad de su resena, y **evitando las tres que ya se usan de avatar en la PDP**: la
    misma cara con dos nombres distintos en la misma tienda se nota.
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
HOME = 'templates/index.json'

# El marron de canela y el rosa del ajo, a la paleta del envase.
COLORES = {
    '#8b4513': '#0E5348',      # marron canela -> verde del carton
    '#8B4513': '#0E5348',
    '#ef4a65': '#E8901A',      # rosa del ajo -> naranja calendula
    '#EF4A65': '#E8901A',
    '#fffae1': '#EAF3F0',      # crema de la insignia -> verde muy claro
    '#fff9f1': '#EAF3F0',      # fondo del resumen de estrellas
    '#007acc': '#177A69',      # azul del icono del aviso -> verde hover
}

# EL FALLO MAS CARO DEL HOME, y no era un color: el boton del hero mandaba al producto de
# CANELA. Toda la pagina embudaba al producto equivocado.
ENLACES = {
    ('new_hero_homepage', 'button_cta', 'button_link'):
        'shopify://products/marca4-spray-ocular-de-luteina',
}

IMAGENES = {
    ('new_hero_homepage', 'hero_image'): 'shopify://shop_images/G1_hero.jpg',
    ('stats_section', 'image'): 'shopify://shop_images/G4_uso.jpg',
}

# resena -> foto UGC. Se evitan ugc_02, ugc_08 y ugc_13, que son los avatares de la PDP.
RESENAS = {
    'review_linda': ('shopify://shop_images/d39b19-ugc_10.jpg', 'Patricia M., 49'),
    'review_patricia': ('shopify://shop_images/a948d9-ugc_03.jpg', 'Rosa V., 53'),
    'review_david': ('shopify://shop_images/49481a-ugc_05.jpg', 'Jorge T., 61'),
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


def recolorea(obj, cuenta):
    """Cambia los colores donde estén: settings de sección, de bloque y degradados."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, str):
                nuevo = v
                for viejo, verde in COLORES.items():
                    if viejo in nuevo:
                        nuevo = nuevo.replace(viejo, verde)
                if nuevo != v:
                    obj[k] = nuevo
                    cuenta[0] += 1
            else:
                recolorea(v, cuenta)
    elif isinstance(obj, list):
        for v in obj:
            recolorea(v, cuenta)


def main():
    shop, tok = token()
    crudo_original = asset(shop, tok, HOME)
    os.makedirs(os.path.join(os.path.dirname(__file__), '..', 'backup_tema'), exist_ok=True)
    io.open(os.path.join(os.path.dirname(__file__), '..', 'backup_tema',
                         '_index_antes.json'), 'w', encoding='utf-8').write(crudo_original)
    d = json.loads(crudo_original)
    S = d['sections']

    cuenta = [0]
    recolorea(S, cuenta)
    print('  %d valores de color cambiados (marrón canela, rosa del ajo, cremas)' % cuenta[0])

    for (sec, campo), val in IMAGENES.items():
        if sec in S:
            antes = S[sec]['settings'].get(campo)
            S[sec]['settings'][campo] = val
            print('  %-18s %s\n%s-> %s' % (sec, str(antes)[:58], ' ' * 21, val))

    for (sec, bloque, campo), val in ENLACES.items():
        b = (S[sec].get('blocks') or {}).get(bloque)
        if b:
            antes = b['settings'].get(campo)
            b['settings'][campo] = val
            print('  BOTON del hero  %s' % antes)
            print('                  -> %s' % val)

    bloques = S['reviews_carousel'].get('blocks') or {}
    for k, (img, quien) in RESENAS.items():
        if k in bloques:
            bloques[k]['settings']['review_image'] = img
            print('  reseña %-16s %-14s -> %s' % (k, quien, img.split('/')[-1]))

    salida = json.dumps(d, ensure_ascii=False, indent=2)
    json.loads(salida)
    for viejo in ('#8b4513', '#8B4513', '#ef4a65', 'marca3-c'):
        if viejo in salida:
            raise SystemExit('queda %s en el home, no se publica' % viejo)
    asset(shop, tok, HOME, salida)
    print('home publicado · copia de seguridad en backup_tema/_index_antes.json')


if __name__ == '__main__':
    main()

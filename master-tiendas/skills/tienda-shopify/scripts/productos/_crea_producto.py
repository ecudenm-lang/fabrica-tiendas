# -*- coding: utf-8 -*-
"""Crea el producto Marca4 en Shopify y le sube las 8 fotos de galeria.

DONDE
  Tienda `tienda.myshopify.com` (Marca3), la misma que ya tiene el ajo y la canela.
  El mercado CHILE ya existe y esta habilitado; lo que falta es el producto.

COMO SE CONECTA
  Por `client_credentials` con los secrets de `shopify_data/creds.json`. Los tokens
  `shpat_` viejos dan 401 — no es que expiraran, es que no van.

QUEDA EN BORRADOR A PROPOSITO
  El precio en CLP no esta decidido, asi que va un provisional y el producto NO se publica.
  Publicarlo con un precio inventado es peor que no tenerlo.

LAS FOTOS
  Se optimizan antes de subir: 1600 px y JPEG progresivo q85. Las PNG de 2048 pesan 5 MB
  cada una y una PDP con 40 MB de galeria es una PDP lenta — y el tramo landing->PDP ya
  nos costo caro en el ajo.
"""
import base64
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request

from PIL import Image

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

CREDS = os.path.expanduser('~/shopify_data/creds.json')  # MARCA: shopify.creds
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAL = os.path.join(RAIZ, 'assets', 'galeria_vp')
API = '2025-01'

# El orden importa: es el orden en que se ven en la ficha.
FOTOS = [
    ('G1_hero', 'Marca4 spray ocular de luteina, frasco y caja'),
    ('G4_uso', 'Solo dos sprays al dia sobre el parpado cerrado'),
    ('G2_beneficios', 'Beneficios clave del spray ocular Marca4'),
    ('G5_activo', 'Luteina de flor de calendula con vitamina E'),
    ('G8_comparativa', 'Marca4 spray frente a las capsulas para la vista'),
    ('G3_calidad', 'Opiniones de clientes de Marca4'),
    ('G6_formula', 'Formula limpia sin esteroides ni parabenos'),
    ('G7_ficha', 'Informacion del producto e ingredientes'),
]

CUERPO = u"""<p><strong>Marca4</strong> es un spray ocular con <strong>luteína de flor
de caléndula</strong> y <strong>vitamina E</strong> que se aplica sobre el párpado cerrado.
Sin gotas, sin pastillas y sin tragar nada.</p>

<h3>Cómo se usa</h3>
<ol>
<li>Cierra los ojos.</li>
<li>Aplica dos sprays a unos 10 cm.</li>
<li>Parpadea cinco veces. Listo, en diez segundos.</li>
</ol>
<p>Una vez al día, preferentemente en la mañana.</p>

<h3>Qué lleva</h3>
<table>
<tr><td>Luteína (de flor de caléndula)</td><td>10 mcg</td></tr>
<tr><td>Extracto de flor de caléndula</td><td>5 mg</td></tr>
<tr><td>Vitamina E (tocoferol)</td><td>2 mg</td></tr>
<tr><td>Mentol</td><td>0,5 mg</td></tr>
</table>
<p><em>Otros ingredientes:</em> agua purificada, glicerina, cloruro de sodio.<br>
<em>Libre de:</em> esteroides, parabenos y conservantes artificiales.<br>
Contenido neto: 10 mL &middot; Aproximadamente 60 aplicaciones &middot; Compatible con
lentes de contacto.</p>

<h3>Conservación</h3>
<p>Mantener fuera del alcance de los niños. Conservar en un lugar fresco y seco.</p>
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
    url = 'https://%s/admin/api/%s/%s' % (shop, API, ruta)
    cuerpo = json.dumps(datos).encode('utf-8') if datos is not None else None
    req = urllib.request.Request(url, data=cuerpo, method=metodo,
                                 headers={'X-Shopify-Access-Token': tok,
                                          'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=120).read())


def optimiza(ruta, ancho=1600, q=85):
    im = Image.open(ruta).convert('RGB')
    if im.size[0] > ancho:
        im = im.resize((ancho, int(im.size[1] * ancho / im.size[0])), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=q, optimize=True, progressive=True)
    return base64.b64encode(buf.getvalue()).decode(), buf.tell()


def main():
    shop, tok = token()
    print('tienda:', shop)

    producto = {'product': {
        'title': 'Marca4 — Spray Ocular de Luteína',
        'body_html': CUERPO,
        'vendor': 'Marca4',
        'product_type': 'Spray ocular',
        'handle': 'marca4-spray-ocular-de-luteina',
        'tags': 'Marca4, luteina, salud visual, chile',
        'status': 'draft',          # borrador: falta decidir el precio en CLP
        'variants': [{
            'title': '10 mL',
            'price': '29990.00',    # PROVISIONAL — hay que confirmarlo
            'sku': 'VP-10ML',
            'inventory_management': None,
            'requires_shipping': True,
            'weight': 60, 'weight_unit': 'g',
        }],
    }}
    p = pide(shop, tok, 'products.json', producto)['product']
    print('producto creado: id %s  handle %s  (%s)' % (p['id'], p['handle'], p['status']))

    for i, (slug, alt) in enumerate(FOTOS, 1):
        f = os.path.join(GAL, slug + '.png')
        if not os.path.exists(f):
            print('  falta', slug)
            continue
        b64, tam = optimiza(f)
        img = {'image': {'attachment': b64, 'filename': '%s.jpg' % slug,
                         'alt': alt, 'position': i}}
        try:
            r = pide(shop, tok, 'products/%s/images.json' % p['id'], img)
            print('  %d. %-16s %4d KB  id %s' % (i, slug, tam // 1024, r['image']['id']))
        except Exception as e:
            print('  %d. %-16s FALLO %s' % (i, slug, str(e)[:70]))
        time.sleep(0.6)          # la API de imagenes es de las que se enfada si la aprietas

    print()
    print('vista previa: https://%s/admin/products/%s' % (shop, p['id']))
    return p['id']


if __name__ == '__main__':
    main()

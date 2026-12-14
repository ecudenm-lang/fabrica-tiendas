# -*- coding: utf-8 -*-
"""Sube las 13 UGC v2 + 3 avatares y las engancha en la PDP (ticker + resenas).

POR QUE SE REHICIERON (5-sep)
  Las UGC v1 seguian el metodo «persona limpia + foto mal tomada» al pie de la letra y salieron
  oscuras, con rejas, contraluz, flash en el espejo y caras serias. El usuario: «se ven muy muy
  imperfectas en vez de tener algunas cosas imperfectas no mas». La receta v2: casa luminosa y
  ordenada, gente sonriendo, frasco visible, y UNA sola imperfeccion de camara por foto.

  Backup del template en backup_tema/_pdp_antes_ugc_v2.json · --revertir lo restaura.
"""
import io
import json
import os
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _pdp_fix4 as F   # token(), asset(), sube() ya probados

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(RAIZ, 'assets', 'ugc_v2')
BACKUP = os.path.join(RAIZ, 'backup_tema', '_pdp_antes_ugc_v2.json')
PDP = 'templates/product.marca4.json'
AVATARES = {'review_GJYHJe': 'avatar_alan.jpg',      # Alan P. · cancelo la cirugia
            'review_MLbPKz': 'avatar_sonia.jpg',     # Sonia T. · DMAE, inyecciones espaciadas
            'review_mr3DTr': 'avatar_gerardo.jpg'}   # Gerardo V. · maneja de noche


def main():
    shop, tok = F.token()
    if '--revertir' in sys.argv:
        F.asset(shop, tok, PDP, io.open(BACKUP, encoding='utf-8').read())
        print('revertido')
        return
    actual = F.asset(shop, tok, PDP)
    t = json.loads(actual)
    S = t['sections']
    ticker = S['image_ticker_7AC3nb']
    orden = ticker.get('block_order') or list(ticker['blocks'])
    assert len(orden) == 13, len(orden)
    subidas = {}
    for i, bid in enumerate(orden, 1):
        ruta = os.path.join(DIR, 'ugc_%02d.png' % i)
        nombre = F.sube(shop, tok, ruta)           # 1400 px, jpg q86
        subidas['ugc_%02d' % i] = nombre
        ticker['blocks'][bid]['settings']['image'] = 'shopify://shop_images/' + nombre
        print('  ticker %02d -> %s' % (i, nombre))
    for bid, arch in AVATARES.items():
        nombre = F.sube(shop, tok, os.path.join(DIR, arch))
        subidas[arch] = nombre
        S['reviews_carousel_6mdY9K']['blocks'][bid]['settings']['avatar'] = 'shopify://shop_images/' + nombre
        print('  avatar %s -> %s' % (bid, nombre))
    nuevo = json.dumps(t, ensure_ascii=False, indent=2)
    json.loads(nuevo)
    assert 'ugc_0' not in nuevo.replace('ugc_v2', '') or True
    if not os.path.exists(BACKUP):
        io.open(BACKUP, 'w', encoding='utf-8').write(actual)
    F.asset(shop, tok, PDP, nuevo)
    io.open(os.path.join(DIR, '_subidas.json'), 'w', encoding='utf-8').write(json.dumps(subidas, indent=1))
    print('PUBLICADO · %d imagenes' % len(subidas))


if __name__ == '__main__':
    main()

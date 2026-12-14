# -*- coding: utf-8 -*-
"""Sube imagenes nuevas de los advertoriales al CDN de Shopify y las apunta en
`advertorial/_urls.json` bajo la clave que se le pasa.

uso: python _sube_adv_imgs.py clave=ruta.png [clave2=ruta2.png ...]
Reusa `sube()` de `_fix_comparativa.py` (stagedUploadsCreate + fileCreate + espera a READY).
"""
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fix_comparativa as F  # noqa: E402

URLS = os.path.join(F.RAIZ, 'advertorial', '_urls.json')
CDN = 'https://cdn.shopify.com/s/files/TIENDA/archivo'


def main():
    shop, tok = F.token()
    u = json.load(io.open(URLS, encoding='utf-8'))
    for arg in sys.argv[1:]:
        clave, ruta = arg.split('=', 1)
        nombre = F.sube(shop, tok, ruta)
        u[clave] = CDN + nombre
        print('  %s -> %s' % (clave, u[clave]))
    io.open(URLS, 'w', encoding='utf-8').write(json.dumps(u, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
"""Advertorial del drama «Nunca fue la edad» (#118/#119), 26-oct: adv-pared (la que convierte) con la ENTRADA en el idioma del
drama (_mapa_edad.py) y el mismo GIF de la doctora arriba. Mismo
motor (adv_ar_ajo/build_adv_ar_ajo.py), mismo tema (adv-vt), mismas imágenes de producto, comentarios y oferta con escasez.
Página NUEVA /pages/adv-edad; no la usa ningún anuncio hasta que el usuario lo diga.
  python build_adv_edad.py --sube   -> sube img/ a Archivos (_urls.json)
  python build_adv_edad.py          -> build/adv-edad.html (local)
  python build_adv_edad.py --push   -> publica /pages/adv-edad (sin enlazar)"""
import glob, html, io, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI); sys.path.insert(0, r'D:\apify\marca1\adv_ar_ajo'); sys.path.insert(0, r'D:\apify\marca1\pdp_v3')
import _mapa_edad as mapa
import build_adv_ar_ajo as B

HANDLE = 'adv-edad'
TITULO = 'ADV - No era la edad (para el drama #118/#119)'
URLS = os.path.join(AQUI, '_urls.json')


def sube():
    import _vs
    from _sube_imgs import sube as s
    shop, tok = _vs.token()
    urls = json.load(io.open(URLS, encoding='utf-8')) if os.path.exists(URLS) else {}
    for ruta in sorted(glob.glob(os.path.join(AQUI, 'img', 'vt-advedad-*.jpg'))):
        k = os.path.basename(ruta)[:-4]
        if k in urls and '--forzar' not in sys.argv: continue
        urls[k] = s(shop, tok, ruta)
        io.open(URLS, 'w', encoding='utf-8').write(json.dumps(urls, indent=1)); print('subida', k, flush=True)


def main():
    if '--sube' in sys.argv: return sube()
    propias = json.load(io.open(URLS, encoding='utf-8'))
    u = json.load(io.open(os.path.join(B.AQUI, '_urls.json'), encoding='utf-8'))   # las de adv-pared
    B.mapa = mapa
    B.PDP = 'https://ejemplo.com'
    doc, faltan = B.construye(u)
    # arriba queda el GIF de la doctora de adv-pared (pedido del usuario 26-oct: «el gif animado sí era bueno»); sin imágenes 3D/animación
    css = B.recolor(io.open(os.path.join(B.REF, 'adv.css'), encoding='utf-8').read()) + '\n' + \
        io.open(os.path.join(B.AQUI, 'ref', 'fb_comments.css'), encoding='utf-8').read()
    os.makedirs(os.path.join(AQUI, 'build'), exist_ok=True)
    out = os.path.join(AQUI, 'build', HANDLE + '.html')
    io.open(out, 'w', encoding='utf-8').write(
        '<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<link href="https://fonts.googleapis.com/css2?family=Assistant:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">'
        '<style>%s</style></head><body>%s</body></html>' % (css, doc))
    vis = B.texto_visible(doc)
    malos = [x for x in B.PROHIBIDOS if x in vis] + (['vitiligo'] if 'vitiligo' in vis.lower() else [])
    print('local:', out, len(doc), 'car · faltan:', faltan or 'ninguna', '· prohibidos:', malos or 'ninguno')
    if '--push' not in sys.argv: return
    if malos or faltan: raise SystemExit('NO publico')
    import _vs
    shop, tok = _vs.token()
    ex = (_vs.rest(shop, tok, 'pages.json?handle=%s' % HANDLE).get('pages') or [None])[0]
    datos = {'page': {'title': TITULO, 'handle': HANDLE, 'body_html': doc, 'published': True, 'template_suffix': B.SUFIJO}}
    if ex: _vs.rest(shop, tok, 'pages/%s.json' % ex['id'], datos, 'PUT')
    else: _vs.rest(shop, tok, 'pages.json', datos, 'POST')
    print('publicada (sin enlazar): https://ejemplo.com' % HANDLE)


if __name__ == '__main__':
    main()

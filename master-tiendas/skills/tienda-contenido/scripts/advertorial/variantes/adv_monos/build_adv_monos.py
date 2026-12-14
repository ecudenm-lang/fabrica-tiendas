# -*- coding: utf-8 -*-
"""Advertorial puente del #72 «La presión alta, explicada con monos» (20-oct) en el FORMATO de /pages/adv-pared
(calco argentino, color Marca1, comentarios estilo Facebook). Usa el motor de adv_ar_ajo/build_adv_ar_ajo.py con
otro copy (_mapa_monos.py), otras imágenes (todas nuevas, _spec.py + _gen.py) y otros comentarios. Tema: los mismos
archivos adv-vt que ya existen (no se tocan). Página NUEVA, sin enlazar a ningún anuncio hasta que el usuario lo diga.

  python build_adv_monos.py --imgs   -> gen/*.png a img/vt-advat-*.jpg (+ collage de los 6 UGC)
  python build_adv_monos.py --sube   -> sube img/ a Archivos de Marca1 (_urls.json, resumible)
  python build_adv_monos.py          -> build/adv-monos-v2.html (local)
  python build_adv_monos.py --push   -> publica /pages/adv-monos-v2 (sin enlazar)
"""
import glob, html, io, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI); sys.path.insert(0, r'D:\apify\marca1\adv_ar_ajo'); sys.path.insert(0, r'D:\apify\marca1\pdp_v3')
import _mapa_sin_monos as mapa   # v2 20-oct: sin monos, lo sexual implícito
import build_adv_ar_ajo as B

HANDLE = 'adv-arterias-tapadas'
HANDLE_VIEJO = 'adv-monos-v2'   # la primera versión se publicó con este handle: se renombra
TITULO = 'ADV - Arterias tapadas (formato AR, para el #72)'
URLS = os.path.join(AQUI, '_urls.json')
# hueco del calco -> pieza nuestra
HUECO = {'doctora': 'autor', 'arteria': 'arteria', 'aparato': 'cansancio', 'cliente': 'familia', 'ajo': 'bodega',
         'testimonios': 'testimonios', 'pack': 'pack'}

# (respuesta, avatar, nombre, texto, hace, me gusta)
COMENT = [
 (0, 'av1', 'Gerardo Méndez', 'Me quedé frío leyendo esto: así ando yo. Cansado todo el día, las manos heladas y el aparato en 150 con todo y pastilla. ¿Alguien que lo haya probado de a de veras?', '2 h', 61),
 (1, 'av2', 'Leticia Ramos', 'Gerardo, mi esposo estaba igualito. Se dormía en la sobremesa y le dolía que los nietos lo vieran así. Lleva 7 semanas con una diaria: ya no se duerme, se le quitaron los pies fríos, marcó 128/80 en la última consulta y, entre nos, volvió a ser el de antes 🙈', '1 h', 104),
 (0, 'av3', 'Jorge Castillo', 'Yo lo compré cuando no había promoción y ahora sale el 1+1 😤😂 Ni modo, voy en mi tercera bolsa. Lo que más noté fue la energía: ya aguanto la tarde completa en el taller.', '51 min', 58),
 (0, 'av4', 'Raúl Salazar', 'A mi papá se lo llevó un infarto a los 61, con su pastilla en la bolsa de la camisa. Yo tengo 60 y tenía todo lo que dice el doctor. No me iba a esperar a que me tocara. Desde agosto me tomo una con el desayuno: bajé de 152/94 a 127/81 y subo al segundo piso sin pararme. Vale cada peso.', '45 min', 156),
 (0, 'av5', 'Andrés Beltrán', '¿Y no es lo mismo que las cápsulas de ajo de la farmacia? Esas no me hicieron nada y me daban un eructo horrible 🤨', '32 min', 27),
 (1, 'av4', 'Raúl Salazar', 'Andrés, eso mismo pensé yo. Haz lo que dice el doctor: búscale los meses a la bolsa. Las de farmacia son aceite de ajo y no dicen nada. Esta dice 24 meses en el frente, no huele y no repite. Y si no te funciona, tienes 60 días para que te regresen tu dinero.', '15 min', 49),
 (0, 'av6', 'Toño Villarreal', 'Tengo 66 y mi doctor nomás me subía la dosis cada año. Llevo 2 meses con esto y por primera vez me dijo «siga con lo que está haciendo». Cómprenlo, pero no por ustedes: por su familia.', '11 min', 98),
]


def comentarios(urls):
    e = lambda t: html.escape(t, quote=True)
    out = ['<div class="fb-comments">', '<h2 class="fb-comments__header">Comentarios (%d)</h2>' % len(COMENT),
           '<div class="fb-comments__container">']
    for resp, av, nombre, texto, hace, likes in COMENT:
        out.append('<div class="fb-comment%s">' % (' fb-comment--reply' if resp else '') +
                   '<img class="fb-comment__avatar" src="%s" alt="%s">' % (e(urls['vt-advat-' + av]), e(nombre)) +
                   '<div class="fb-comment__body"><div class="fb-comment__bubble"><span class="fb-comment__name">%s</span>' % e(nombre) +
                   '<p class="fb-comment__text">%s</p></div><div class="fb-comment__meta"><span>%s</span> ' % (e(texto), hace) +
                   '<span class="fb-meta-action">Me gusta</span> <span class="fb-meta-action">Responder</span> '
                   '<span class="fb-meta-likes">%d</span></div></div></div>' % likes)
    out += ['</div>', '</div>']
    return '\n'.join(out)


def imgs():
    from PIL import Image
    gen, dst = os.path.join(AQUI, 'gen'), os.path.join(AQUI, 'img')
    os.makedirs(dst, exist_ok=True)
    for f in glob.glob(os.path.join(gen, '*.png')):
        k = os.path.basename(f)[:-4]
        if re.search(r'_v\d+$', k) or k.startswith('ugc'):
            continue
        im = Image.open(f).convert('RGB')
        lado = 400 if k.startswith('av') else 1600
        im.thumbnail((lado, lado))
        im.save(os.path.join(dst, 'vt-advat-%s.jpg' % k), quality=86)
    # collage 3x2 de los UGC, mismo tamaño que el del calco (1362x1206)
    tw, th, g = 446, 595, 6
    c = Image.new('RGB', (3 * tw + 4 * g, 2 * th + 3 * g), 'white')
    for i in range(6):
        im = Image.open(os.path.join(gen, 'ugc%d.png' % (i + 1))).convert('RGB')
        r = max(tw / im.width, th / im.height)
        im = im.resize((round(im.width * r), round(im.height * r)))
        im = im.crop(((im.width - tw) // 2, (im.height - th) // 2, (im.width - tw) // 2 + tw, (im.height - th) // 2 + th))
        c.paste(im, (g + (i % 3) * (tw + g), g + (i // 3) * (th + g)))
    c.save(os.path.join(dst, 'vt-advat-testimonios.jpg'), quality=86)
    print(len(glob.glob(os.path.join(dst, '*.jpg'))), 'en img/')


def sube():
    import _vs
    from _sube_imgs import sube as s
    shop, tok = _vs.token()
    urls = json.load(io.open(URLS, encoding='utf-8')) if os.path.exists(URLS) else {}
    for ruta in sorted(glob.glob(os.path.join(AQUI, 'img', 'vt-advat-*.jpg'))):
        k = os.path.basename(ruta)[:-4]
        if k in urls and '--forzar' not in sys.argv:
            continue
        urls[k] = s(shop, tok, ruta)
        io.open(URLS, 'w', encoding='utf-8').write(json.dumps(urls, indent=1))
        print('subida', k, flush=True)


def main():
    if '--imgs' in sys.argv: return imgs()
    if '--sube' in sys.argv: return sube()
    urls = json.load(io.open(URLS, encoding='utf-8'))
    B.mapa = mapa
    B.COMENTARIOS = comentarios(urls)
    B.PDP = 'https://ejemplo.com'
    u = {'vt-advar-' + h: urls['vt-advat-' + p] for h, p in HUECO.items()}
    u['vt-advar-hero'] = u['vt-advar-hero-poster'] = urls['vt-advat-hero']
    doc, faltan = B.construye(u)
    # hero: foto (no video)
    doc, n = re.subn(r'<video [^>]*></video>', '<img class="w-full rounded-lg" src="%s" alt="Hombre cansado de noche, sentado en la orilla de la cama">'
                     % html.escape(urls['vt-advat-hero']), doc, count=1)
    assert n == 1
    css = B.recolor(io.open(os.path.join(B.REF, 'adv.css'), encoding='utf-8').read()) + '\n' + \
        io.open(os.path.join(B.AQUI, 'ref', 'fb_comments.css'), encoding='utf-8').read()
    os.makedirs(os.path.join(AQUI, 'build'), exist_ok=True)
    out = os.path.join(AQUI, 'build', HANDLE + '.html')
    io.open(out, 'w', encoding='utf-8').write(
        '<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<link href="https://fonts.googleapis.com/css2?family=Assistant:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">'
        '<style>%s</style></head><body>%s</body></html>' % (css, doc))
    vis = B.texto_visible(doc)
    malos = [x for x in B.PROHIBIDOS + mapa.SOBRAS if x in vis]
    malos += ['vt-advar-'] if 'vt-advar-' in doc else []
    print('local:', out, len(doc), 'car · faltan:', faltan or 'ninguna', '· prohibidos:', malos or 'ninguno')
    if '--push' not in sys.argv: return
    if malos or faltan: raise SystemExit('NO publico')
    import _vs
    shop, tok = _vs.token()
    ex = (_vs.rest(shop, tok, 'pages.json?handle=%s' % HANDLE).get('pages') or
          _vs.rest(shop, tok, 'pages.json?handle=%s' % HANDLE_VIEJO).get('pages') or [None])[0]
    datos = {'page': {'title': TITULO, 'handle': HANDLE, 'body_html': doc, 'published': True, 'template_suffix': B.SUFIJO}}
    if ex: _vs.rest(shop, tok, 'pages/%s.json' % ex['id'], datos, 'PUT')
    else: _vs.rest(shop, tok, 'pages.json', datos, 'POST')
    print('publicada (sin enlazar): https://ejemplo.com' % HANDLE)


if __name__ == '__main__':
    main()

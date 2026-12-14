# -*- coding: utf-8 -*-
"""Advertoriales MÉXICO (21-sep-2026): los 3 de Chile clonados con sustituciones de país.

Misma receta que `_pdp_mx.py`: NO se reescribe el copy (es el que convierte en Chile), se
monta el documento chileno completo con sus generadores y se pasan regex de país sobre el
HTML final. Chile no se toca.

Lo que cambia:
  · precio  $24.990 CLP -> $499 MXN (lo que dicen los 53 videos en audio)
  · enlace  PDP CL -> PDP MX (`/products/marca4-mx`)
  · país    Chile -> México · comunas de las reseñas -> ciudades mexicanas
  · léxico  pabellón -> quirófano · control -> revisión · marido -> esposo · mi señora ->
            mi esposa · remedios -> medicinas · pedir hora -> pedir cita · bodega ->
            almacén · encandilan -> deslumbran · letra chica -> letra chiquita
  · garantía 90 días y +10.000 opiniones se quedan (son los de la PDP MX)

USO
  python _advertorial_mx.py             -> ensayo: escribe advertorial/adv_mx_*.html y lista sobras
  python _advertorial_mx.py --publicar  -> crea/actualiza las 3 páginas en Shopify
"""
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _advertorial_cl as base  # noqa: E402
import _adv_base as A  # noqa: E402
import _advertorial_quirofano as Q  # noqa: E402
import _advertorial_calendula as C  # noqa: E402

RAIZ = base.RAIZ
PDP_MX = 'https://ejemplo.com'
PRECIO_MX = '$499'

PAGINAS = [
    # (handle MX, título, fichero, cómo se monta el doc chileno)
    ('adv-mx-marca4-oftalmologo', base.TITULO, 'adv_mx_oftalmologo.html',
     lambda urls: base.html(urls)),
    ('adv-mx-marca4-quirofano', Q.TITULO, 'adv_mx_quirofano.html',
     lambda urls: A.arma(Q.CUERPO, urls)),
    ('adv-mx-marca4-calendula', C.TITULO, 'adv_mx_calendula.html',
     lambda urls: A.arma(C.CUERPO, urls)),
]

SUBS = [
    # enlace y precio
    (re.escape(base.PDP), PDP_MX),
    (r'\$24\.990', PRECIO_MX),
    # país
    (r'ENVÍO GRATIS A TODO CHILE', 'ENVÍO GRATIS A TODO MÉXICO'),
    (r'a todo Chile', 'a todo México'),
    (r'\bChile\b', 'México'),
    (r'\bchilen(o|a|os|as)\b', lambda m: 'mexican' + m.group(1)),
    # quirófano
    (r'PABELLÓN', 'QUIRÓFANO'),
    (r'\bpabellón\b', 'quirófano'),
    (r'\bpabellones\b', 'quirófanos'),
    # control médico -> revisión
    (r'\bel control previo\b', 'la revisión previa'),
    (r'\bEl control previo\b', 'La revisión previa'),
    (r'\bcontrol previo\b', 'revisión previa'),
    (r'\bel control\b', 'la revisión'),
    (r'\bEl control\b', 'La revisión'),
    (r'\bal control\b', 'a la revisión'),
    (r'\bdel control\b', 'de la revisión'),
    (r'\bun control\b', 'una revisión'),
    (r'\bcada control\b', 'cada revisión'),
    (r'\bese control\b', 'esa revisión'),
    (r'\búltimo control\b', 'última revisión'),
    (r'\bpróximo control\b', 'próxima revisión'),
    (r'\bcontroles\b', 'revisiones'),
    # léxico
    (r'\bMi marido\b', 'Mi esposo'),
    (r'\bmi marido\b', 'mi esposo'),
    (r'\bsu marido\b', 'su esposo'),
    (r'\bSu marido\b', 'Su esposo'),
    (r'\bmarido\b', 'esposo'),
    (r'\bmi señora\b', 'mi esposa'),
    (r'\bremedios\b', 'medicinas'),
    (r'\bpedir hora\b', 'pedir cita'),
    (r'\bbodega\b', 'almacén'),
    (r'\bencandilan\b', 'deslumbran'),
    (r'letras chicas', 'letras chiquitas'),
    (r'letra chica', 'letra chiquita'),
    (r'\bpolera\b', 'playera'),
    # reseñas: comunas -> ciudades
    (r'Jorge M\., Maipú', 'Jorge M., Guadalajara'),
    (r'Marcela G\., Ñuñoa', 'Marcela G., Coyoacán'),
    (r'Rodrigo A\., Valdivia', 'Rodrigo A., Monterrey'),
    (r'Ñuñoa', 'Coyoacán'),
    (r'Maipú', 'Guadalajara'),
    (r'Valdivia', 'Monterrey'),
    (r'Viña del Mar', 'Guadalajara'),
    (r'Concepción', 'Monterrey'),
    (r'Valparaíso', 'Puebla'),
    (r'Santiago', 'Ciudad de México'),
]
SOBRAS = re.compile(r'(Chile|chilen|pabell|\bcontrol(es)?\b|marido|señora|remedio|bodega|'
                    r'letra chica|Ñuñoa|Maipú|Valdivia|Viña|Concepci|Santiago|Isapre|Fonasa|'
                    r'50% OFF|24\.990|27\.990|49\.980|\bpo\b|cachai|al tiro|pedir hora|'
                    r'marca4-spray-ocular-de-luteina)', re.I)
GRAVES = re.compile(r'Chile|chilen|pabell|24\.990|27\.990|Ñuñoa|Maipú|Valdivia|50% OFF|'
                    r'marca4-spray-ocular-de-luteina', re.I)


def a_mexico(doc):
    for pat, rep in SUBS:
        doc = re.sub(pat, rep, doc)
    return doc


def sobras(doc):
    return [doc[max(0, m.start() - 60):m.end() + 60].replace('\n', ' ') for m in SOBRAS.finditer(doc)]


def main():
    urls = json.load(io.open(os.path.join(RAIZ, 'advertorial', '_urls.json'), encoding='utf-8'))
    publicar = '--publicar' in sys.argv
    shop = tok = None
    if publicar:
        shop, tok = base.token()
    for handle, titulo, fichero, monta in PAGINAS:
        doc = a_mexico(monta(urls))
        for marca in ('{0', '{1', '{{', '{PDP}'):
            assert marca not in doc, 'marcador sin sustituir en %s: %s' % (handle, marca)
        io.open(os.path.join(RAIZ, 'advertorial', fichero), 'w', encoding='utf-8').write(doc)
        resto = sobras(doc)
        print('\n== %s · %d caracteres · %d enlaces a la PDP MX · sobras: %d'
              % (handle, len(doc), doc.count(PDP_MX), len(resto)))
        for s in resto:
            print('   ', s)
        graves = [s for s in resto if GRAVES.search(s)]
        assert not graves, 'quedan referencias a Chile en %s: %r' % (handle, graves[:3])
        assert PRECIO_MX in doc and doc.count(PDP_MX) >= 5, 'precio o enlace MX no entró en %s' % handle
        if not publicar:
            continue
        r = base.rest(shop, tok, 'pages.json?handle=%s' % handle)
        ex = (r.get('pages') or [None])[0]
        datos = {'page': {'title': titulo, 'handle': handle, 'body_html': doc, 'published': True}}
        if ex:
            base.rest(shop, tok, 'pages/%s.json' % ex['id'], datos, 'PUT')
            print('    actualizada (id %s)' % ex['id'])
        else:
            rr = base.rest(shop, tok, 'pages.json', datos, 'POST')
            print('    creada (id %s)' % rr['page']['id'])
        print('    https://ejemplo.com' % handle)
    if not publicar:
        print('\nensayo. ficheros en advertorial/adv_mx_*.html · --publicar para subir')


if __name__ == '__main__':
    main()

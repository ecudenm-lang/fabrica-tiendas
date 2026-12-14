# -*- coding: utf-8 -*-
"""Motor de transformacion de las 22 plantillas en ESPANOL de canela -> Marca4 Chile.
Cuatro pasadas verificables: ENLACES · PALETA · IMAGENES · COPY, mas `comprueba()`.
Se usa como libreria: `aplica(html, mapa_imgs)` -> (html_nuevo, informe)."""
import re

DOMINIO = 'https://ejemplo.com'  # MARCA: marca.dominio

# ═══ 1 · ENLACES ═══════════════════════════════════════════════════════════════
MARCAS_AJENAS = ['https://ejemplo.com', 'https://ejemplo.com', 'https://ejemplo.com',
                 'https://ejemplo.com', 'https://ejemplo.com']
INSTAGRAM_VIEJO = 'https://ejemplo.com'
RUTAS = {'/pages/contacto': '/pages/contact', '/collections/catalogo': '/collections/all'}
ROTAS = {'https://ejemplo.com': 'https://ejemplo.com', 'htthttps://': 'https://'}
# El correo de contacto: el de las politicas de la tienda
CORREO = ('correo@ejemplo.com', 'correo@ejemplo.com')  # MARCA: klaviyo.remitente


def enlaces(h):
    inf = []
    for v, n in ROTAS.items():
        if v in h:
            inf.append('url rota: %s' % v)
            h = h.replace(v, n)
    if INSTAGRAM_VIEJO in h:
        inf.append('instagram de otra marca fuera')
        h = h.replace(INSTAGRAM_VIEJO, DOMINIO + '/')
    for v in MARCAS_AJENAS:
        c = h.count(v)
        if c:
            inf.append('%s -> marca4world x%d' % (v.split('//')[1], c))
            h = h.replace(v, DOMINIO)
    for v, n in RUTAS.items():
        if v in h:
            inf.append('slug %s -> %s' % (v, n))
            h = h.replace(v, n)
    if CORREO[0] in h:
        inf.append('correo de contacto -> marca4world')
        h = h.replace(CORREO[0], CORREO[1])
    return h, inf


# ═══ 2 · PALETA ════════════════════════════════════════════════════════════════
PALETA = {  # MARCA: identidad.paleta (viejo -> nuevo)
    '#8B4513': '#0E5348',   # marron canela   -> verde del envase
    '#7A4728': '#0B3F37',   # marron oscuro   -> verde oscuro
    '#9F3F3F': '#0E5348',
    '#D89768': '#E8901A',   # terracota       -> naranja de acento
    '#D49898': '#E8901A',
    '#FBF4F4': '#F4F7F5',   # rosa palido     -> crema verdoso
    '#A05C3D': '#177A69',   # marron hover    -> verde hover
    '#C0392B': '#0E5348',
}


def paleta(h):
    inf = []
    for v, n in PALETA.items():
        c = 0
        for var in (v, v.lower()):
            c += h.count(var)
            h = h.replace(var, n)
        if c:
            inf.append('%s -> %s x%d' % (v, n, c))
    return h, inf


# ═══ 3 · IMAGENES ══════════════════════════════════════════════════════════════
def imagenes(h, mapa):  # MARCA: 'KLV017' = klaviyo.cuenta de ORIGEN de las imágenes
    inf = []
    for ident, url in mapa.items():
        pat = re.compile(r'https://ejemplo.com\.cloudfront\.net/company/KLV017/images/'
                         + re.escape(ident) + r'[0-9a-f-]*\.(?:jpe?g|png|gif)')
        h, n = pat.subn(url, h)
        if n:
            inf.append('%s x%d' % (ident, n))
    return h, inf


# ═══ 4 · COPY ══════════════════════════════════════════════════════════════════
# Orden: primero los CODIGOS (contienen el nombre de la marca), despues la marca.
COPY = [  # MARCA: oferta.codigo_descuento / klaviyo.codigos (propuesta), marca.nombre, garantía, envío
    # codigos de descuento -> los de Marca4 (creados en Shopify el 5-sep)
    ('MARCA3CLUB10', 'MARCACLUB10'), ('MARCA2CLUB10', 'MARCACLUB10'),
    ('MARCA1CLUB10', 'MARCACLUB10'), ('MARCA1 CLUB10', 'MARCACLUB10'),
    ('MARCA3WORLD10', 'MARCACLUB10'),
    ('MARCA310', 'MARCA410'), ('MARCA110', 'MARCA410'), ('MARCA210', 'MARCA410'),
    ('DETALLE5', 'GRACIAS5'), ('MARCA25', 'GRACIAS5'),
    # marca
    ('Marca3 World', 'Marca4'), ('Marca3 World', 'Marca4'), ('Marca1 World', 'Marca4'),
    ('Marca3 ®', 'Marca4 ®'), ('Marca3', 'Marca4'), ('Marca3', 'Marca4'),
    ('MARCA3', 'MARCA4'), ('MARCA1', 'MARCA4'), ('MARCA2', 'MARCA4'),
    ('Marca1', 'Marca4'), ('Marca2', 'Marca4'),
    # el deseo: de azucar / corazon a la vista
    ('cuidar tu corazón y el de los tuyos', 'cuidar tu vista y la de los tuyos'),
    ('cuidar tu azúcar y la de los tuyos', 'cuidar tu vista y la de los tuyos'),
    ('cuidar tu corazón', 'cuidar tu vista'),
    ('sin oler a remedio, sin pastillas pesadas y sin sumar otra carga al día',
     'sin gotas que arden, sin pastillas y sin sumar otra carga al día'),
    ('nutricionistas de verdad', 'especialistas de verdad'),
    ('desarrollada por nutricionistas y especialistas en bienestar',
     'desarrollada por especialistas en salud visual y bienestar'),
    ('desarrolladas por nutricionistas', 'desarrolladas por especialistas'),
    ('fórmulas desarrolladas por nutricionistas', 'fórmulas desarrolladas por especialistas'),
    ('no recibes solo un suplemento', 'no recibes solo un spray'),
    ('Compras suplementos online y no sabes ni qué estás tomando',
     'Compras productos para la vista online y no sabes ni qué estás usando'),
    ('nutricionistas', 'especialistas'),
    ('más energía, más equilibrio, más tú', 'ver más nítido, con menos esfuerzo, más tú'),
    ('para ayudarte a sentirte mejor desde adentro', 'para ayudarte a cuidar tu vista cada día'),
    ('probar Marca4 con un 10% OFF', 'probar Marca4 con un 10% OFF'),
    # garantia y envio de Chile
    ('Garantía de 60 días', 'Garantía de 90 días'), ('garantía de 60 días', 'garantía de 90 días'),
    ('60 días', '90 días'),
    ('con envío gratis', 'con envío gratis a todo Chile'),
    # el remitente de los correos post compra firmaba «Sofía / Equipo Marca3 World»: queda Marca4
]
PROHIBIDO = ['iozentra', 'IOZENTRA', 'italy', 'italisse', 'ITALISSE', 'MARCA2', 'canela', 'Canela', 'Ceilán', 'MCT',
             'cinamaldeh', 'azúcar', 'AZÚCAR', '60 días', 'CLUB10', 'DETALLE5', 'contacto@marca3',
             '/pages/contacto', '/collections/catalogo', 'comdiscount', 'htthttps']


def copy(h):
    inf = []
    # el codigo partido por una etiqueta: «MARCA1<span>CLUB10</span>»
    h, n = re.subn(r'(?:MARCA1|MARCA2|MARCA3)(\s*(?:<[^>]*>\s*)*)CLUB10',
                   lambda m: 'VISION' + re.sub(r'(?<=>)\s+|\s+(?=<)|^\s+|\s+$', '', m.group(1)) + 'CLUB10', h)
    if n:
        inf.append('codigo partido por etiqueta x%d' % n)
    for v, n in COPY:
        if v in h:
            c = h.count(v)
            h = h.replace(v, n)
            inf.append('"%s" -> "%s" x%d' % (v[:30], n[:30], c))
    return h, inf


def aplica(h, mapa_imgs):
    informe = {}
    h, informe['enlaces'] = enlaces(h)
    h, informe['paleta'] = paleta(h)
    h, informe['imagenes'] = imagenes(h, mapa_imgs)
    h, informe['copy'] = copy(h)
    return h, informe


def comprueba(h, validos=None):
    f = []
    for p in PROHIBIDO:
        if p == 'CLUB10':
            if re.search(r'(?<!VISION)CLUB10', re.sub(r'<[^>]+>|\s', '', h)):
                f.append('queda un CLUB10 que no es MARCACLUB10')
            continue
        if p in h:
            f.append('queda "%s" x%d' % (p, h.count(p)))
    ajenos = [u for u in re.findall(r'href="(https?://[^"{}]+)"', h)
              if 'ejemplo.com' not in u and 'cloudfront' not in u]
    if ajenos:
        f.append('%d enlaces a otros dominios: %s' % (len(ajenos), ', '.join(sorted(set(ajenos)))[:160]))
    ids = re.findall(r'd3k81ch9hvuctc\.cloudfront\.net/company/KLV017/images/([0-9a-f]{8})', h)
    pendientes = sorted(set(ids) - set(validos or ()))
    if pendientes:
        f.append('%d imagenes sin sustituir: %s' % (len(pendientes), ', '.join(pendientes)))
    return f

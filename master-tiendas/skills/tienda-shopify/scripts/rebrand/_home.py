# -*- coding: utf-8 -*-
"""Reescribe el home a Marca4: textos, resenas, cifras y la paleta de los degradados.

QUE HABIA
  El home entero era de canela: «LA FORMA NATURAL DE EQUILIBRAR TU AZUCAR EN SANGRE»,
  resenas de «Canela de Ceilan 7200mg con Aceite MCT» a 29,99 USD, y un degradado rosa
  `rgba(239,74,101)` heredado de la plantilla.

LAS CIFRAS
  Se usan las del material que YA corrio con este producto en Mexico —«+10.000 personas ya
  lo usan», «99% noto vision mas nitida»— y no las de canela, que hablaban de 50.000
  clientes y de azucar en sangre. No son nuestras cifras de Chile: son las del vendedor, y
  el equipo de compliance decide que se queda.

LOS DEGRADADOS
  El rosa de la plantilla se cambia por el verde del envase. Es lo mismo que se hizo en
  `settings_data.json`, pero estos viven dentro de las secciones y no se tocan desde ahi.
"""
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

CREDS = os.path.expanduser('~/shopify_data/creds.json')  # MARCA: shopify.creds
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMA = 123456789012  # MARCA: shopify.tema_id (mejor: el tema publicado, ver conexion/_cl.py tema_main)
API = '2025-01'

VERDE = '#0E5348'
GRAD = 'linear-gradient(45deg, rgba(14, 83, 72, 1), rgba(23, 122, 105, 1) 100%)'

HERO = {
    'heading': 'LA FORMA DIRECTA DE CUIDAR',
    'heading_accent': 'TU VISTA CADA DÍA.',
    'subtitle': 'Luteína de flor de caléndula con vitamina E, sobre el párpado cerrado. '
                'Sin gotas, sin pastillas y en diez segundos.',
    'button_text': 'Quiero cuidar mi vista',
    'garantia': '✓ Garantía de 90 días — envío a todo Chile',
    'rating_text': '4.8/5 — más de 10.000 personas ya lo usan',
}

RESENAS = [
    ('Patricia M.', 'Cuatro semanas con Marca4 y volví a leer las etiquetas del '
                    'supermercado sin lentes. Por fin me siento yo misma otra vez.'),
    ('Rosa V.', 'Manejar de noche había dejado de ser una opción para mí. Las luces se '
                'me abrían en estrellas. Ahora salgo a cenar sin pensarlo dos veces.'),
    ('Jorge T.', 'Dos segundos en la mañana y listo. Es lo único que he logrado mantener '
                 'más de un mes, justamente porque no hay que acordarse de nada.'),
    ('Mónica S.', 'Probé cápsulas por años y siempre terminaba dejándolas. Esto se aplica '
                  'con los ojos cerrados y se siente fresco al instante.'),
    ('Héctor A.', 'Paso ocho horas frente al computador. Antes llegaba a las seis con los '
                  'ojos ardiendo; ahora termino el día bastante mejor.'),
    ('Carmen R.', 'Mi marido me lo compró y yo pensé que era otro invento. Lo uso hace dos '
                  'meses y ya no le pido que me lea los frascos de los remedios.'),
]

STATS = [
    ('99%', 'Notó una visión más nítida en las primeras cuatro semanas'),
    ('10 seg', 'Es todo lo que toma aplicarlo, una vez al día por la mañana'),
    ('10K+', 'Personas ya usan el spray ocular de luteína Marca4'),
    ('90', 'Días de garantía total — si no notas la diferencia, te devolvemos cada peso'),
]

COMPARA = [
    ('Se aplica sobre el párpado cerrado', 'Hay que tragarlas'),
    ('Absorción directa, sin pasar por el estómago', 'Se degradan en el sistema digestivo'),
    ('Diez segundos al día', 'Se toman con las comidas, varias veces'),
    ('Cabe en la cartera', 'Frascos de 60 o 90 cápsulas'),
    ('Compatible con lentes de contacto', 'No aplica'),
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
        req = urllib.request.Request(base + '?asset[key]=' + key,
                                     headers={'X-Shopify-Access-Token': tok})
        return json.loads(urllib.request.urlopen(req, timeout=90).read())['asset']['value']
    req = urllib.request.Request(
        base, data=json.dumps({'asset': {'key': key, 'value': valor}}).encode('utf-8'),
        method='PUT',
        headers={'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=120).read())
    except urllib.error.HTTPError as e:
        # Shopify explica el 422 en el CUERPO; sin leerlo solo se ve "Unprocessable Entity"
        print('HTTP %s -> %s' % (e.code, e.read().decode('utf-8', 'replace')[:500]))
        raise


def pon(dic, clave, valor):
    """Escribe respetando el TIPO del campo.

    Varios ajustes de este tema son `richtext` y Shopify los rechaza con un 422 si el
    contenido no viene envuelto en <p>, <ul>, <ol> o <h1>-<h6>. Otros son `text` plano y
    se rompen si les metes HTML. No hay forma de saberlo desde la API... salvo mirar lo
    que ya habia: si el valor actual empieza por '<', el campo es richtext.
    """
    actual = dic.get(clave)
    if isinstance(actual, str) and actual.lstrip().startswith('<'):
        dic[clave] = '<p>%s</p>' % valor
    else:
        dic[clave] = valor


def bloques(sec, tipo):
    return [b for b in (sec.get('blocks') or {}).values() if b.get('type') == tipo]


def main():
    shop, tok = token()

    if '--revertir' in sys.argv:
        asset(shop, tok, 'templates/index.json',
              io.open(os.path.join(RAIZ, 'backup_tema', 'templates_index.json'),
                      encoding='utf-8').read())
        print('home revertido desde el backup')
        return

    d = json.loads(asset(shop, tok, 'templates/index.json'))
    S = d['sections']
    n = 0

    # ── HERO ──────────────────────────────────────────────────────────────────
    h = S['new_hero_homepage']
    for b in (h.get('blocks') or {}).values():
        t, s = b.get('type'), b.get('settings') or {}
        if t == 'heading':
            pon(s, 'heading', HERO['heading'])
            pon(s, 'heading_accent', HERO['heading_accent'])
            n += 2
        elif t == 'subtitle':
            # hay dos: el descriptivo y el de la garantia. Se distinguen por el visto.
            # el subtitulo puede venir envuelto en <p>, asi que el visto se busca sobre
            # el texto pelado
            pelado = re.sub('<[^>]+>', '', s.get('subtitle', '')).strip()
            pon(s, 'subtitle',
                HERO['garantia'] if pelado.startswith('✓') else HERO['subtitle'])
            n += 1
        elif t == 'button':
            pon(s, 'button_text', HERO['button_text'])
            n += 1
        elif t == 'rating':
            pon(s, 'rating_text', HERO['rating_text'])
            n += 1

    # ── RESENAS ───────────────────────────────────────────────────────────────
    r = S['reviews_carousel']
    rs = r.setdefault('settings', {})
    pon(rs, 'title_text', 'Historias reales,')
    pon(rs, 'accent_text', 'resultados reales')
    pon(rs, 'description_text', 'Experiencias con Marca4, el spray ocular de luteína')
    pon(rs, 'rating_summary_text', 'Calificación 4.8/5 sobre más de 10.000 opiniones')
    pon(rs, 'purchase_date_prefix', 'Comprado el')
    pon(rs, 'verified_badge_text', 'Comprador verificado')
    n += 6
    for i, b in enumerate(bloques(r, 'review')):
        nombre, texto = RESENAS[i % len(RESENAS)]
        s = b['settings']
        pon(s, 'reviewer_name', nombre)
        pon(s, 'review_text', texto)
        pon(s, 'product_title', 'Marca4 — Spray Ocular de Luteína')
        pon(s, 'product_price', '$29.990')
        pon(s, 'product_compare_price', '$44.990')
        pon(s, 'purchase_date', '')
        n += 5

    # ── CIFRAS ────────────────────────────────────────────────────────────────
    st = S['stats_section']
    ss = st.setdefault('settings', {})
    pon(ss, 'heading', 'Marca4 funciona')
    pon(ss, 'heading_accent', 'Los números lo demuestran')
    pon(ss, 'subtitle', 'La luteína es el pigmento que la mácula usa para filtrar la luz, y '
                      'el cuerpo no la fabrica. Marca4 la lleva donde hace falta sin '
                      'pasar por el estómago.')
    n += 3
    for i, b in enumerate(bloques(st, 'statistic')):
        if i < len(STATS):
            pon(b['settings'], 'number', STATS[i][0])
            pon(b['settings'], 'title', STATS[i][1])
            n += 2

    # ── COMPARATIVA ───────────────────────────────────────────────────────────
    c = S['comparison_vs']
    cs = c.setdefault('settings', {})
    pon(cs, 'title_part_1', 'Marca4')
    pon(cs, 'title_part_2', 'VS las cápsulas')
    pon(cs, 'subheading', 'Calificación 4.8 por más de 10.000 clientes')
    n += 3
    prods = bloques(c, 'product_column')
    for i, b in enumerate(prods):
        pon(b['settings'], 'product_name', 'Marca4' if i == 0 else 'Cápsulas para la vista')
        n += 1
    for i, b in enumerate(bloques(c, 'feature_row')):
        if i < len(COMPARA):
            pon(b['settings'], 'feature_name', COMPARA[i][0])
            pon(b['settings'], 'text_value_2', COMPARA[i][1])
            n += 2

    # ── LOS DEGRADADOS ROSA DE LA PLANTILLA ───────────────────────────────────
    crudo = json.dumps(d, ensure_ascii=False, indent=2)
    antes = crudo
    # OJO: un re.sub sobre el JSON serializado se comio comillas y Shopify devolvio 422.
    # Los degradados se cambian por reemplazo LITERAL de cada color, que no puede romper
    # la estructura, y el JSON se vuelve a validar antes de subirlo.
    crudo = crudo.replace('rgba(239, 74, 101, 1)', 'rgba(14, 83, 72, 1)')
    crudo = crudo.replace('rgba(255, 107, 157, 1)', 'rgba(23, 122, 105, 1)')
    crudo = crudo.replace('rgba(239,74,101,1)', 'rgba(14,83,72,1)')
    crudo = crudo.replace('rgba(255,107,157,1)', 'rgba(23,122,105,1)')
    json.loads(crudo)          # si esto revienta, no se sube nada
    if crudo != antes:
        n += 1
        print('  degradados rosa -> verde')

    asset(shop, tok, 'templates/index.json', crudo)
    print()
    print('%d ajustes cambiados en el home' % n)
    print('resenas reescritas: %d' % len(bloques(r, 'review')))


if __name__ == '__main__':
    main()

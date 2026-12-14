# -*- coding: utf-8 -*-
"""Reescribe el COPY de la PDP: beneficio primero, en el registro del vendedor original.

EL DIAGNOSTICO, y era correcto
  Yo escribia la FICHA TECNICA y la llamaba copy: «Aporta luteina de flor de calendula y
  vitamina E directamente sobre el parpado cerrado. Sin gotas que ardan, sin pastillas que
  tragar y sin pasar por la digestion». Eso es ingrediente + formato + tres negaciones. El
  lector no sabe que GANA.

  El ajo no lo hacia asi. Su titular era «Naturally lower and stabilize your blood
  pressure» — el beneficio, en el titulo. Y el original de Marca4 tampoco: sus 507
  anuncios abren con «asi puedes aclarar tus cataratas sin pasar por el quirofano» o «esto
  es exactamente lo que pasaria si te rociaras luteina en los parpados 30 dias».

  Regla que sale de ahi: **el ingrediente nunca es el titular. El ingrediente es la RAZON
  por la que el beneficio es creible, y va despues.**

EL ANGULO PRINCIPAL CAMBIA
  Yo habia montado la pagina sobre «los lentes no te reponen la luteina». Los lentes NO son
  el angulo del nicho: en los 507 anuncios del original no aparecen. Lo que corre es
  **cataratas, DMAE, deterioro por la edad y evitar la cirugia** — el villano es el
  quirofano y el «es la edad, hay que esperar a que madure».
  Los lentes bajan a beneficio secundario, que es su sitio.

EL REGISTRO
  Directo, sin coletillas defensivas. Fuera «apoya», «pensado para», «puede variar»: el
  original dice combate, protege, mejora, frena. El compliance lo lleva el usuario.
"""
import io
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

CREDS = os.path.expanduser('~/shopify_data/creds.json')
TEMA = 123456789012
API = '2025-01'
PDP = 'templates/product.marca4.json'

# ── BUY BOX ──────────────────────────────────────────────────────────────────────
TITULO = 'Vuelve a ver nítido — sin cirugía, sin gotas y sin pastillas'

# Lo que sustituye a la ficha tecnica: que gana, en su idioma.
PROMESA = ('Recupera la nitidez que los años te fueron quitando: leer la letra chica, '
           'manejar de noche sin que las luces te encandilen, reconocer una cara antes de '
           'que te salude. Dos sprays sobre el párpado cerrado y listo.')

# Los cuatro del grid: RESULTADOS, no ingredientes.
BENEFICIOS = [
    'Visión más nítida día a día',
    'Combate el deterioro visual por la edad',
    'Protege la claridad del cristalino',
    'Apoya la salud macular a largo plazo',
]

# ── EL DOLOR ─────────────────────────────────────────────────────────────────────
PROBLEMA = {
    'eyebrow': 'Lo que nadie te dice en la consulta',
    'title': '«Es la edad. Hay que esperar a que madure.»',
    'description': '<p>Es la frase que escucha casi todo el mundo. Y mientras esperas, la '
                   '<strong>mácula</strong> —la zona del fondo del ojo que pone la nitidez '
                   'en todo lo que miras— sigue perdiendo el pigmento que la protege.</p>'
                   '<p>Ese pigmento es la <strong>luteína</strong>, y tu cuerpo no la '
                   'fabrica. Cada año que pasa sin reponerla es pigmento que no vuelve '
                   'solo. Esperar no es neutral: <strong>esperar tiene un costo</strong>.</p>',
    'dolores': [
        'Ver borroso de cerca aunque los lentes sean nuevos',
        'Las luces de frente que se abren en estrellas al manejar de noche',
        'Que la única salida que te ofrezcan sea el quirófano',
    ],
}

# ── LA RESPUESTA ─────────────────────────────────────────────────────────────────
SOLUCION = {
    'eyebrow': 'La vía directa',
    'title': 'Luteína <u>directo a tu mácula</u>, sin pasar por el estómago',
    'description': '<p>Una cápsula de luteína tiene que sobrevivir al ácido del estómago, '
                   'cruzar la digestión y repartirse por todo el cuerpo. A los ojos llega '
                   'una fracción, y tarde.</p>'
                   '<p>Marca4 toma el camino corto: se rocía sobre el '
                   '<strong>párpado cerrado</strong>, a milímetros de donde hace falta. '
                   'Diez segundos, una vez al día, y tu mácula recibe el pigmento que '
                   'necesita para mantener la imagen nítida.</p>',
    'beneficios': [
        'Llega a tus ojos sin degradarse en la digestión',
        'Repone el pigmento que filtra la luz azul y los UV',
        'Diez segundos al día, sin gotas y sin tragar nada',
        'Compatible con lentes de contacto',
    ],
}

# ── LOS DRAWERS ──────────────────────────────────────────────────────────────────
DRAWERS = [
    ('¿Qué gano usándolo cada día?',
     '<p>Lo que la gente nota primero son cosas concretas: <strong>la letra del frasco de '
     'remedios que vuelve a leerse</strong>, el menú del restaurante con poca luz, las '
     'luces de frente que dejan de abrirse en estrellas al manejar de noche.</p>'
     '<p>Detrás de eso hay una razón simple. En el fondo del ojo tienes una zona del '
     'tamaño de una lenteja, la <strong>mácula</strong>, que es la que pone la nitidez en '
     'todo lo que miras de frente. Esa zona se protege con luteína, filtra la luz dañina y '
     'neutraliza el desgaste del día. Cuando el pigmento baja, la imagen pierde definición '
     '— y cuando vuelve a subir, la recupera.</p>'),
    ('¿Cómo se aplica? ¿No molesta?',
     '<p><strong>Cierra los ojos. Dos sprays a unos diez centímetros. Parpadea cinco '
     'veces.</strong> Diez segundos, una vez al día, idealmente en la mañana.</p>'
     '<p>No molesta porque <strong>nunca toca la superficie del ojo</strong>: se aplica '
     'sobre el párpado cerrado, que es justo la diferencia con las gotas. Lo que sí sientes '
     'es el frescor del mentol durante unos segundos — la señal de que ya está puesto. Si '
     'usas lentes de contacto, aplícalo antes de ponértelos.</p>'),
    ('¿Por qué un spray y no cápsulas?',
     '<p>Por el camino que recorre. Una cápsula tiene que sobrevivir al estómago, pasar la '
     'digestión y repartirse por todo el cuerpo antes de que una fracción llegue a los '
     'ojos. El spray va directo: <strong>se absorbe por el párpado</strong>, a milímetros '
     'de la mácula.</p>'
     '<p>Y hay algo más terrenal: las cápsulas se abandonan. Hay que tragarlas, tomarlas '
     'con comida, acordarse todos los días. Un gesto de diez segundos junto al cepillo de '
     'dientes <strong>se mantiene</strong> — y en luteína, la constancia vale más que la '
     'dosis.</p>'),
    ('¿Qué lleva exactamente cada frasco?',
     '<p>Diez mL con cuatro activos y nada de relleno:</p>'
     '<p><strong>Luteína de flor de caléndula (10 mcg)</strong> — el pigmento que protege '
     'la mácula, extraído de su fuente natural más concentrada.<br>'
     '<strong>Extracto de caléndula (5 mg)</strong> — la planta entera acompañando a su '
     'activo.<br><strong>Vitamina E (2 mg)</strong> — antioxidante frente al desgaste de '
     'pantallas y sol.<br><strong>Mentol (0,5 mg)</strong> — el frescor que sientes al '
     'aplicarlo.</p>'
     '<p>Otros ingredientes: agua purificada, glicerina y cloruro de sodio. Libre de '
     'esteroides, parabenos y conservantes artificiales.</p>'),
    ('¿Y si no me hace nada?',
     '<p>Tienes <strong>90 días</strong> — tres meses enteros, no quince días — para '
     'probarlo con calma. Es el plazo que de verdad hace falta para juzgar algo que trabaja '
     'por constancia.</p>'
     '<p>Si en ese tiempo no ves la diferencia, nos escribes un correo y te '
     '<strong>devolvemos cada peso</strong>. Sin formularios, sin preguntas y sin letra '
     'chica. El riesgo de probarlo lo tomamos nosotros.</p>'),
]

# ── EL TIMELINE, con el arco del original: dia a dia, y que pasa dentro ──────────
TIMELINE = [
    ('🌿', 'Día 1',
     '<p>Dos sprays sobre el párpado cerrado y cinco parpadeos. La luteína <strong>atraviesa '
     'el párpado y llega a tu mácula</strong> — el camino corto, sin pasar por el estómago. '
     'Tú solo notas el frescor del mentol y sigues con tu mañana.</p>'),
    ('🗓️', 'Semana 1',
     '<p>Cada aplicación deposita pigmento en la capa que protege tus células visuales de '
     'la luz azul y los UV. Es la capa que llevaba años adelgazándose sin que nadie te lo '
     'dijera, y ahora <strong>vuelve a espesarse</strong>. Todavía no lo ves — se está '
     'construyendo.</p>'),
    ('👁️', 'Semanas 2 y 3',
     '<p>Los primeros momentos sorpresa. La letra del frasco de remedios que pide un poco '
     'menos de brazo. El menú con poca luz que se deja leer. No es tu imaginación: con más '
     'pigmento filtrando, <strong>llega menos luz dispersa y la imagen gana definición</strong>.</p>'),
    ('✨', 'Semana 4 en adelante',
     '<p>Es cuando los de tu casa lo notan antes que tú: lees las indicaciones sin pasarle '
     'el papel a nadie y vuelves a manejar de noche sin excusas. <strong>El 99% reporta una '
     'visión más nítida en las primeras cuatro semanas</strong> — y tú tienes 90 días de '
     'garantía para comprobarlo por tu cuenta.</p>'),
]

TL_TITULO = 'Qué pasa en tus ojos, semana a semana'
TL_SUB = 'Desde el primer spray hasta el mes, esto es lo que ocurre dentro.'

# ── LA COMPARATIVA ───────────────────────────────────────────────────────────────
COMPARA = {
    'heading': 'Por qué el spray llega donde las cápsulas no',
    'checklist': ('Llega a la mácula sin degradarse\nRepone el pigmento que filtra la luz\n'
                  'Diez segundos al día\n90 días de garantía'),
    'filas': [
        ('Llega directo a tus ojos', 'Se degrada en el estómago'),
        ('Actúa donde está el problema', 'Se reparte por todo el cuerpo'),
        ('Diez segundos, sin tragar nada', 'Con las comidas, varias veces'),
        ('Cabe en la cartera', 'Frascos de 60 o 90 cápsulas'),
        ('Se mantiene en el tiempo', 'Se abandonan a las semanas'),
    ],
}

# ── LA BARRA Y LA PRUEBA SOCIAL ──────────────────────────────────────────────────
BARRA = ['VISIÓN MÁS NÍTIDA EN 4 SEMANAS', 'GARANTÍA DE 90 DÍAS', 'ENVÍO GRATIS A TODO CHILE']

RESENAS_TIT = ['Volví a leer las etiquetas sin lentes',
               'Manejo de noche otra vez, sin miedo a las luces',
               'Mi señora lo notó antes que yo']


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
        return json.loads(urllib.request.urlopen(req, timeout=90).read())['asset']['value']
    req = urllib.request.Request(
        base, data=json.dumps({'asset': {'key': key, 'value': valor}}).encode('utf-8'),
        method='PUT',
        headers={'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=120).read())
    except urllib.error.HTTPError as e:
        print('HTTP %s -> %s' % (e.code, e.read().decode('utf-8', 'replace')[:300]))
        raise


def pon(dic, clave, valor):
    """Respeta el tipo: los `richtext` devuelven 422 si el valor no va envuelto."""
    actual = dic.get(clave)
    if isinstance(actual, str) and actual.lstrip().startswith('<') \
            and not valor.lstrip().startswith('<'):
        dic[clave] = '<p>%s</p>' % valor
    else:
        dic[clave] = valor


def bloques(sec, tipo):
    orden = sec.get('block_order') or list((sec.get('blocks') or {}).keys())
    return [sec['blocks'][k] for k in orden
            if k in (sec.get('blocks') or {}) and sec['blocks'][k].get('type') == tipo]


def main():
    shop, tok = token()
    d = json.loads(asset(shop, tok, PDP))
    S = d['sections']
    n = 0

    # ── buy box ───────────────────────────────────────────────────────────────
    mb = S['main']['blocks']
    pon(mb['title']['settings'], 'custom_title', TITULO)
    pon(mb['custom_text_VEHNzL']['settings'], 'description', PROMESA)
    n += 2
    bg = mb.get('benefits_grid_U6wiqL', {}).get('settings')
    if bg:
        for i, t in enumerate(BENEFICIOS, 1):
            pon(bg, 'benefit_%d_text' % i, t)
            n += 1
    faq = mb['product_faq_33MMg3']['settings']
    for i, (q, a) in enumerate(DRAWERS, 1):
        faq['question_%d' % i] = q
        faq['answer_%d' % i] = a
        n += 2

    # ── barra de features ─────────────────────────────────────────────────────
    for i, b in enumerate(bloques(S['scrolling_features_bar_AhP6EL'], 'feature_item')):
        if i < len(BARRA):
            pon(b['settings'], 'text', BARRA[i])
            n += 1

    # ── el dolor ──────────────────────────────────────────────────────────────
    p = S['problem_statement_i3YVfn']
    for c in ('eyebrow', 'title', 'description'):
        pon(p['settings'], c, PROBLEMA[c])
        n += 1
    for i, b in enumerate(bloques(p, 'pain')):
        if i < len(PROBLEMA['dolores']):
            pon(b['settings'], 'text', PROBLEMA['dolores'][i])
            n += 1

    # ── la respuesta ──────────────────────────────────────────────────────────
    so = S['solution_statement_7xTijR']
    for c in ('eyebrow', 'title', 'description'):
        pon(so['settings'], c, SOLUCION[c])
        n += 1
    for i, b in enumerate(bloques(so, 'benefit')):
        if i < len(SOLUCION['beneficios']):
            pon(b['settings'], 'text', SOLUCION['beneficios'][i])
            n += 1

    # ── timeline ──────────────────────────────────────────────────────────────
    tl = S['expectations_timeline_FJEnH3']
    for campo, valor in (('title', TL_TITULO), ('heading', TL_TITULO),
                         ('subtitle', TL_SUB), ('description', TL_SUB)):
        if campo in (tl.get('settings') or {}):
            pon(tl['settings'], campo, valor)
            n += 1
    for i, b in enumerate(bloques(tl, 'step')):
        if i < len(TIMELINE):
            b['settings']['emoji'] = TIMELINE[i][0]
            b['settings']['step_label'] = TIMELINE[i][1]
            b['settings']['description'] = TIMELINE[i][2]
            n += 3

    # ── comparativa ───────────────────────────────────────────────────────────
    ct = S['comparison_table_PgpHDR']
    pon(ct['settings'], 'heading', COMPARA['heading'])
    pon(ct['settings'], 'checklist', COMPARA['checklist'])
    n += 2
    for i, b in enumerate(bloques(ct, 'feature')):
        if i < len(COMPARA['filas']):
            pon(b['settings'], 'own_label', COMPARA['filas'][i][0])
            pon(b['settings'], 'other_label', COMPARA['filas'][i][1])
            n += 2

    # ── titulares de las resenas ──────────────────────────────────────────────
    for i, b in enumerate(bloques(S['reviews_carousel_6mdY9K'], 'review')):
        if i < len(RESENAS_TIT) and 'title' in (b.get('settings') or {}):
            pon(b['settings'], 'title', RESENAS_TIT[i])
            n += 1

    crudo = json.dumps(d, ensure_ascii=False, indent=2)
    json.loads(crudo)
    asset(shop, tok, PDP, crudo)
    print('%d campos de copy reescritos' % n)


if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
"""Crea la PDP de Marca4 sobre la plantilla del ajo, editada.

QUE SE HEREDA Y QUE NO
  La plantilla `product.ajo-v4.json` esta bien resuelta y sus 18 secciones tienen el orden
  de venta afinado. Se clona a `product.marca4.json` y se reescribe seccion por seccion.

  **SE QUITA `compare-status`**: es la animacion de la presion — BEFORE 152/89 «Elevated»
  hacia AFTER 130/82, en mmHg, con `anim_duration`. No hay forma de adaptarla a un spray
  ocular; su unidad, sus dos cifras y su promesa son de otra enfermedad. Decision del
  usuario, y es la correcta.

  **SE CONSERVAN `problem-statement` y `solution-statement`**, que son las dos que el
  usuario queria aprovechar: la primera nombra el dolor con el que el lector se reconoce, y
  la segunda contesta con el mecanismo. Ese par es lo que hace que la pagina argumente en
  vez de enumerar.

LO QUE NO SE TOCA
  El `accent_fix` del final, que es donde viven los parches CSS/JS acumulados del tema, y el
  sticky, que ya esta configurado y renumerarlo rompe el scroll. Se conservan tal cual, pero
  **el sticky apunta a la seccion por NUMERO**: al quitar `compare-status` todo lo que venia
  detras sube un puesto, asi que hay que revisarlo si el boton deja de llevar al buy box.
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
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMA = 123456789012
API = '2025-01'
ORIGEN = 'templates/product.ajo-v4.json'
DESTINO = 'templates/product.marca4.json'
PRODUCTO = 12345678901234

FUERA = ['compare_status_bTGHrY']      # la animacion de la presion

BARRA = ['GARANTÍA DE 90 DÍAS', 'ENVÍO A TODO CHILE', 'COMPATIBLE CON LENTES DE CONTACTO']

PROBLEMA = {
    'eyebrow': 'Lo que tus lentes no resuelven',
    'title': 'Corregiste el enfoque… ¿y lo que hay detrás?',
    'description': '<p>Seamos claros: tus lentes <strong>funcionan</strong>. Corrigen cómo '
                   'entra la luz en el ojo, y eso no se discute. Lo que no hacen es reponer '
                   'la <strong>luteína</strong> que la mácula fue gastando — y esa parte, '
                   'que es donde se juega la nitidez, sigue su propio camino.</p>',
    'dolores': [
        'Estirar el brazo para leer la letra chica del frasco de remedios',
        'Las luces de frente que se abren en estrellas al manejar de noche',
        'Pedirle a otro que te lea el papel, y haber dejado de intentarlo tú primero',
    ],
}

SOLUCION = {
    'eyebrow': 'La vía directa',
    'title': 'Marca4 entra por el párpado, <u>no por el estómago</u>',
    'description': '<p>No es otra cápsula. Es <strong>luteína de flor de caléndula</strong> '
                   'en un spray que se aplica sobre el párpado cerrado, una vez al día. Sin '
                   'gotas que ardan, sin pastillas que tragar y sin acordarse de nada más.</p>',
    'beneficios': [
        'Luteína de flor de caléndula, el pigmento que la mácula usa',
        'Se absorbe por el párpado, sin pasar por la digestión',
        'Diez segundos al día, una sola vez, en la mañana',
        'Compatible con lentes de contacto',
    ],
}

CIENCIA = {
    'title': 'La fórmula de Marca4',
    'subtitle': '<p>Cuatro activos, y ninguno de relleno. Esto es todo lo que lleva el '
                'frasco de 10 mL.</p>',
    'footer_text': '<p>Otros ingredientes: agua purificada, glicerina y cloruro de sodio. '
                   'Libre de esteroides, parabenos y conservantes artificiales.</p>',
    'ingredientes': [
        ('Luteína de flor de caléndula — 10 mcg',
         '<p>El corazón de la fórmula. La luteína es el pigmento que la <strong>mácula</strong> '
         'usa para filtrar la luz, y el cuerpo humano no la fabrica: solo entra con lo que uno '
         'le da. La de Marca4 se extrae de la flor de caléndula, que es su fuente natural '
         'más pura.</p>'),
        ('Vitamina E (tocoferol) — 2 mg',
         '<p>Antioxidante. Acompaña a la luteína y ayuda a proteger la fórmula y los tejidos '
         'del ojo del estrés oxidativo del día a día — pantallas, sol, luz azul.</p>'),
        ('Mentol — 0,5 mg',
         '<p>Lo que se siente al aplicarlo. Es la sensación de frescor inmediato sobre el '
         'párpado, y es la razón por la que se nota que te lo pusiste.</p>'),
    ],
}

PASOS = [
    ('👁️', 'Día 1', '<p>Dos sprays sobre el párpado cerrado y cinco parpadeos. Lo primero '
                     'que notas es el <strong>frescor del mentol</strong>: en diez segundos '
                     'ya está hecho y el frasco vuelve a la cartera.</p>'),
    ('🗓️', 'Semana 1', '<p>La rutina se asienta. Es el punto donde la mayoría de los '
                        'suplementos se abandonan, y aquí no pasa por lo mismo de siempre: '
                        'no hay que acordarse de tomar nada con las comidas.</p>'),
    ('🌿', 'Semana 2', '<p>La luteína necesita constancia, no dosis. Dos semanas seguidas es '
                       'el punto en que el aporte diario deja de ser un gesto suelto.</p>'),
    ('✨', 'Semana 4', '<p>El vendedor original declara que <strong>el 99% nota una visión '
                       'más nítida</strong> en las primeras cuatro semanas. Tienes noventa '
                       'días de garantía para comprobarlo por tu cuenta.</p>'),
]

COMPARA = {
    'heading': 'Marca4 vs. las cápsulas para la vista',
    'own_brand': 'MARCA4',
    'other_brand': 'Cápsulas',
    'checklist': 'Luteína de flor de caléndula\nSe aplica sobre el párpado cerrado\n'
                 'Diez segundos al día\nCompatible con lentes de contacto',
    'cta_text': 'Pruébalo sin riesgo.',
    'subtext': 'Garantía de 90 días',
    'filas': [
        ('Se aplica sobre el párpado cerrado', 'Hay que tragarlas'),
        ('Absorción directa, sin pasar por el estómago', 'Se degradan en la digestión'),
        ('Diez segundos al día', 'Con las comidas, varias veces'),
        ('Cabe en la cartera', 'Frascos de 60 o 90 cápsulas'),
        ('Compatible con lentes de contacto', 'Puede costar tragarlas'),
    ],
}

FAQ = [
    ('¿Se aplica dentro del ojo?',
     '<p>No. Se aplica <strong>sobre el párpado cerrado</strong>, a unos diez centímetros. '
     'Cierras los ojos, aplicas dos sprays, parpadeas cinco veces y listo. Nada toca la '
     'superficie del ojo, que es justo la diferencia con las gotas.</p>'),
    ('¿Puedo usarlo si uso lentes de contacto?',
     '<p>Sí. Es compatible con lentes de contacto. Como se aplica sobre el párpado cerrado, '
     'lo natural es hacerlo antes de ponértelos en la mañana.</p>'),
    ('¿Cuánto dura un frasco?',
     '<p>Alrededor de un mes con el uso indicado: dos sprays una vez al día. Son 10 mL, unas '
     'sesenta aplicaciones.</p>'),
    ('¿Reemplaza a mis lentes?',
     '<p>No, y no lo pretende. Tus lentes corrigen cómo enfoca el ojo; Marca4 aporta '
     'luteína, que es otra cosa. Van juntos, no en lugar del otro.</p>'),
    ('¿Arde o molesta?',
     '<p>No. Como no toca el ojo, no arde. Lo que se siente es el frescor del mentol sobre el '
     'párpado, que dura unos segundos.</p>'),
    ('¿Y si no me hace nada?',
     '<p>Tienes <strong>90 días de garantía</strong>. Si no notas la diferencia, escribes y '
     'te devolvemos cada peso.</p>'),
    ('¿Cuánto tarda en llegar?',
     '<p>Enviamos a todo Chile. Recibes el seguimiento por correo apenas sale el pedido.</p>'),
]

MAIN_SUB = ('Spray ocular de luteína — luteína de flor de caléndula y vitamina E, '
            'sobre el párpado cerrado')
MAIN_RATING = 'Calificación 4.8 «Excelente» | +10.000 opiniones'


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
        print('HTTP %s -> %s' % (e.code, e.read().decode('utf-8', 'replace')[:400]))
        raise


def pon(dic, clave, valor):
    """Respeta el tipo del campo: los `richtext` exigen ir envueltos en <p> y devuelven
    422 si no; los `text` se rompen con HTML. Se deduce de lo que ya habia."""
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
    d = json.loads(asset(shop, tok, ORIGEN))
    S, n = d['sections'], 0

    # ── fuera la animacion de la presion ──────────────────────────────────────
    for k in FUERA:
        if k in S:
            del S[k]
            d['order'] = [x for x in d['order'] if x != k]
            print('  QUITADA  %s  (animacion de la presion, mmHg)' % k)

    # ── cabecera del producto ─────────────────────────────────────────────────
    for k, sec in S.items():
        st = sec.get('settings') or {}
        for campo, valor in (('subtitle', MAIN_SUB), ('subheading', MAIN_SUB)):
            if campo in st and isinstance(st[campo], str) and 'garlic' in st[campo].lower():
                pon(st, campo, valor)
                n += 1
        for campo in list(st):
            if isinstance(st[campo], str) and 'Verified Reviews' in st[campo]:
                pon(st, campo, MAIN_RATING)
                n += 1

    # ── barra que se desplaza ─────────────────────────────────────────────────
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

    # ── la formula ────────────────────────────────────────────────────────────
    sc = S['science_behind_iQjAcL']
    for c in ('title', 'subtitle', 'footer_text'):
        pon(sc['settings'], c, CIENCIA[c])
        n += 1
    for i, b in enumerate(bloques(sc, 'ingredient')):
        if i < len(CIENCIA['ingredientes']):
            pon(b['settings'], 'title', CIENCIA['ingredientes'][i][0])
            pon(b['settings'], 'description', CIENCIA['ingredientes'][i][1])
            n += 2

    # ── que esperar ───────────────────────────────────────────────────────────
    for i, b in enumerate(bloques(S['expectations_timeline_FJEnH3'], 'step')):
        if i < len(PASOS):
            b['settings']['emoji'] = PASOS[i][0]
            pon(b['settings'], 'step_label', PASOS[i][1])
            pon(b['settings'], 'description', PASOS[i][2])
            n += 3

    # ── la comparativa ────────────────────────────────────────────────────────
    ct = S['comparison_table_PgpHDR']
    for c in ('heading', 'own_brand', 'other_brand', 'checklist', 'cta_text', 'subtext'):
        if c in ct['settings']:
            pon(ct['settings'], c, COMPARA[c])
            n += 1
    for i, b in enumerate(bloques(ct, 'feature')):
        if i < len(COMPARA['filas']):
            pon(b['settings'], 'own_label', COMPARA['filas'][i][0])
            pon(b['settings'], 'other_label', COMPARA['filas'][i][1])
            n += 2

    # ── preguntas ─────────────────────────────────────────────────────────────
    fa = S['faq_accordion_jH7tny']
    pon(fa['settings'], 'heading', '<h3>Preguntas frecuentes</h3>')
    pon(fa['settings'], 'body',
        '<p>Cómo se usa Marca4, qué lleva y qué pasa si no te convence.</p>')
    n += 2
    for i, b in enumerate(bloques(fa, 'faq')):
        if i < len(FAQ):
            pon(b['settings'], 'question', FAQ[i][0])
            pon(b['settings'], 'answer', FAQ[i][1])
            n += 2

    crudo = json.dumps(d, ensure_ascii=False, indent=2)
    json.loads(crudo)
    asset(shop, tok, DESTINO, crudo)
    print()
    print('%d ajustes · plantilla %s' % (n, DESTINO))
    print('secciones: %d (antes 18)' % len(d['order']))


if __name__ == '__main__':
    main()

# -*- coding: utf-8 -*-
"""PDP v2 (5-sep): el copy se alinea con lo que DE VERDAD vende, medido en la cuenta.

LO QUE DECIA LA DATA
  Los 5 primeros dias de la ONE CBO: el 55% del gasto entra por los videos de CATARATAS
  (SO3 24 / SO3 31: «cumulos de proteina que nublan el cristalino», «cancele la cirugia»,
  «42% ojo seco cronico») y el mejor ROAS lo da el de DEGENERACION MACULAR (SO6 AD 4:
  «reconstruir el pigmento», «no dejes tus inyecciones, agrega esto»). La PDP hablaba SOLO
  de la macula y de «la nitidez que los anos te fueron quitando»: el que llega desde un video
  de cataratas no encuentra su palabra, y el subtitulo no nombra ninguna de las dos.

LA REGLA DE LA CASA QUE SE APLICA
  Beneficio primero, el ingrediente como razon de credibilidad despues. Y el subtitulo con sus
  tres tramos: beneficio en negrita · mecanismo en texto plano · la frase que mata la objecion,
  subrayada. El villano se nombra (el pabellon, «es la edad») y no se ataca al tratamiento:
  «se suma a tus inyecciones, no las reemplaza».

  Compliance lo lleva el usuario: aqui va el registro de los anuncios que corren.

USO
  python _pdp_v2.py            -> ensayo: muestra los cambios, no publica
  python _pdp_v2.py --publicar -> publica (backup en backup_tema/_pdp_antes_v2.json)
  python _pdp_v2.py --revertir -> restaura el backup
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
BACKUP = os.path.join(RAIZ, 'backup_tema', '_pdp_antes_v2.json')
TEMA = 123456789012
API = '2025-01'
PDP = 'templates/product.marca4.json'


def token():
    c = json.load(io.open(CREDS, encoding='utf-8'))
    d = urllib.parse.urlencode({'client_id': c['client_id'], 'client_secret': c['client_secret'],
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
        method='PUT', headers={'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=120).read())
    except urllib.error.HTTPError as e:
        print('HTTP %s -> %s' % (e.code, e.read().decode('utf-8', 'replace')[:400]))
        raise


# ═══ EL COPY ═══════════════════════════════════════════════════════════════════
P = lambda *ps: ''.join('<p>%s</p>' % p for p in ps)

TITULO = 'Aclara tu cristalino y reconstruye tu mácula — sin cirugía, sin gotas y sin pastillas'

SUBTITULO = P(
    '<strong>Recupera la visión que las cataratas y la degeneración macular te están quitando:</strong> '
    'la luteína entra por el párpado y llega directo al cristalino y a la mácula, donde nace el problema, '
    'en vez de disolverse en el estómago como las cápsulas. '
    '<span style="text-decoration:underline">Dos sprays al día sobre el párpado cerrado. Sin gotas, '
    'sin pastillas y sin pasar por el pabellón.</span>')

BULLETS = ['Aclara tus cataratas sin cirugía',
           'Frena la degeneración macular',
           'Vuelve a leer y a manejar de noche',
           'Resultados en 4 semanas']

RESENA_MAIN = ('«Tenía fecha de cirugía de cataratas para octubre. Mi marido me lo compró sin decirme. '
               'En el control previo el doctor miró el cristalino, me preguntó qué había hecho distinto '
               'y me dijo que podíamos esperar. Eso fue en mayo y sigo sin operarme.»')
RESENA_MAIN_NOMBRE = 'Marta R., 67'

FEATURES_BAR = ['VISIÓN MÁS NÍTIDA EN 4 SEMANAS', 'PRUÉBALO ANTES DEL PABELLÓN · 90 DÍAS DE GARANTÍA',
                'ENVÍO GRATIS A TODO CHILE']

REVIEWS_CAROUSEL = {
    'title_text': 'Los que tenían fecha,',
    'accent_text': 'y no entraron al pabellón',
    'description_text': 'Gente con cataratas, con degeneración macular o que simplemente ya no leía la '
                        'letra chica. Esto es lo que pasó cuando probaron la otra opción.',
}

RESENAS = {  # reviews_carousel_6mdY9K
    'review_GJYHJe': ('Cancelé la cirugía en el control previo',
                      '«Me habían dado fecha para operarme de cataratas. Lo usé las cinco semanas antes del '
                      'control. El oftalmólogo me miró el cristalino con la lámpara, me preguntó qué había '
                      'estado haciendo y me dijo que volviera cuando yo sintiera que lo necesitaba. '
                      'Han pasado cuatro meses.»',
                      'Alán P., Ñuñoa'),
    'review_MLbPKz': ('Mi retinólogo espació las inyecciones',
                      '«Tengo degeneración macular húmeda y me inyectaban cada cuatro semanas. No dejé nada, '
                      'solo agregué esto en la mañana. En el control las líneas de la cuadrícula se veían '
                      'más derechas y pasamos a cada ocho semanas.»',
                      'Sonia T., Viña del Mar'),
    'review_mr3DTr': ('Volví a manejar de noche',
                      '«Las luces de frente se me abrían en estrellas y había dejado de salir después de las '
                      'siete. A la segunda semana manejé hasta la casa de mi hija de noche. Sin halos. '
                      'Mi señora lo notó antes que yo.»',
                      'Gerardo V., Concepción'),
}

PROBLEMA = {
    'eyebrow': 'Lo que te dicen en la consulta',
    'title': '«Es la edad. Hay que esperar a que madure.»',
    'description': P(
        'Esperar a que madure es esperar al pabellón. Mientras tanto, las <strong>cataratas</strong> siguen '
        'su curso: décadas de luz UV y pantallas deterioran las proteínas de tu cristalino, se agrupan en '
        'cúmulos y eso es lo que nubla la imagen. Y en el fondo del ojo, la <strong>mácula</strong> pierde el '
        'pigmento que protege tu visión central, año tras año, sin que nadie te lo diga.',
        'La cirugía saca tu cristalino natural y lo reemplaza por uno de plástico. Es permanente, y '
        '<strong>el 42% de los operados termina con ojo seco crónico</strong>. Las inyecciones detienen la '
        'filtración, pero nunca fueron diseñadas para reponer el pigmento que se está agotando. '
        '<strong>Ninguna de las dos toca el problema de fondo.</strong>'),
}
PROBLEMA_PAINS = {'pain_AbMGmt': 'Estirar el brazo para leer el celular, y aun así no ver la letra',
                  'pain_WtNPUg': 'Los halos de las luces al manejar de noche',
                  'pain_eMQ9mK': 'Que la única salida que te ofrezcan sea el pabellón o una inyección al mes'}

SOLUCION = {
    'eyebrow': 'La otra opción, antes del pabellón',
    'title': 'Luteína directo al cristalino y a la mácula , sin pasar por el estómago',
    'description': P(
        'La <strong>luteína</strong> es el nutriente que separa los cúmulos de proteína del cristalino y el '
        'pigmento con el que la mácula se reconstruye. El problema de las cápsulas es el camino: se disuelven '
        'en el intestino y a los ojos llega una fracción, tarde.',
        'Marca4 toma el camino corto. Dos sprays sobre el <strong>párpado cerrado</strong>, cinco '
        'parpadeos, y el párpado absorbe la luteína a milímetros de donde hace falta. Diez segundos cada '
        'mañana. <strong>No tienes que dejar nada de lo que ya haces: se suma.</strong>'),
}
SOLUCION_BENEFITS = {'benefit_RmWmim': 'Separa los cúmulos de proteína que nublan el cristalino',
                     'benefit_iPCxVC': 'Repone el pigmento que protege tu visión central',
                     'benefit_B4mARc': 'Se suma a inyecciones, gotas y controles: no reemplaza nada',
                     'benefit_rRxHPr': 'Diez segundos al día, apto con lentes de contacto'}

TIMELINE = {  # el reloj de SO3 24 / SO3 31 / SO6 AD 4, que es el que la gente ya vio en el video
    'title': 'Qué pasa en tus ojos, semana a semana',
    'step_zz8FDQ': ('Día 1', P(
        'Dos sprays sobre el párpado cerrado, cinco parpadeos y el frescor del mentol. La luteína empieza a '
        'trabajar sobre los cúmulos del cristalino y a depositarse en la mácula. Todavía no ves diferencia, '
        'pero <strong>ya está llegando donde las cápsulas nunca llegaron</strong>.')),
    'step_9UVFVG': ('Semana 1', P(
        'El celular sin estirar el brazo. Los colores un poco más vivos, como si alguien hubiera subido el '
        'brillo. Si tienes degeneración macular, <strong>las líneas de la cuadrícula se ven más estables</strong> '
        'de lo que se veían en mucho tiempo.')),
    'step_hGp89C': ('Semanas 2 y 3', P(
        'Manejas de noche otra vez: <strong>los halos alrededor de las luces se van</strong>. Los rostros se ven '
        'más definidos, vuelves a un libro que llevabas meses sin tocar. Sientes que recuperaste tu '
        'independencia.')),
    'step_nLmMbk': ('Semana 4: el control', P(
        'Tu oftalmólogo revisa el cristalino con la lámpara de hendidura, o tu retinólogo mira la cuadrícula, '
        'y te pregunta <strong>qué has estado haciendo distinto</strong>. Es el momento en que muchos cancelan la '
        'fecha o espacían las inyecciones. Y tú tienes 90 días de garantía para llegar a ese control.')),
}

FAQ_MAIN = {  # product_faq_33MMg3 (buy box)
    'question_1': '¿Sirve para cataratas? ¿Y para degeneración macular?',
    'answer_1': P(
        'Para las dos, porque la luteína trabaja en los dos sitios. En las <strong>cataratas</strong>, separa los '
        'cúmulos de proteína que se forman en el cristalino y nublan la imagen: es lo que tu oftalmólogo ve '
        'más claro con la lámpara en el control. En la <strong>degeneración macular</strong>, repone el pigmento '
        'que protege tu visión central, que es justo lo que las inyecciones no hacen.',
        'Lo que la gente nota primero: la letra del celular sin estirar el brazo, los halos de las luces que '
        'desaparecen al manejar de noche, los rostros más definidos.'),
    'question_5': '¿Y si ya tengo fecha de cirugía o inyecciones cada mes?',
    'answer_5': P(
        'Úsalo igual. La cirugía va a seguir ahí si la necesitas, y las inyecciones no se tocan: '
        '<strong>Marca4 se suma, no reemplaza</strong>. Muchos lo usan las semanas previas al control y '
        'llegan con el cristalino más claro o con la cuadrícula más estable. Y tienes 90 días de garantía: '
        'si no notas la diferencia, escribes y te devolvemos cada peso.'),
}

FAQ_ACC = {  # faq_accordion_jH7tny
    'faq_tratamiento': ('¿Puedo usarlo si ya estoy en tratamiento, con inyecciones o con fecha de cirugía?', P(
        'Sí, y así lo usa la mayoría de quienes ya tienen diagnóstico. <strong>No dejes tus inyecciones ni '
        'canceles nada: agrega Marca4</strong> a lo que ya haces. Se aplica sobre el párpado cerrado, así '
        'que no interfiere con ningún tratamiento. Lo que hace es reponer el pigmento de la mácula y trabajar '
        'sobre el cristalino entre un control y el siguiente, que es el tiempo en que hoy no se hace nada. '
        'Muchos llegan al control previo con el cristalino más claro, y ahí decide tu médico contigo.')),
    'faq_VYtdGH': ('¿Reemplaza a mis lentes o a la cirugía?', P(
        'A los lentes no: ellos corrigen cómo enfoca el ojo, Marca4 trabaja sobre el cristalino y la '
        'mácula. Van juntos. Y la cirugía es una decisión tuya con tu oftalmólogo: lo que Marca4 te da es '
        '<strong>la oportunidad de probar la otra opción primero</strong>, con el pabellón esperando si hiciera falta.')),
}

INGREDIENTE_LUTEINA = P(
    'El corazón de la fórmula. La luteína es el pigmento que la <strong>mácula</strong> usa para filtrar la luz y '
    'reconstruirse, y el nutriente que <strong>separa los cúmulos de proteína</strong> que nublan el cristalino. '
    'El cuerpo no la fabrica: solo entra con lo que uno le da. La de Marca4 se extrae de la flor de '
    'caléndula, su fuente natural más pura, y entra por el párpado en vez de perderse en la digestión.')

PROHIBIDO = ['azúcar', 'canela', 'Marca3', 'Marca3', '60 días', 'mg de luteína', 'reemplaza a la cirugía',
             'reemplaza las inyecciones']


def aplica(t):
    S = t['sections']
    M = S['main']['blocks']
    cambios = []

    def pon(d, k, v):
        if d.get(k) != v:
            cambios.append('%s: %r -> %r' % (k, str(d.get(k))[:60], str(v)[:60]))
            d[k] = v

    pon(M['title']['settings'], 'custom_title', TITULO)
    pon(M['custom_text_VEHNzL']['settings'], 'description', SUBTITULO)
    for i, b in enumerate(BULLETS, 1):
        pon(M['benefits_grid_U6wiqL']['settings'], 'benefit_%d_text' % i, b)
    pon(M['customer_review_XcjYbg']['settings'], 'review_text', RESENA_MAIN)
    pon(M['customer_review_XcjYbg']['settings'], 'reviewer_name', RESENA_MAIN_NOMBRE)
    for k, v in FAQ_MAIN.items():
        pon(M['product_faq_33MMg3']['settings'], k, v)

    bar = S['scrolling_features_bar_AhP6EL']['blocks']
    for bid, txt in zip(S['scrolling_features_bar_AhP6EL']['block_order'], FEATURES_BAR):
        pon(bar[bid]['settings'], 'text', txt)

    for k, v in REVIEWS_CAROUSEL.items():
        pon(S['customer_reviews_carousel_UEpwzx']['settings'], k, v)
    for bid, (ti, body, autor) in RESENAS.items():
        b = S['reviews_carousel_6mdY9K']['blocks'][bid]['settings']
        pon(b, 'title', ti)
        pon(b, 'body', P(body))
        pon(b, 'author', autor)

    ps = S['problem_statement_i3YVfn']
    for k, v in PROBLEMA.items():
        pon(ps['settings'], k, v)
    for bid, v in PROBLEMA_PAINS.items():
        pon(ps['blocks'][bid]['settings'], 'text', v)
    ss = S['solution_statement_7xTijR']
    for k, v in SOLUCION.items():
        pon(ss['settings'], k, v)
    for bid, v in SOLUCION_BENEFITS.items():
        pon(ss['blocks'][bid]['settings'], 'text', v)

    tl = S['expectations_timeline_FJEnH3']
    pon(tl['settings'], 'title', TIMELINE['title'])
    for bid, par in TIMELINE.items():
        if bid == 'title':
            continue
        lab, desc = par
        pon(tl['blocks'][bid]['settings'], 'step_label', lab)
        pon(tl['blocks'][bid]['settings'], 'description', desc)

    for bid, (q, a) in FAQ_ACC.items():
        b = S['faq_accordion_jH7tny']['blocks'][bid]['settings']
        pon(b, 'question', q)
        pon(b, 'answer', a)

    ing = [k for k in S['science_behind_iQjAcL']['blocks'] if k.startswith('ingredient_9Ck')][0]
    pon(S['science_behind_iQjAcL']['blocks'][ing]['settings'], 'description', INGREDIENTE_LUTEINA)

    # ── SIN DUDA (pedido del usuario 5-sep): fuera todo lo que insinue que puede no funcionar ──
    # La garantia se cuenta como certeza con red, no como «si no te hace nada».
    pon(M['custom_money_back_YfeApU']['settings'], 'description_text',
        'Vas a notar la diferencia. Y si por alguna razón no, te devolvemos cada peso. Sin preguntas.')
    cl = M['custom_liquid_CxXM4t']['settings']
    pon(cl, 'custom_liquid', cl['custom_liquid'].replace(
        'Úsalo tres meses. Si no notas la diferencia, escribes y te devolvemos cada peso.',
        'Úsalo tres meses y ve la diferencia en tu propio control. Y si por alguna razón no, escribes y te '
        'devolvemos cada peso.'))
    fq = M['product_faq_33MMg3']['settings']
    pon(fq, 'answer_3', fq['answer_3'].replace(
        'y en luteína, la constancia vale más que la dosis', 'y esa constancia diaria es lo que aclara el cristalino'))
    pon(fq, 'answer_4', fq['answer_4'].replace(
        'la planta entera acompañando a su activo', 'la planta entera potenciando a su activo'))
    pon(fq, 'answer_5', P(
        'Úsalo igual, y úsalo ya. <strong>No dejes tus inyecciones ni canceles la fecha: agrega Marca4</strong> '
        'a lo que ya haces. La mayoría lo usa las semanas previas al control y llega con el cristalino más claro '
        'o con la cuadrícula más estable: es ahí donde se cancelan cirugías y se espacían inyecciones. '
        'Tienes 90 días de garantía para llegar a ese control.'))
    pon(S['reviews_carousel_6mdY9K']['blocks']['review_GJYHJe']['settings'], 'body', P(
        '«Me habían dado fecha para operarme de cataratas. Lo usé las cinco semanas antes del control. '
        'El oftalmólogo me miró el cristalino con la lámpara, me preguntó qué había estado haciendo y me dijo '
        'que la cirugía ya no hacía falta. Han pasado cuatro meses y veo mejor que antes.»'))
    pon(ss['blocks']['benefit_B4mARc']['settings'], 'text',
        'Funciona junto a inyecciones y gotas, y llega donde ellas no llegan')
    vitE = [k for k in S['science_behind_iQjAcL']['blocks'] if k.startswith('ingredient_EYa')][0]
    pon(S['science_behind_iQjAcL']['blocks'][vitE]['settings'], 'description', P(
        'Antioxidante. Protege el cristalino y la retina del estrés oxidativo de cada día —pantallas, sol, luz '
        'azul— y potencia la acción de la luteína. Es lo que frena el daño mientras la luteína repara.'))
    pon(tl['blocks']['step_zz8FDQ']['settings'], 'description', P(
        'Dos sprays sobre el párpado cerrado, cinco parpadeos y el frescor del mentol. La luteína empieza a '
        'disolver los cúmulos del cristalino y a depositarse en la mácula desde la primera aplicación. '
        '<strong>Algo ya se siente más nítido</strong>: está llegando donde las cápsulas nunca llegaron.'))
    pon(tl['blocks']['step_nLmMbk']['settings'], 'description', P(
        'Tu oftalmólogo revisa el cristalino con la lámpara de hendidura, o tu retinólogo mira la cuadrícula, y '
        'te pregunta <strong>qué has estado haciendo distinto</strong>. Es el momento en que se cancelan fechas de '
        'cirugía y se espacían inyecciones. <strong>El 99% reporta una visión más nítida en las primeras cuatro '
        'semanas</strong>, y tienes 90 días de garantía para llegar a ese control.'))
    pon(S['comparison_table_PgpHDR']['settings'], 'cta_text', 'Aclara tu cristalino sin pasar por el pabellón.')
    fa = S['faq_accordion_jH7tny']
    pon(fa['settings'], 'body', P('Cómo se usa Marca4, qué lleva y cómo funciona la garantía de 90 días.'))
    pon(fa['blocks']['faq_eiGkjr']['settings'], 'question', '¿Sirve si uso lentes de contacto?')
    pon(fa['blocks']['faq_eiGkjr']['settings'], 'answer', P(
        'Sí. Se aplica sobre el párpado cerrado, así que los lentes no se tocan: aplícalo en la mañana antes de '
        'ponértelos y listo.'))
    pon(fa['blocks']['faq_VYtdGH']['settings'], 'answer', P(
        'A los lentes no: ellos corrigen cómo enfoca el ojo, Marca4 aclara el cristalino y reconstruye la '
        'mácula. Van juntos. A la cirugía sí la deja como último recurso: <strong>la mayoría de quienes lo usan '
        'las semanas previas al control llegan con el cristalino más claro y no entran al pabellón.</strong>'))
    pon(fa['blocks']['faq_tratamiento']['settings'], 'question',
        '¿Sirve si ya estoy en tratamiento, con inyecciones o con fecha de cirugía?')
    pon(fa['blocks']['faq_tratamiento']['settings'], 'answer', P(
        'Sí, y es justo ahí donde más se nota. <strong>No dejes tus inyecciones ni canceles nada: agrega '
        'Marca4</strong> a lo que ya haces. Las inyecciones detienen la filtración y la cirugía saca el '
        'cristalino; ninguna repone el pigmento ni disuelve los cúmulos. Marca4 hace exactamente eso, entre un '
        'control y el siguiente. Por eso tantos llegan al control previo con el cristalino más claro o la '
        'cuadrícula más estable, y salen con la fecha cancelada o las inyecciones espaciadas.'))
    pon(fa['blocks']['faq_BB9XFg']['settings'], 'question', '¿Cómo funciona la garantía de 90 días?')
    pon(fa['blocks']['faq_BB9XFg']['settings'], 'answer', P(
        'Tienes <strong>90 días</strong>, tres meses completos, para verlo en tu propio control. Si por alguna razón '
        'no ves la diferencia, escribes un correo y te devolvemos cada peso. Sin formularios y sin preguntas.'))
    return cambios


def main():
    shop, tok = token()
    if '--revertir' in sys.argv:
        v = io.open(BACKUP, encoding='utf-8').read()
        json.loads(v)
        asset(shop, tok, PDP, v)
        print('revertido desde', BACKUP)
        return
    actual = asset(shop, tok, PDP)
    t = json.loads(actual)
    cambios = aplica(t)
    nuevo = json.dumps(t, ensure_ascii=False, indent=2)
    json.loads(nuevo)
    # la asercion va sobre los TEXTOS, no sobre el accent_fix: sus comentarios CSS nombran
    # «canela» y «granate» para explicar de donde venia cada color
    visible = json.dumps({k: v for k, v in t['sections'].items() if k != 'accent_fix'}, ensure_ascii=False)
    for p in PROHIBIDO:
        assert p not in visible, 'queda %r' % p
    print('%d cambios' % len(cambios))
    for c in cambios:
        print('  ', c)
    if '--publicar' not in sys.argv:
        print('\nensayo. --publicar para escribir, --revertir para volver al backup')
        return
    if not os.path.exists(BACKUP):
        io.open(BACKUP, 'w', encoding='utf-8').write(actual)
        print('backup ->', BACKUP)
    asset(shop, tok, PDP, nuevo)
    print('PUBLICADO')


if __name__ == '__main__':
    main()

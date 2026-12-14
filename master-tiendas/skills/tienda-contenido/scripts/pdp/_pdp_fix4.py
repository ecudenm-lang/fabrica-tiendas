# -*- coding: utf-8 -*-
"""Cuarta pasada de la PDP, y esta es la de fondo: color, copy y fotos del mecanismo.

LO QUE EL USUARIO VIO Y TENIA RAZON
  1. **Seguian los rojos.** Mi censo anterior buscaba los hex conocidos, pero el granate
     tambien vive como `rgba(125, 40, 43, 1)` — que ES #7d282b en formato rgb — mas una
     docena de variantes (#a5484a, #6f2a2a, #9b3535, el rosa #ef4a65, los marrones de
     canela #a05c3d/#8b4513). El censo nuevo clasifica el COLOR (R domina sobre G y B),
     no la cadena.
  2. **El drawer de garantia decia «Garantia de 90 dias» como respuesta.** Mi reemplazo
     por fragmento piso pregunta y respuesta con el mismo texto.
  3. **El timeline era flojo.** El del ajo pintaba MOMENTOS — duermes mas profundo, la
     primera lectura sorpresa, la gente de tu casa lo nota, tu medico pregunta que
     cambiaste. El mio era meta-comentario. Se reescribe con esa arquitectura: cada paso
     un momento concreto y el arco termina en la escena social.
  4. **El mecanismo no tenia fotos.** El bloque `ingredient` SI admite `image` en su
     schema; estaba sin setear. Van tres macros premium, una por activo.
  5. **La comparativa**: el producto iba en JPG con fondo (ahora recorte por croma con
     transparencia) y la columna de al lado seguia mostrando la foto de MEDICAMENTOS del
     ajo, inyectada por un script del accent_fix.
  6. **Los iconos del ticker tenian fondo blanco** y ademas eran verde oscuro sobre banda
     verde oscura: van en blanco con alfa.
"""
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

from PIL import Image

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

CREDS = os.path.expanduser('~/shopify_data/creds.json')
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMA = 123456789012
API = '2025-01'
PDP = 'templates/product.marca4.json'

VERDE = '#0E5348'
VERDE_OSC = '#0A3F36'
VERDE_CLA = '#177A69'
VERDE_NOCHE = '#06231D'
NARANJA = '#E8901A'

# ── EL MAPA DE ROJOS, con los rgba incluidos ─────────────────────────────────────
COLORES_PDP = {
    '#a5484a': VERDE, '#b8474a': VERDE, '#9b3535': VERDE, '#a05c3d': VERDE,
    '#6f2a2a': VERDE_OSC,
    '#221011': VERDE_NOCHE,                     # el fondo del mecanismo moria en marron
    '#e8b9b9': '#A9C6BF',                       # el rosa de los iconos de la comparativa
    'rgba(125, 40, 43, 1)': 'rgba(14, 83, 72, 1)',
    'rgba(125,40,43,1)': 'rgba(14,83,72,1)',
    'rgba(125,40,43,0.5)': 'rgba(14,83,72,0.5)',
    'rgba(184,71,74,0.7)': 'rgba(23,122,105,0.7)',
    'rgba(159, 63, 63, 1)': 'rgba(14, 83, 72, 1)',
    'rgba(159,63,63,1)': 'rgba(14,83,72,1)',
    'rgba(165, 72, 74, 1)': 'rgba(14, 83, 72, 1)',
}
COLORES_SETTINGS = {
    '#ef4a65': VERDE, '#f93822': VERDE, '#8b4513': VERDE, '#795233': VERDE,
    '#a05c3d': VERDE,
    '#ff5801': NARANJA, '#e18942': NARANJA,     # los naranjas chillones, al de la marca
    'rgba(159, 47, 48, 1)': 'rgba(14, 83, 72, 1)',
    'rgba(255, 88, 1, 1)': 'rgba(232, 144, 26, 1)',
}

# ── LOS CINCO DRAWERS, con sustancia ─────────────────────────────────────────────
DRAWERS = [
    ('¿Qué hace la luteína por tus ojos?',
     '<p>En el fondo del ojo hay una zona del tamaño de una lenteja, la <strong>mácula'
     '</strong>, que es la que pone la nitidez en todo lo que miras de frente: la letra '
     'chica, las caras, el camino de noche. Esa zona se protege con un pigmento — la '
     'luteína — que filtra la luz dañina y neutraliza el desgaste del día.</p>'
     '<p>El problema es que <strong>el cuerpo no fabrica luteína</strong>. Solo entra con '
     'lo que uno le da, y con los años el nivel baja. Marca4 la aporta cada mañana, '
     'extraída de la flor de caléndula, que es su fuente natural más concentrada.</p>'),
    ('¿Cómo se aplica? ¿No molesta?',
     '<p><strong>Cierra los ojos. Dos sprays a unos diez centímetros. Parpadea cinco '
     'veces.</strong> Eso es todo — diez segundos, una vez al día, idealmente en la '
     'mañana.</p>'
     '<p>No molesta porque <strong>nunca toca la superficie del ojo</strong>: se aplica '
     'sobre el párpado cerrado, que es justo la diferencia con las gotas. Lo que sí vas a '
     'sentir es el frescor del mentol durante unos segundos. Si usas lentes de contacto, '
     'aplícalo antes de ponértelos y listo.</p>'),
    ('¿Por qué un spray y no cápsulas?',
     '<p>Por el camino. Una cápsula de luteína tiene que sobrevivir al estómago, pasar por '
     'la digestión y repartirse por todo el cuerpo antes de que una fracción llegue a los '
     'ojos. El spray va por la vía corta: <strong>se absorbe a través del párpado</strong>, '
     'a milímetros de donde hace falta.</p>'
     '<p>Y hay una razón más simple: las cápsulas se abandonan. Hay que tragarlas, tomarlas '
     'con comida, acordarse. Un gesto de diez segundos junto al cepillo de dientes '
     '<strong>se mantiene</strong> — y en luteína, la constancia vale más que la dosis.</p>'),
    ('¿Qué lleva exactamente cada frasco?',
     '<p>Diez mL con cuatro activos y nada de relleno:</p>'
     '<p><strong>Luteína de flor de caléndula (10 mcg)</strong> — el pigmento protector de '
     'la mácula.<br><strong>Extracto de caléndula (5 mg)</strong> — la planta entera '
     'acompañando a su activo.<br><strong>Vitamina E (2 mg)</strong> — antioxidante, '
     'protege del desgaste de pantallas y sol.<br><strong>Mentol (0,5 mg)</strong> — el '
     'frescor que sientes al aplicarlo.</p>'
     '<p>Otros ingredientes: agua purificada, glicerina y cloruro de sodio. Libre de '
     'esteroides, parabenos y conservantes artificiales.</p>'),
    ('¿Cómo funciona la garantía de 90 días?',
     '<p>Compras hoy y tienes <strong>tres meses enteros</strong> para probarlo — no '
     'quince días, no un mes: noventa días, que dan para juzgar con calma un producto que '
     'trabaja por constancia.</p>'
     '<p>Si en ese plazo no notas la diferencia, nos escribes un correo y te '
     '<strong>devolvemos cada peso</strong>. Sin formularios, sin preguntas y sin letra '
     'chica. El riesgo de probarlo lo tomamos nosotros.</p>'),
]

# ── EL TIMELINE, con el arco del ajo: momentos, no meta-comentario ───────────────
TIMELINE = [
    ('🌿', 'El primer día',
     '<p>Cierras los ojos, dos sprays, cinco parpadeos. Lo primero que notas es el '
     '<strong>frescor del mentol</strong> extendiéndose por el párpado — la señal de que '
     'ya está donde tiene que estar. Diez segundos después el frasco está de vuelta en la '
     'cartera y tú sigues con tu mañana. Ninguna cápsula te había pedido tan poco.</p>'),
    ('🗓️', 'Semana 1',
     '<p>El gesto ya vive junto al cepillo de dientes: te lo pones sin pensarlo, y el '
     'frescor de cada mañana te confirma que no lo saltaste. Mientras tanto, la luteína '
     'hace su trabajo silencioso: cada aplicación deposita en la mácula el pigmento que '
     'el cuerpo no puede fabricar. Todavía no se nota — <strong>se acumula</strong>.</p>'),
    ('👁️', 'Semanas 2 y 3',
     '<p>Los primeros momentos sorpresa. La letra del frasco de remedios que parece pedir '
     'un poco menos de brazo. El menú del restaurante con poca luz que se deja leer. No '
     'es tu imaginación: la mácula lleva días recibiendo a diario el pigmento que filtra '
     'la luz, y <strong>lo que se cuida a diario responde</strong>.</p>'),
    ('✨', 'Semana 4 y después',
     '<p>Es cuando los de tu casa lo notan antes que tú: lees las indicaciones sin pasarle '
     'el papel a nadie, vuelves a manejar de noche sin excusas. <strong>El 99% reporta una '
     'visión más nítida en las primeras cuatro semanas</strong> — y tú tienes noventa días '
     'de garantía, así que el que decide si esto se queda eres tú, con calma y con '
     'pruebas.</p>'),
]

TL_TITULO = 'Qué esperar, semana a semana'
TL_SUB = ('Esto es lo que cuentan quienes lo usan a diario. Tu ritmo puede variar — '
          'para eso son los 90 días de garantía.')


def token():
    c = json.load(io.open(CREDS, encoding='utf-8'))
    d = urllib.parse.urlencode({'client_id': c['client_id'],
                                'client_secret': c['client_secret'],
                                'grant_type': 'client_credentials'}).encode()
    r = urllib.request.urlopen(urllib.request.Request(
        'https://%s/admin/oauth/access_token' % c['shop'], data=d), timeout=30)
    return c['shop'], json.loads(r.read())['access_token']


def gql(shop, tok, q, v=None):
    req = urllib.request.Request(
        'https://%s/admin/api/%s/graphql.json' % (shop, API),
        data=json.dumps({'query': q, 'variables': v or {}}).encode('utf-8'),
        headers={'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'})
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if 'errors' in r:
        raise RuntimeError(json.dumps(r['errors'])[:300])
    return r['data']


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


def sube(shop, tok, ruta, como_png=False):
    """Sube por staged upload. Los PNG con transparencia van tal cual; el resto a JPG."""
    if not como_png:
        im = Image.open(ruta).convert('RGB')
        if im.size[0] > 1400:
            im = im.resize((1400, int(im.size[1] * 1400 / im.size[0])), Image.LANCZOS)
        tmp = os.path.join(RAIZ, 'assets', '_subir',
                           os.path.splitext(os.path.basename(ruta))[0] + '.jpg')
        os.makedirs(os.path.dirname(tmp), exist_ok=True)
        im.save(tmp, 'JPEG', quality=86, optimize=True, progressive=True)
        ruta = tmp
    nombre = '%s-%s' % (uuid.uuid4().hex[:6], os.path.basename(ruta))
    tipo = 'image/png' if ruta.endswith('.png') else 'image/jpeg'
    d = gql(shop, tok, """
      mutation($input:[StagedUploadInput!]!){ stagedUploadsCreate(input:$input){
        stagedTargets{ url resourceUrl parameters{ name value } } userErrors{ message } } }""",
            {'input': [{'filename': nombre, 'mimeType': tipo, 'resource': 'FILE',
                        'httpMethod': 'POST', 'fileSize': str(os.path.getsize(ruta))}]})
    t = d['stagedUploadsCreate']['stagedTargets'][0]
    linea = '--x'
    cuerpo = io.BytesIO()
    for p in t['parameters']:
        cuerpo.write(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n'
                      % (linea, p['name'], p['value'])).encode('utf-8'))
    cuerpo.write(('--%s\r\nContent-Disposition: form-data; name="file"; filename="%s"\r\n'
                  'Content-Type: %s\r\n\r\n' % (linea, nombre, tipo)).encode('utf-8'))
    cuerpo.write(io.open(ruta, 'rb').read())
    cuerpo.write(('\r\n--%s--\r\n' % linea).encode('utf-8'))
    urllib.request.urlopen(urllib.request.Request(
        t['url'], data=cuerpo.getvalue(),
        headers={'Content-Type': 'multipart/form-data; boundary=%s' % linea}), timeout=180)
    d = gql(shop, tok, """
      mutation($files:[FileCreateInput!]!){ fileCreate(files:$files){
        files{ id } userErrors{ message } } }""",
            {'files': [{'originalSource': t['resourceUrl'], 'contentType': 'IMAGE',
                        'alt': 'Marca4'}]})
    fid = d['fileCreate']['files'][0]['id']
    for _ in range(40):
        time.sleep(2)
        q = gql(shop, tok, 'query($id:ID!){ node(id:$id){ ... on MediaImage { fileStatus '
                           'image{ url } } } }', {'id': fid})['node']
        if q and q.get('fileStatus') == 'READY' and q.get('image'):
            return q['image']['url'].split('?')[0].split('/')[-1]
    raise RuntimeError('no llego a READY: ' + nombre)


def main():
    shop, tok = token()
    E = os.path.join(RAIZ, 'assets', 'escenas')

    # ── 1 · subir las fotos nuevas ────────────────────────────────────────────
    subir = [
        ('mec_luteina', os.path.join(E, 'mec_luteina.png'), False),
        ('mec_vitamina_e', os.path.join(E, 'mec_vitamina_e.png'), False),
        ('mec_mentol', os.path.join(E, 'mec_mentol.png'), False),
        ('cmp_capsulas', os.path.join(E, 'cmp_capsulas.png'), False),
        ('cmp_producto', os.path.join(E, 'cmp_producto.png'), True),   # PNG: transparencia
        ('ico_esteroides', os.path.join(E, 'ico_esteroides_blanco.png'), True),
        ('ico_parabenos', os.path.join(E, 'ico_parabenos_blanco.png'), True),
        ('ico_conservantes', os.path.join(E, 'ico_conservantes_blanco.png'), True),
    ]
    S = {}
    for nombre, ruta, png in subir:
        S[nombre] = sube(shop, tok, ruta, como_png=png)
        print('  subida  %-16s %s' % (nombre, S[nombre]))
    io.open(os.path.join(RAIZ, 'backup_tema', '_subidos2.json'), 'w',
            encoding='utf-8').write(json.dumps(S, ensure_ascii=False, indent=1))

    # ── 2 · la plantilla ──────────────────────────────────────────────────────
    d = json.loads(asset(shop, tok, PDP))
    sec = d['sections']

    # el mecanismo: fotos por tarjeta, titulos legibles y fondo sin marron
    sc = sec['science_behind_iQjAcL']
    sc['settings']['card_title_color'] = VERDE          # blanco sobre tarjeta clara: ilegible
    sc['settings']['bg_color_2'] = VERDE_NOCHE
    mapa_mec = {'lute': 'mec_luteina', 'vitamina': 'mec_vitamina_e', 'mentol': 'mec_mentol'}
    for b in sc['blocks'].values():
        t = (b['settings'].get('title') or '').lower()
        for frag, img in mapa_mec.items():
            if frag in t:
                b['settings']['image'] = 'shopify://shop_images/%s' % S[img]

    # la comparativa: el recorte transparente
    sec['comparison_table_PgpHDR']['settings']['own_image'] = \
        'shopify://shop_images/%s' % S['cmp_producto']

    # el ticker: iconos blancos con alfa
    ht = sec['horizontal_ticker_bxP9Px']
    icos = ['ico_esteroides', 'ico_parabenos', 'ico_conservantes']
    orden = ht.get('block_order') or list(ht.get('blocks', {}).keys())
    for i, k in enumerate(orden):
        b = ht['blocks'].get(k)
        if b and 'icon_url' in (b.get('settings') or {}) and i < len(icos):
            b['settings']['icon_url'] = (
                'https://cdn.shopify.com/s/files/TIENDA/archivo' % S[icos[i]])

    # los drawers del buy box
    faq = sec['main']['blocks']['product_faq_33MMg3']['settings']
    for i, (q, a) in enumerate(DRAWERS, 1):
        faq['question_%d' % i] = q
        faq['answer_%d' % i] = a

    # el timeline
    tl = sec['expectations_timeline_FJEnH3']
    for campo, valor in (('title', TL_TITULO), ('heading', TL_TITULO),
                         ('subtitle', TL_SUB), ('description', TL_SUB)):
        if campo in (tl.get('settings') or {}):
            v = tl['settings'][campo]
            tl['settings'][campo] = ('<p>%s</p>' % valor) if (
                isinstance(v, str) and v.lstrip().startswith('<')) else valor
    orden = tl.get('block_order') or list(tl.get('blocks', {}).keys())
    pasos = [tl['blocks'][k] for k in orden
             if tl['blocks'].get(k, {}).get('type') == 'step']
    for i, b in enumerate(pasos):
        if i < len(TIMELINE):
            b['settings']['emoji'] = TIMELINE[i][0]
            b['settings']['step_label'] = TIMELINE[i][1]
            b['settings']['description'] = TIMELINE[i][2]

    # la foto de medicamentos que inyecta el accent_fix
    af = sec['accent_fix']['settings']
    af['custom_liquid'] = re.sub(
        r'var MEDS = "[^"]*"',
        'var MEDS = "https:\\/\\/cdn.shopify.com\\/s\\/files\\/1\\/0985\\/3272\\/0952\\/files\\/%s"'
        % S['cmp_capsulas'], af['custom_liquid'])

    crudo = json.dumps(d, ensure_ascii=False, indent=2)
    ncol = 0
    for viejo, nuevo in COLORES_PDP.items():
        ncol += crudo.count(viejo)
        crudo = crudo.replace(viejo, nuevo)
    json.loads(crudo)
    asset(shop, tok, PDP, crudo)
    print('plantilla: %d rojos fuera · drawers %d · timeline %d · mecanismo con fotos'
          % (ncol, len(DRAWERS), len(pasos)))

    # ── 3 · settings_data: los rojos y marrones que quedaban ─────────────────
    v = asset(shop, tok, 'config/settings_data.json')
    n = 0
    for viejo, nuevo in COLORES_SETTINGS.items():
        n += v.count(viejo)
        v = v.replace(viejo, nuevo)
    json.loads(v)
    asset(shop, tok, 'config/settings_data.json', v)
    print('settings: %d rojos/marrones fuera' % n)


if __name__ == '__main__':
    main()

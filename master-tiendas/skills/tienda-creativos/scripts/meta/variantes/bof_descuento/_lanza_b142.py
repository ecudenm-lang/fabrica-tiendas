# -*- coding: utf-8 -*-
"""BATCH #142 · CATRINA15 (Día de Muertos): 3 estáticos 4:5 en RT | BOFU AJO10 | MX (pedido del usuario; la tarjeta decía ONE CBO).
Un adset nuevo, 3 anuncios, copy 2:2:1 de la tarjeta 868mqhh5c. Corre solo 1 y 2 de noviembre, 00:00 → 23:59 CDMX, igual que el código.
Las utm van AFUERA del redirect: adentro se pierden (CLAUDE.md §5), por eso no se usa el link tal cual de la tarjeta.

  python _lanza_b142.py --sube      → sube las 3 fotos (resumible, _B142_IDS.json)
  python _lanza_b142.py             → crea adset, creativos y anuncios en PAUSED
  python _lanza_b142.py --previews  → un link de preview por anuncio (_PREVIEWS_B142.txt)
  python _lanza_b142.py --activar   → enciende adset y anuncios; no toca nada más de la campaña
  python _lanza_b142.py --verifica  → lee de la cuenta y compara con lo de aquí
"""
import io, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request, uuid
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

TOKEN = os.environ['META_TOKEN']  # SECRETO: antes leía growth-marca3\\secrets\\meta-marca3-token.txt (token app GrowthGuide)
API = 'v21.0'; ACT = '123456789012345'; PIXEL = '123456789012345'; PAGINA = '123456789012345'
CAMPANA = '123456789012345678'   # RT | BOFU AJO10 | MX
AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, '_B142_IDS.json')
BAJADAS = r'C:\Users\<usuario>\Downloads'
ADSET = 'BATCH #142 | EXT AJO | ESTATICO BOFU | DIA DE MUERTOS CATRINA15'
START = '2026-11-01T00:00:00-0600'; FIN = '2026-11-02T23:59:00-0600'
DOF = json.dumps({'creative_features_spec': {
    'advantage_plus_creative': {'enroll_status': 'OPT_OUT'},
    'biz_ai': {'enroll_status': 'OPT_OUT'},
    'carousel_to_video': {'enroll_status': 'OPT_OUT'}}})

TEXTO1 = '''Por Día de Muertos, Marca1 tiene 15 % de descuento con el código CATRINA15. Solo el 1 y el 2 de noviembre.

Si entra por este enlace, el código se aplica solo, sin escribir nada. Y en el pack de 3, compre 2 y el tercero le llega de regalo, con envío gratis a todo México.

Con la pastilla el número baja, y la placa se sigue juntando en la pared arterial. El ajo crudo de la mañana no pasa del estómago. Una cápsula al día de ajo envejecido 24 meses; un envase dura un mes. Garantía de 60 días en envases sin abrir.

Que la Catrina se quede esperando y su presión baje y se quede abajo.'''
TEXTO2 = '''¡Pásele, marchante! Este Día de Muertos su ajo envejecido Marca1 tiene 15 % de descuento con el código CATRINA15. Entrando por este enlace queda aplicado en su carrito.

El ajo crudo de la abuela se deshacía en el estómago; envejecido 24 meses, sí llega a la arteria. La pastilla baja el número un rato, y la placa se queda en la pared arterial; el ajo envejecido va justo ahí. Una cápsula al día; un envase dura un mes.

Compre 2 y el tercero va de regalo, con envío gratis. El 3 de noviembre el código ya no sirve.

Su presión, abajo; la Catrina, a esperar.'''
TITULOS = ['15 % solo el 1 y 2 de noviembre', 'CATRINA15: 15 % + el tercero de regalo']
DESCRIPCION = 'Envío gratis · 60 días de garantía'
ADS = [
    ('a', 'B142_A_CATRINA15.png', 'VT142 - estático oferta - A DESFILE (CALCO #88) - CATRINA15 - PDP'),
    ('b', 'B142_B_CATRINA15.png', 'VT142 - estático oferta - B MARCHANTE (CALCO #90) - CATRINA15 - PDP'),
    ('c', 'B142_C_CATRINA15.png', 'VT142 - estático oferta - C TENSIÓMETRO CATRINA (CALCO #89) - CATRINA15 - PDP'),
]


def link(letra):
    return ('https://ejemplo.com'
            '&utm_source=meta&utm_medium=paid&utm_campaign=pdp&utm_content=b142-catrina15-' + letra)


def lee():
    return json.load(io.open(SALIDA, encoding='utf-8')) if os.path.exists(SALIDA) else {}


def guarda(o):
    io.open(SALIDA, 'w', encoding='utf-8').write(json.dumps(o, ensure_ascii=False, indent=1))


def post(path, campos):
    data = urllib.parse.urlencode({**campos, 'access_token': TOKEN}).encode('utf-8')
    for intento in range(5):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(
                'https://graph.facebook.com/%s/%s' % (API, path), data=data, method='POST'), timeout=180).read())
        except urllib.error.HTTPError as e:
            crudo = e.read().decode('utf-8', 'replace'); c = crudo.replace(' ', '')
            if e.code in (429, 500, 503) or '"code":4,' in c or '"code":17,' in c or '(#613)' in crudo:
                print('    limite/transitorio, espero 60 s:', crudo[:120], flush=True); time.sleep(60); continue
            raise RuntimeError('HTTP %s %s' % (e.code, crudo[:700]))
    raise RuntimeError('reintentos agotados en ' + path)


def get(path, params):
    q = urllib.parse.urlencode({**params, 'access_token': TOKEN})
    return json.loads(urllib.request.urlopen('https://graph.facebook.com/%s/%s?%s' % (API, path, q), timeout=120).read())


def multipart(url, campos, fichero):
    linea = '----vt%s' % uuid.uuid4().hex[:12]; cuerpo = io.BytesIO()
    for k, v in campos.items():
        cuerpo.write(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (linea, k, v)).encode('utf-8'))
    nom, ruta, tipo = fichero
    cuerpo.write(('--%s\r\nContent-Disposition: form-data; name="%s"; filename="%s"\r\nContent-Type: %s\r\n\r\n'
                  % (linea, nom, os.path.basename(ruta), tipo)).encode('utf-8'))
    cuerpo.write(io.open(ruta, 'rb').read()); cuerpo.write(b'\r\n')
    cuerpo.write(('--%s--\r\n' % linea).encode('utf-8'))
    req = urllib.request.Request(url, data=cuerpo.getvalue(), method='POST',
                                 headers={'Content-Type': 'multipart/form-data; boundary=%s' % linea})
    return json.loads(urllib.request.urlopen(req, timeout=300).read())


def sube():
    h = lee(); h.setdefault('fotos', {})
    for letra, archivo, _ in ADS:
        if letra in h['fotos']:
            continue
        d = multipart('https://graph.facebook.com/%s/act_%s/adimages' % (API, ACT), {'access_token': TOKEN},
                      ('filename', os.path.join(BAJADAS, archivo), 'image/png'))
        h['fotos'][letra] = list(d['images'].values())[0]['hash']; guarda(h)
        print('foto', letra, h['fotos'][letra], flush=True)


def crea_creative(h, letra, archivo):
    ld = {'link': link(letra), 'image_hash': h['fotos'][letra], 'message': TEXTO1, 'name': TITULOS[0],
          'description': DESCRIPCION, 'call_to_action': {'type': 'SHOP_NOW', 'value': {'link': link(letra)}}}
    afs = {'bodies': [{'text': TEXTO1}, {'text': TEXTO2}], 'titles': [{'text': t} for t in TITULOS],
           'descriptions': [{'text': DESCRIPCION}], 'optimization_type': 'DEGREES_OF_FREEDOM'}
    return post('act_%s/adcreatives' % ACT, {
        'name': 'Batch#142 · ' + archivo, 'object_story_spec': json.dumps({'page_id': PAGINA, 'link_data': ld}),
        'asset_feed_spec': json.dumps(afs), 'degrees_of_freedom_spec': DOF})['id']


def recrea():
    h = lee()
    for letra, archivo, _ in ADS:
        x = h['ads'][letra]
        nuevo = crea_creative(h, letra, archivo)
        post(x['ad_id'], {'creative': json.dumps({'creative_id': nuevo})})
        x.setdefault('creative_viejo', []).append(x['creative_id']); x['creative_id'] = nuevo
        guarda(h); print('creativo', letra, nuevo, flush=True); time.sleep(1)


def crea():
    h = lee(); h.setdefault('ads', {})
    if not h.get('adset_id'):
        h['adset_id'] = post('act_%s/adsets' % ACT, {
            'name': ADSET, 'campaign_id': CAMPANA, 'status': 'PAUSED',
            'optimization_goal': 'OFFSITE_CONVERSIONS', 'billing_event': 'IMPRESSIONS',
            'promoted_object': json.dumps({'pixel_id': PIXEL, 'custom_event_type': 'PURCHASE'}),
            'targeting': json.dumps({'geo_locations': {'countries': ['MX'], 'location_types': ['home', 'recent']},
                                     'age_min': 18, 'age_max': 65, 'targeting_automation': {'advantage_audience': 1}}),
            'attribution_spec': json.dumps([{'event_type': 'CLICK_THROUGH', 'window_days': 7},
                                            {'event_type': 'VIEW_THROUGH', 'window_days': 1}]),
            'start_time': START, 'end_time': FIN})['id']
        guarda(h); print('adset', h['adset_id'], flush=True)
    for letra, archivo, nombre in ADS:
        x = h['ads'].setdefault(letra, {})
        if not x.get('creative_id'):
            x['creative_id'] = crea_creative(h, letra, archivo)
            guarda(h)
        if not x.get('ad_id'):
            x['ad_id'] = post('act_%s/ads' % ACT, {
                'name': '%s | %s' % (nombre, archivo), 'adset_id': h['adset_id'], 'status': 'PAUSED',
                'creative': json.dumps({'creative_id': x['creative_id']}),
                'tracking_specs': json.dumps([{'action.type': ['offsite_conversion'], 'fb_pixel': [PIXEL]}])})['id']
            guarda(h)
        print('ad', letra, x['ad_id'], flush=True)


def previews():
    h = lee(); lineas = []
    for letra, archivo, _ in ADS:
        d = get('%s/previews' % h['ads'][letra]['ad_id'], {'ad_format': 'MOBILE_FEED_STANDARD'})
        src = re.search(r'src="([^"]+)"', d['data'][0]['body']).group(1).replace('&amp;', '&')
        lineas.append('%s %s' % (archivo, src))
    io.open(os.path.join(AQUI, '_PREVIEWS_B142.txt'), 'w', encoding='utf-8').write('\n'.join(lineas) + '\n')
    print('previews:', len(lineas))


def verifica():
    h = lee(); malos = 0
    print(get(CAMPANA, {'fields': 'name,effective_status,daily_budget'}))
    s = get(h['adset_id'], {'fields': 'name,status,effective_status,start_time,end_time,campaign_id,promoted_object'})
    print(s)
    malos += 0 if s['campaign_id'] == CAMPANA else 1
    for letra, archivo, _ in ADS:
        r = get(h['ads'][letra]['ad_id'], {'fields': 'name,status,effective_status,creative{object_story_spec,asset_feed_spec}'})
        c = r['creative']; f = c.get('asset_feed_spec') or {}; o = c['object_story_spec']; ld = o.get('link_data') or {}
        hash_ = ld.get('image_hash') or (f.get('images') or [{}])[0].get('hash')
        url = ld.get('link') or (f.get('link_urls') or [{}])[0].get('website_url')
        cta = (ld.get('call_to_action') or {}).get('type') or (f.get('call_to_action_types') or [None])[0]
        desc = ld.get('description') or (f.get('descriptions') or [{}])[0].get('text')
        ok = (o['page_id'] == PAGINA and hash_ == h['fotos'][letra] and url == link(letra) and cta == 'SHOP_NOW' and desc == DESCRIPCION
              and sorted(b['text'] for b in f.get('bodies', [])) == sorted([TEXTO1, TEXTO2])
              and sorted(t['text'] for t in f.get('titles', [])) == sorted(TITULOS))
        malos += 0 if ok else 1
        print('%-3s %s %s %s' % ('ok' if ok else 'MAL', r['status'], r['effective_status'], r['name']))
        if not ok:
            print('    ', hash_, url, cta, desc, len(f.get('bodies', [])), len(f.get('titles', [])), sorted(f.keys()))
    print('con problema:', malos)


def activar():
    h = lee()
    post(h['adset_id'], {'status': 'ACTIVE'}); print('adset ACTIVE', flush=True)
    for letra, _, _ in ADS:
        post(h['ads'][letra]['ad_id'], {'status': 'ACTIVE'}); print('ad ACTIVE', letra, flush=True); time.sleep(1)


if __name__ == '__main__':
    modo = next((x for x in sys.argv[1:] if x.startswith('--')), '')
    {'--sube': sube, '--previews': previews, '--activar': activar, '--verifica': verifica, '--recrea': recrea, '': crea}[modo]()

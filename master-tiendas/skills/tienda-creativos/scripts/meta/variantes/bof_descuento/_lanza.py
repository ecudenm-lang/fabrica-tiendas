# -*- coding: utf-8 -*-
"""BOFU de cierre Marca1 MX (#85-#90): 18 estáticos 4:5 a la CBO «ONE CBO | MX» de PANDA 7, plan en `_PLAN.json`.
Misma estructura que el lanzador de pizarras (#78): adset OFFSITE_CONVERSIONS · IMPRESSIONS · píxel MARCA1 WORLD
PURCHASE · MX 18-65 · Advantage+ audience ON · atribución 7d clic / 1d vista · página Comunidad de apoyo a la presión
arterial · link_data con image_hash + asset_feed_spec (2 textos + 2 títulos) · mejoras OPT_OUT. Un adset por batch;
dentro solo cambia la imagen. Link = /discount/AJO10?redirect=<PDP + utm> (el código queda aplicado en el carrito).

Uso:
  python _lanza.py --seco      → valida plan e imágenes, imprime los links; no toca Meta
  python _lanza.py --sube      → sube las imágenes (resumible, _META_IDS.json)
  python _lanza.py             → crea adsets, creativos y anuncios en PAUSED (resumible)
  python _lanza.py --previews  → un link de preview por anuncio (_PREVIEWS.txt)
  python _lanza.py --activar   → enciende adsets y anuncios (start_time del plan)
Claves sueltas (p. ej. «--activar B85») = solo esos adsets.
"""
import base64, io, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

TOKEN = os.environ['META_TOKEN']  # SECRETO: antes leía growth-marca3\\secrets\\meta-marca3-token.txt (token app GrowthGuide)
ACT = '123456789012345'; API = 'v21.0'
RAIZ = os.path.dirname(os.path.abspath(__file__))
PLAN = json.load(io.open(os.path.join(RAIZ, '_PLAN.json'), encoding='utf-8'))
META = os.path.join(RAIZ, '_META_IDS.json')
SALIDA = os.path.join(RAIZ, '_LANZAMIENTO_IDS.json')
PIXEL = '123456789012345'
PAGE = '123456789012345'          # Comunidad de apoyo a la presión arterial (sin IG)
CBO = PLAN['_cbo']['MX']; PDP = PLAN['_landing']; CODIGO = PLAN['_codigo']; START = PLAN['_start']
DESC = 'Código %s aplicado al hacer clic' % CODIGO
SOLO = [x for x in sys.argv[1:] if not x.startswith('--')]
DOF = json.dumps({'creative_features_spec': {
    'advantage_plus_creative': {'enroll_status': 'OPT_OUT'},
    'biz_ai': {'enroll_status': 'OPT_OUT'}}})


def plan_adsets():
    return [a for a in PLAN['adsets'] if not SOLO or a['clave'] in SOLO]


def lee(ruta):
    return json.load(io.open(ruta, encoding='utf-8')) if os.path.exists(ruta) else {}


def guarda(ruta, obj):
    io.open(ruta, 'w', encoding='utf-8').write(json.dumps(obj, ensure_ascii=False, indent=1))


def post(path, campos):
    data = urllib.parse.urlencode({**campos, 'access_token': TOKEN}).encode('utf-8')
    for intento in range(6):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(
                'https://graph.facebook.com/%s/%s' % (API, path), data=data, method='POST'), timeout=180).read())
        except urllib.error.HTTPError as e:
            crudo = e.read().decode('utf-8', 'replace'); c = crudo.replace(' ', '')
            if e.code in (429, 500, 503) or '"code":4,' in c or '"code":17,' in c or '(#613)' in crudo:
                print('    limite/transitorio, espero 60 s:', crudo[:120], flush=True); time.sleep(60); continue
            raise RuntimeError('HTTP %s %s' % (e.code, crudo[:600]))
    raise RuntimeError('reintentos agotados en ' + path)


def get(path, params):
    q = urllib.parse.urlencode({**params, 'access_token': TOKEN})
    return json.loads(urllib.request.urlopen('https://graph.facebook.com/%s/%s?%s' % (API, path, q), timeout=120).read())


def link(ad):
    # Las utm van FUERA del redirect: Shopify solo conserva el path de `redirect` y pasa al destino los
    # parámetros de la URL de afuera (probado 12-oct con curl: lo de adentro se pierde)
    destino = PDP.replace('https://ejemplo.com', '')
    return 'https://ejemplo.com' % (
        CODIGO, urllib.parse.quote(destino, safe=''), ad['utm'])


def nombre_ad(a, ad):
    return 'VT%d - estatico - %s - PDP - C1H1 | %s.png' % (a['batch'], ad['hook'], ad['img'])


def ruta_img(ad):
    return os.path.join(RAIZ, 'img', ad['img'] + '.jpg')


def seco():
    ok = True
    for a in plan_adsets():
        assert 1 <= len(a['bodies']) <= 5 and 1 <= len(a['titles']) <= 5
        for b in a['bodies']:
            assert CODIGO in b and '$1.398' not in b, a['clave']
        print('%s  %s' % (a['clave'], a['adset']))
        for ad in a['ads']:
            hay = os.path.exists(ruta_img(ad)); ok &= hay
            print('   %-58s %s' % (nombre_ad(a, ad), 'ok' if hay else 'FALTA'))
            print('      ' + link(ad))
    print('plan OK' if ok else 'FALTAN IMÁGENES')


def sube():
    hechos = lee(META)
    for a in plan_adsets():
        for ad in a['ads']:
            if hechos.get(ad['img']): continue
            b = base64.b64encode(io.open(ruta_img(ad), 'rb').read()).decode()
            d = post('act_%s/adimages' % ACT, {'bytes': b, 'name': 'VT%d_%s.jpg' % (a['batch'], ad['img'])})
            hechos[ad['img']] = list(d['images'].values())[0]['hash']; guarda(META, hechos)
            print('  %-28s %s' % (ad['img'], hechos[ad['img']]), flush=True)
    print('imágenes:', len(hechos))


def crea_adset(a):
    d = post('act_%s/adsets' % ACT, {
        'name': a['adset'], 'campaign_id': CBO, 'status': 'PAUSED',
        'optimization_goal': 'OFFSITE_CONVERSIONS', 'billing_event': 'IMPRESSIONS',
        'promoted_object': json.dumps({'pixel_id': PIXEL, 'custom_event_type': 'PURCHASE'}),
        'targeting': json.dumps({'geo_locations': {'countries': ['MX'], 'location_types': ['home', 'recent']},
                                 'age_min': 18, 'age_max': 65, 'targeting_automation': {'advantage_audience': 1}}),
        'attribution_spec': json.dumps([{'event_type': 'CLICK_THROUGH', 'window_days': 7},
                                        {'event_type': 'VIEW_THROUGH', 'window_days': 1}]),
        'start_time': START,
    })
    return d['id']


def crea_creative(a, ad, h):
    l = link(ad)
    ld = {'link': l, 'image_hash': h, 'message': a['bodies'][0], 'name': a['titles'][0], 'description': DESC,
          'call_to_action': {'type': 'SHOP_NOW', 'value': {'link': l}}}
    campos = {}
    if len(a['bodies']) > 1 or len(a['titles']) > 1:
        campos['asset_feed_spec'] = json.dumps({'bodies': [{'text': t} for t in a['bodies']],
                                                'titles': [{'text': t} for t in a['titles']],
                                                'optimization_type': 'DEGREES_OF_FREEDOM'})
    d = post('act_%s/adcreatives' % ACT, {
        'name': 'Batch#%d · %s' % (a['batch'], ad['img']),
        'object_story_spec': json.dumps({'page_id': PAGE, 'link_data': ld}),
        'degrees_of_freedom_spec': DOF, **campos})
    return d['id']


def crea_ad(nombre, adset_id, creative_id):
    d = post('act_%s/ads' % ACT, {
        'name': nombre, 'adset_id': adset_id, 'status': 'PAUSED',
        'creative': json.dumps({'creative_id': creative_id}),
        'tracking_specs': json.dumps([{'action.type': ['offsite_conversion'], 'fb_pixel': [PIXEL]}]),
    })
    return d['id']


def crea():
    meta = lee(META); hechos = lee(SALIDA)
    for a in plan_adsets():
        if any(ad['img'] not in meta for ad in a['ads']):
            print('  %s: faltan imágenes subidas (correr --sube), salto' % a['clave']); continue
        h = hechos.setdefault(a['clave'], {'batch': a['batch'], 'ads': {}})
        if not h.get('adset_id'):
            h['adset_id'] = crea_adset(a); h['adset_name'] = a['adset']; guarda(SALIDA, hechos)
            print('  adset    %s %s' % (a['clave'], h['adset_id']), flush=True)
        for ad in a['ads']:
            n = nombre_ad(a, ad)
            x = h['ads'].setdefault(n, {'img': ad['img'], 'link': link(ad)})
            if not x.get('creative_id'):
                x['creative_id'] = crea_creative(a, ad, meta[ad['img']]); guarda(SALIDA, hechos)
            if not x.get('ad_id'):
                x['ad_id'] = crea_ad(n, h['adset_id'], x['creative_id']); guarda(SALIDA, hechos)
            print('  ad       %s %-50s %s' % (a['clave'], n, x['ad_id']), flush=True)
            time.sleep(1)
    print('\nlisto en PAUSED. ids en', SALIDA)


def previews():
    hechos = lee(SALIDA); lineas = []
    for a in plan_adsets():
        for nombre, x in hechos.get(a['clave'], {}).get('ads', {}).items():
            d = get('%s/previews' % x['ad_id'], {'ad_format': 'MOBILE_FEED_STANDARD'})
            src = re.search(r'src="([^"]+)"', d['data'][0]['body']).group(1).replace('&amp;', '&')
            lineas.append('%s %-50s %s' % (a['clave'], nombre, src))
    io.open(os.path.join(RAIZ, '_PREVIEWS.txt'), 'w', encoding='utf-8').write('\n'.join(lineas) + '\n')
    print('\n'.join(lineas))


def activar():
    hechos = lee(SALIDA)
    for a in plan_adsets():
        h = hechos.get(a['clave'])
        if not h: continue
        post(h['adset_id'], {'status': 'ACTIVE'})
        for nombre, x in h['ads'].items():
            post(x['ad_id'], {'status': 'ACTIVE'}); time.sleep(1)
        print('ACTIVE  %s (%d anuncios)' % (a['clave'], len(h['ads'])), flush=True)


if __name__ == '__main__':
    modo = next((x for x in sys.argv[1:] if x.startswith('--')), '')
    {'--seco': seco, '--sube': sube, '--previews': previews, '--activar': activar, '': crea}[modo]()

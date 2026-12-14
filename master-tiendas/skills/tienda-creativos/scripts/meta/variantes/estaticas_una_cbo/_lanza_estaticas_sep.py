# -*- coding: utf-8 -*-
"""Tanda de ESTÁTICAS de septiembre en ADC12 (#185 carrusel, #186, #187, #207 E1/E2), EN PAUSA.
Plan y copies en `_PLAN_ESTATICAS.json`. Estructura de la cuenta (leída en vivo 29-09):
adset OFFSITE_CONVERSIONS · IMPRESSIONS · píxel 123456789012345 PURCHASE · Advantage+ audience ON
(edad/género como sugerencia) · CL home/recent/frequently_in · brand safety relaxed · atribución
7d clic / 1d vista; anuncio con la página Marca2 123456789012345 + su IG (como todos los estáticos
recientes), imagen por image_hash, 2 textos + 2 títulos por asset_feed_spec cuando hay más de uno,
mejoras de creativo OPT_OUT. Varios anuncios ImgN por adset (cambia solo la imagen, el copy es del adset).

Uso:
  python _lanza_estaticas.py --seco     → valida plan e imágenes, no toca Meta
  python _lanza_estaticas.py            → sube imágenes y crea todo en PAUSED (resumible)
  python _lanza_estaticas.py --previews → un link de preview por anuncio
  python _lanza_estaticas.py --activar  → enciende adsets y anuncios (solo tras ver previews)
"""
import io, json, os, sys, time, base64, re, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

TOKEN = os.environ['META_TOKEN']  # SECRETO: antes leía growth-marca3\\secrets\\meta-marca3-token.txt (token app GrowthGuide)
ACT = '1234567890123456'; API = 'v21.0'
RAIZ = os.path.dirname(os.path.abspath(__file__))
PLAN = json.load(io.open(os.path.join(RAIZ, '_PLAN_ESTATICAS.json'), encoding='utf-8'))
SALIDA = os.path.join(RAIZ, '_LANZAMIENTO_IDS.json')
HASHES = os.path.join(RAIZ, '_HASHES.json')

FECHA = '30/09'                      # prefijo del nombre del adset
START = '2026-09-30T06:00:00-0300'   # 06:00 Chile
PAGE = '123456789012345'; IG = '12345678901234567'; PIXEL = '123456789012345'
CBO = PLAN['_cbo']; LAND = PLAN['_landings']
DOF = json.dumps({'creative_features_spec': {
    'advantage_plus_creative': {'enroll_status': 'OPT_OUT'},
    'biz_ai': {'enroll_status': 'OPT_OUT'}}})


def post(path, campos):
    data = urllib.parse.urlencode({**campos, 'access_token': TOKEN}).encode('utf-8')
    for intento in range(5):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(
                'https://graph.facebook.com/%s/%s' % (API, path), data=data, method='POST'), timeout=180).read())
        except urllib.error.HTTPError as e:
            crudo = e.read().decode('utf-8', 'replace')
            if e.code in (429, 500, 503) or '"code":4,' in crudo.replace(' ', '') or '"code":17,' in crudo.replace(' ', '') or '(#613)' in crudo:
                print('    limite/transitorio, espero 60 s:', crudo[:120], flush=True); time.sleep(60); continue
            raise RuntimeError('HTTP %s %s' % (e.code, crudo[:600]))
    raise RuntimeError('reintentos agotados en ' + path)


def get(path, params):
    q = urllib.parse.urlencode({**params, 'access_token': TOKEN})
    return json.loads(urllib.request.urlopen('https://graph.facebook.com/%s/%s?%s' % (API, path, q), timeout=120).read())


def guarda(ruta, obj):
    io.open(ruta, 'w', encoding='utf-8').write(json.dumps(obj, ensure_ascii=False, indent=1))


def imagenes(a):
    if a.get('carrusel'):
        return [t['img'] for ad in a['ads'] for t in ad['tarjetas']]
    return [ad['img'] for ad in a['ads']]


def sube_imagen(rel, hashes):
    if rel in hashes:
        return hashes[rel]
    b = base64.b64encode(io.open(os.path.join(RAIZ, rel), 'rb').read()).decode()
    nombre = 'marca2_' + re.sub(r'[^A-Za-z0-9_.-]+', '_', rel)
    d = post('act_%s/adimages' % ACT, {'bytes': b, 'name': nombre})
    hashes[rel] = list(d['images'].values())[0]['hash']
    guarda(HASHES, hashes)
    print('  imagen   %s %s' % (rel, hashes[rel]), flush=True)
    return hashes[rel]


def targeting(cbo):
    return {
        'geo_locations': {'countries': ['CL'], 'location_types': ['home', 'recent', 'frequently_in']},
        'age_min': 18, 'age_max': 65, 'genders': [1] if cbo == 'HOMBRES' else [2],
        'brand_safety_content_filter_levels': ['FACEBOOK_RELAXED', 'AN_RELAXED'],
        'targeting_automation': {'advantage_audience': 1, 'individual_setting': {'age': 1, 'gender': 1}},
    }


def crea_adset(a):
    assert a['cbo'] in ('PRINCIPAL', 'HOMBRES'), 'solo CBO del plan; nunca ZOMBIE ni RT'
    nombre = a['adset'].replace('DD/MM', FECHA)
    d = post('act_%s/adsets' % ACT, {
        'name': nombre, 'campaign_id': CBO[a['cbo']], 'status': 'PAUSED',
        'optimization_goal': 'OFFSITE_CONVERSIONS', 'billing_event': 'IMPRESSIONS',
        'promoted_object': json.dumps({'pixel_id': PIXEL, 'custom_event_type': 'PURCHASE'}),
        'targeting': json.dumps(targeting(a['cbo'])),
        'attribution_spec': json.dumps([{'event_type': 'CLICK_THROUGH', 'window_days': 7},
                                        {'event_type': 'VIEW_THROUGH', 'window_days': 1}]),
        'start_time': START,
    })
    return d['id'], nombre


def link_de(a):
    return LAND[a['landing']] + '?utm_source=facebook&utm_medium=paid&utm_campaign=marca2_b%d' % a['batch']


def crea_creative(a, ad, hashes):
    link = link_de(a)
    bodies = ad.get('bodies') or a['bodies']
    if a.get('carrusel'):
        ld = {'link': link, 'message': bodies[0],
              'child_attachments': [{'link': link, 'image_hash': hashes[t['img']], 'name': t['titulo'],
                                     'call_to_action': {'type': a['cta'], 'value': {'link': link}}} for t in ad['tarjetas']],
              'multi_share_optimized': False, 'multi_share_end_card': False,
              'call_to_action': {'type': a['cta'], 'value': {'link': link}}}
        campos = {}
    else:
        titles = a['titles']
        ld = {'link': link, 'image_hash': hashes[ad['img']], 'message': bodies[0], 'name': titles[0],
              'call_to_action': {'type': a['cta'], 'value': {'link': link}}}
        if a.get('descripcion'):
            ld['description'] = a['descripcion']
        campos = {}
        if len(bodies) > 1 or len(titles) > 1:
            campos['asset_feed_spec'] = json.dumps({'bodies': [{'text': t} for t in bodies],
                                                    'titles': [{'text': t} for t in titles],
                                                    'optimization_type': 'DEGREES_OF_FREEDOM'})
    d = post('act_%s/adcreatives' % ACT, {
        'name': 'Batch#%d · %s' % (a['batch'], ad['nombre']),
        'object_story_spec': json.dumps({'page_id': PAGE, 'instagram_user_id': IG, 'link_data': ld}),
        'degrees_of_freedom_spec': DOF, **campos})
    return d['id']


def crea_ad(ad, adset_id, creative_id):
    d = post('act_%s/ads' % ACT, {
        'name': ad['nombre'], 'adset_id': adset_id, 'status': 'PAUSED',
        'creative': json.dumps({'creative_id': creative_id}),
        'tracking_specs': json.dumps([{'action.type': ['offsite_conversion'], 'fb_pixel': [PIXEL]}]),
    })
    return d['id']


def seco():
    n = 0
    for a in PLAN['adsets']:
        for rel in imagenes(a):
            assert os.path.exists(os.path.join(RAIZ, rel)), 'falta ' + rel
        bodies = [b for ad in a['ads'] for b in (ad.get('bodies') or a.get('bodies') or [])]
        print('%-7s %-9s %-15s %-11s %s' % (a['clave'], a['cbo'], a['nivel'], a['cta'], a['adset'].replace('DD/MM', FECHA)))
        print('        → %s' % link_de(a))
        for ad in a['ads']:
            n += 1
            print('        %s  %s' % (ad['nombre'], ad.get('img') or ' + '.join(t['img'].split('/')[-1] for t in ad['tarjetas'])))
        for b in bodies:
            assert len(b) <= 2200
    print('\n%d adsets · %d anuncios · inicio %s' % (len(PLAN['adsets']), n, START))


def main():
    modo = next((x for x in sys.argv[1:] if x in ('--seco', '--previews', '--activar')), '')
    if modo == '--seco':
        return seco()
    hechos = json.load(io.open(SALIDA, encoding='utf-8')) if os.path.exists(SALIDA) else {}
    if modo == '--previews':
        for a in PLAN['adsets']:
            for ad in a['ads']:
                h = hechos.get(a['clave'], {}).get('ads', {}).get(ad['nombre'], {})
                if not h.get('ad_id'): continue
                d = get('%s/previews' % h['ad_id'], {'ad_format': 'MOBILE_FEED_STANDARD'})
                src = re.search(r'src="([^"]+)"', d['data'][0]['body']).group(1).replace('&amp;', '&')
                print('%-7s %-22s %s' % (a['clave'], ad['nombre'], src))
        return
    if modo == '--activar':
        for a in PLAN['adsets']:
            h = hechos.get(a['clave'])
            if not h: continue
            post(h['adset_id'], {'status': 'ACTIVE'})
            for ad in h['ads'].values():
                post(ad['ad_id'], {'status': 'ACTIVE'})
            print('ACTIVE  %s (%d anuncios)' % (a['clave'], len(h['ads'])), flush=True); time.sleep(2)
        return
    hashes = json.load(io.open(HASHES, encoding='utf-8')) if os.path.exists(HASHES) else {}
    for a in PLAN['adsets']:
        for rel in imagenes(a):
            sube_imagen(rel, hashes)
    for a in PLAN['adsets']:
        h = hechos.setdefault(a['clave'], {'batch': a['batch'], 'cbo': a['cbo'], 'ads': {}})
        if not h.get('adset_id'):
            h['adset_id'], h['adset_name'] = crea_adset(a); guarda(SALIDA, hechos)
            print('  adset    %s %s' % (a['clave'], h['adset_id']), flush=True)
        for ad in a['ads']:
            x = h['ads'].setdefault(ad['nombre'], {})
            if not x.get('creative_id'):
                x['creative_id'] = crea_creative(a, ad, hashes); guarda(SALIDA, hechos)
                print('  creative %s %s %s' % (a['clave'], ad['nombre'], x['creative_id']), flush=True)
            if not x.get('ad_id'):
                x['ad_id'] = crea_ad(ad, h['adset_id'], x['creative_id']); guarda(SALIDA, hechos)
                print('  ad       %s %s %s' % (a['clave'], ad['nombre'], x['ad_id']), flush=True)
            time.sleep(1)
    print('\nlisto: todo en PAUSED. ids en %s' % SALIDA)


if __name__ == '__main__':
    main()

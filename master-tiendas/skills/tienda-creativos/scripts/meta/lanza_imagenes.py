# -*- coding: utf-8 -*-
"""05-nov: estáticas #240 (copia de batch_rt_oct05\_lanza_rt.py con CBO, landing y página POR ADSET). Plan `_PLAN_EST_NOV.json`.
(Texto original:) Estáticas CYBER (#220-#223, sueltas del 05-oct) en ADC12, plan en `_PLAN_RT.json`. Misma receta que las estáticas de sep
(`batch_estaticas_sep\\_lanza_estaticas.py`): adset OFFSITE_CONVERSIONS · IMPRESSIONS · píxel 123456789012345
PURCHASE · Advantage+ audience ON · CL home/recent/frequently_in · brand safety relaxed · 7d clic / 1d vista ·
página Marca2 + IG · link_data con image_hash · 2 textos + 2 títulos por asset_feed_spec · mejoras OPT_OUT.
Todo a la CBO RT | Linfático - Most Aware, directo a la PDP nueva. El anuncio lleva el nombre del archivo.

  python _lanza_cyber.py --seco      → valida plan e imágenes
  python _lanza_cyber.py             → sube imágenes y crea todo en PAUSED (resumible)
  python _lanza_cyber.py --previews  → un link de preview por anuncio (_PREVIEWS.txt)
  python _lanza_cyber.py --activar   → enciende adsets y anuncios
  (claves sueltas = solo esos batches, p. ej. «--activar B215 B217»)
"""
import io, json, os, sys, time, base64, re, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

TOKEN = os.environ['META_TOKEN']  # SECRETO: antes leía growth-marca3\\secrets\\meta-marca3-token.txt (token app GrowthGuide)
ACT = '1234567890123456'; API = 'v21.0'   # MARCA: meta.cuenta (sin act_)
RAIZ = os.path.dirname(os.path.abspath(__file__))
PLAN = json.load(io.open(os.path.join(RAIZ, '_PLAN_EST_NOV.json'), encoding='utf-8'))
SALIDA = os.path.join(RAIZ, '_LANZAMIENTO_IDS.json')
HASHES = os.path.join(RAIZ, '_HASHES.json')

FECHA = '05/11'   # prefijo DD/MM del nombre del adset
START = '2026-11-05T06:00:00-0300'   # 06:00 Chile   # MARCA: meta.hora_arranque + marca.zona_horaria (fecha del día siguiente)
PIXEL = '123456789012345'   # MARCA: meta.pixel
PAGINAS = {'MARCA2': ('123456789012345', '12345678901234567'), 'CAMINO': ('123456789012345', '12345678901234567'),   # MARCA: meta.pagina_pdp / meta.pagina_advertorial / meta.instagram (pares página↔IG)
           'HOMBRE_SANO': ('1234567890123456', '12345678901234567')}
CBO = PLAN['_cbo']; LAND = PLAN['_landings']
SOLO = [x for x in sys.argv[1:] if not x.startswith('--')]
DOF = json.dumps({'creative_features_spec': {
    'advantage_plus_creative': {'enroll_status': 'OPT_OUT'},
    'biz_ai': {'enroll_status': 'OPT_OUT'}}})


def adsets():
    return [a for a in PLAN['adsets'] if not SOLO or a['clave'] in SOLO]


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


def lee(ruta):
    return json.load(io.open(ruta, encoding='utf-8')) if os.path.exists(ruta) else {}


def sube_imagen(rel, hashes):
    if rel in hashes:
        return hashes[rel]
    b = base64.b64encode(io.open(os.path.join(RAIZ, rel), 'rb').read()).decode()
    nombre = 'marca2_' + re.sub(r'[^A-Za-z0-9_.-]+', '_', os.path.basename(rel))
    d = post('act_%s/adimages' % ACT, {'bytes': b, 'name': nombre})
    hashes[rel] = list(d['images'].values())[0]['hash']
    guarda(HASHES, hashes)
    print('  imagen   %s %s' % (os.path.basename(rel), hashes[rel]), flush=True)
    return hashes[rel]


def targeting(a):
    t = {'geo_locations': {'countries': ['CL'], 'location_types': ['home', 'recent', 'frequently_in']},  # MARCA: marca.pais
         'age_min': 18, 'age_max': 65,
         'brand_safety_content_filter_levels': ['FACEBOOK_RELAXED', 'AN_RELAXED'],
         'targeting_automation': {'advantage_audience': 1, 'individual_setting': {'age': 1, 'gender': 1}}}
    if a.get('generos'):
        t['genders'] = a['generos']
    return t


def link_de(a):
    return LAND[a['landing']] + '?utm_source=facebook&utm_medium=paid&utm_campaign=marca2_b%d' % a['batch']


def nombre_ad(ad):
    return '%s | %s' % (ad['nombre'], os.path.basename(ad['img']))


def crea_adset(a):
    nombre = a['adset'].replace('DD/MM', FECHA)
    d = post('act_%s/adsets' % ACT, {
        'name': nombre, 'campaign_id': CBO[a['cbo']], 'status': 'PAUSED',
        'optimization_goal': 'OFFSITE_CONVERSIONS', 'billing_event': 'IMPRESSIONS',
        'promoted_object': json.dumps({'pixel_id': PIXEL, 'custom_event_type': 'PURCHASE'}),
        'targeting': json.dumps(targeting(a)),
        'attribution_spec': json.dumps([{'event_type': 'CLICK_THROUGH', 'window_days': 7},
                                        {'event_type': 'VIEW_THROUGH', 'window_days': 1}]),
        'start_time': START})
    return d['id'], nombre


def crea_creative(a, ad, hashes):
    link = link_de(a) + '&utm_content=' + ad['nombre'].split(' ')[0].lower() + '_' + a['clave'].lower()
    PAGE, IG = PAGINAS[a['pagina']]
    ld = {'link': link, 'image_hash': hashes[ad['img']], 'message': a['bodies'][0], 'name': a['titles'][0],
          'call_to_action': {'type': 'SHOP_NOW', 'value': {'link': link}}}
    afs = json.dumps({'bodies': [{'text': t} for t in a['bodies']], 'titles': [{'text': t} for t in a['titles']],
                      'optimization_type': 'DEGREES_OF_FREEDOM'})
    d = post('act_%s/adcreatives' % ACT, {
        'name': 'Batch#%d · %s' % (a['batch'], nombre_ad(ad))[:100],
        'object_story_spec': json.dumps({'page_id': PAGE, 'instagram_user_id': IG, 'link_data': ld}),
        'asset_feed_spec': afs, 'degrees_of_freedom_spec': DOF})
    return d['id']


def crea_ad(ad, adset_id, creative_id):
    return post('act_%s/ads' % ACT, {
        'name': nombre_ad(ad), 'adset_id': adset_id, 'status': 'PAUSED',
        'creative': json.dumps({'creative_id': creative_id}),
        'tracking_specs': json.dumps([{'action.type': ['offsite_conversion'], 'fb_pixel': [PIXEL]}])})['id']


def main():
    modo = next((x for x in sys.argv[1:] if x.startswith('--')), '')
    hechos = lee(SALIDA)
    if modo == '--seco':
        for a in adsets():
            print('%s  %s  géneros=%s  cbo=%s  página=%s' % (a['clave'], a['adset'].replace('DD/MM', FECHA), a.get('generos') or 'todos', a['cbo'], a['pagina']))
            print('      → %s' % link_de(a))
            for ad in a['ads']:
                assert os.path.exists(os.path.join(RAIZ, ad['img'])), 'falta ' + ad['img']
                print('      %s' % nombre_ad(ad))
        return
    if modo == '--previews':
        lineas = []
        for a in adsets():
            for nombre, x in hechos.get(a['clave'], {}).get('ads', {}).items():
                d = get('%s/previews' % x['ad_id'], {'ad_format': 'MOBILE_FEED_STANDARD'})
                src = re.search(r'src="([^"]+)"', d['data'][0]['body']).group(1).replace('&amp;', '&')
                lineas.append('%s %-55s %s' % (a['clave'], nombre[:55], src))
        io.open(os.path.join(RAIZ, '_PREVIEWS.txt'), 'w', encoding='utf-8').write('\n'.join(lineas) + '\n')
        print('%d previews en _PREVIEWS.txt' % len(lineas)); return
    if modo == '--activar':
        for a in adsets():
            h = hechos.get(a['clave'])
            if not h: continue
            post(h['adset_id'], {'status': 'ACTIVE'})
            for x in h['ads'].values():
                post(x['ad_id'], {'status': 'ACTIVE'}); time.sleep(1)
            print('ACTIVE  %s (%d anuncios)' % (a['clave'], len(h['ads'])), flush=True)
        return
    hashes = lee(HASHES)
    for a in adsets():
        for ad in a['ads']:
            sube_imagen(ad['img'], hashes)
    for a in adsets():
        h = hechos.setdefault(a['clave'], {'batch': a['batch'], 'ads': {}})
        if not h.get('adset_id'):
            h['adset_id'], h['adset_name'] = crea_adset(a); guarda(SALIDA, hechos)
            print('  adset    %s %s' % (a['clave'], h['adset_id']), flush=True)
        for ad in a['ads']:
            x = h['ads'].setdefault(nombre_ad(ad), {'img': ad['img']})
            if not x.get('creative_id'):
                x['creative_id'] = crea_creative(a, ad, hashes); guarda(SALIDA, hechos)
            if not x.get('ad_id'):
                x['ad_id'] = crea_ad(ad, h['adset_id'], x['creative_id']); guarda(SALIDA, hechos)
            print('  ad       %s %s %s' % (a['clave'], nombre_ad(ad)[:60], x['ad_id']), flush=True)
            time.sleep(1)
    print('\nlisto en PAUSED. ids en', SALIDA)


if __name__ == '__main__':
    main()

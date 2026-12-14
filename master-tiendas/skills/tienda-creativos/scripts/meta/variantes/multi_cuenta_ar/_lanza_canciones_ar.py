# -*- coding: utf-8 -*-
"""Marca2 ARGENTINA · CANCIONES 3D adaptadas de Chile (04-nov). Copia de _lanza_videos_ar.py con ABO $30 por adset y género por adset.
(Texto original:) Marca2 ARGENTINA · videos IA + animación (03-oct) en PANDA 4 (act_<ID_CUENTA>).
1 video = 1 batch = 1 adset. Plan y copies en `_PLAN_VIDEOS_AR.json`.

Campaña NUEVA «Marca2 AR - ONE CBO - videos»: OUTCOME_SALES, CBO $60/día, LOWEST_COST_WITHOUT_CAP.
Adset: OFFSITE_CONVERSIONS · PURCHASE del píxel «Marca2 Argentina» 1234567890123456 · Argentina ·
mujeres 25-65 · Advantage+ audience OFF · 7d clic / 1d vista · arranca 03-oct 06:00 AR (mismo targeting que las estáticas).
Anuncio: página «La Ruta del Bienestar» 1234567890123456, video_data + miniatura, 2 textos + 2 títulos por
asset_feed_spec, mejoras de creativo OPT_OUT, utm_campaign=marca2_ar_b<N> y utm_content=<archivo>.
Nombre del anuncio = «Vid1 - <nivel> | <archivo.mp4>» (regla del usuario: el nombre lleva el archivo).

Uso (resumible, ids en _LANZAMIENTO_IDS_VIDEOS_AR.json y _META_VIDEOS_AR.json):
  python _lanza_videos_ar.py --seco      → valida plan, archivos y largos; no toca Meta
  python _lanza_videos_ar.py --sube      → sube los 4 videos + miniaturas y espera a que Meta los procese
  python _lanza_videos_ar.py             → crea campaña, adsets, creativos y anuncios en PAUSED
  python _lanza_videos_ar.py --previews  → un link de preview por anuncio (_PREVIEWS.txt)
  python _lanza_videos_ar.py --activar   → enciende campaña, adsets y anuncios (solo tras ver previews)
"""
import io, json, os, re, subprocess, sys, time, uuid, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

TOKEN = os.environ['META_TOKEN']  # SECRETO: antes leía growth-marca3\\secrets\\meta-marca3-token.txt (token app GrowthGuide)
ACT = '1234567890123456'; API = 'v21.0'
RAIZ = os.path.dirname(os.path.abspath(__file__))
PLAN = json.load(io.open(os.path.join(RAIZ, '_PLAN_CANCIONES_AR.json'), encoding='utf-8'))
SALIDA = os.path.join(RAIZ, '_LANZAMIENTO_IDS_CANCIONES_AR.json')
META = os.path.join(RAIZ, '_META_CANCIONES_AR.json')

FECHA = '04/11'
START = '2026-11-04T06:00:00-0300'       # 06:00 Argentina
PAGE = '1234567890123456'; PIXEL = '1234567890123456'
CAMPANA = 'Marca2 AR - ABO - canciones'
PRESUPUESTO_USD = 30   # por ADSET (ABO)
LAND = PLAN['_landings']
DOF = json.dumps({'creative_features_spec': {
    'advantage_plus_creative': {'enroll_status': 'OPT_OUT'},
    'biz_ai': {'enroll_status': 'OPT_OUT'}}})
TARGETING = {
    'geo_locations': {'countries': ['AR'], 'location_types': ['home', 'recent']},
    'age_min': 25, 'age_max': 65, 'genders': [2],
    'brand_safety_content_filter_levels': ['FACEBOOK_RELAXED', 'AN_RELAXED'],
    'targeting_automation': {'advantage_audience': 0},
}


def lee(ruta):
    return json.load(io.open(ruta, encoding='utf-8')) if os.path.exists(ruta) else {}


def guarda(ruta, obj):
    io.open(ruta, 'w', encoding='utf-8').write(json.dumps(obj, ensure_ascii=False, indent=1))


def post(path, campos):
    data = urllib.parse.urlencode({**campos, 'access_token': TOKEN}).encode('utf-8')
    for intento in range(5):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(
                'https://graph.facebook.com/%s/%s' % (API, path), data=data, method='POST'), timeout=180).read())
        except urllib.error.HTTPError as e:
            crudo = e.read().decode('utf-8', 'replace')
            if e.code in (429, 500, 503) or '"code":4,' in crudo.replace(' ', '') or '"code":17,' in crudo.replace(' ', '') or '(#613)' in crudo or '80004' in crudo:
                print('    límite/transitorio, espero 60 s:', crudo[:120], flush=True); time.sleep(60); continue
            raise RuntimeError('HTTP %s %s' % (e.code, crudo[:800]))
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
    for intento in range(10):
        try:
            return json.loads(urllib.request.urlopen(req, timeout=1800).read())
        except urllib.error.HTTPError as e:
            crudo = e.read().decode('utf-8', 'replace')
            if e.code in (429, 500, 503) or '"code": 4' in crudo or 'reduce the amount' in crudo or '80004' in crudo:
                print('    transitorio, espero 5 min:', crudo[:120], flush=True); time.sleep(300); continue
            raise RuntimeError('HTTP %s %s' % (e.code, crudo[:300]))
    raise RuntimeError('reintentos agotados subiendo ' + ruta)


def nombre_adset(a):
    return '%s - Batch#%d - %s | %s' % (FECHA, a['batch'], a['nivel'], a['mensaje'])


def nombre_ad(a):
    return '%s | %s' % (a['anuncio'], a['video'])


def link_de(a):
    return LAND[a['landing']] + '?utm_source=facebook&utm_medium=paid&utm_campaign=marca2_ar_b%d&utm_content=%s' % (
        a['batch'], a['video'].rsplit('.', 1)[0].lower())


def seco():
    for a in PLAN['adsets']:
        ruta = os.path.join(RAIZ, 'videos', a['video'])
        assert os.path.exists(ruta), 'falta ' + ruta
        assert len(a['bodies']) == 2 and len(a['titles']) == 2, a['batch']
        for t in a['titles']: assert len(t) <= 40, (a['batch'], t, len(t))
        for b in a['bodies']: assert len(b) <= 2200, (a['batch'], len(b))
        assert a['landing'] in LAND and a['cta'] == 'SHOP_NOW'
        print('%-14s %-9s %s  géneros=%s' % (a['nivel'], a['cta'], nombre_adset(a), a['generos']))
        print('    ad: %s  (%.1f MB)' % (nombre_ad(a), os.path.getsize(ruta) / 1e6))
        print('    → %s' % link_de(a))
        print('    títulos: %s' % ' · '.join(a['titles']))
    print('\n%d adsets · %d anuncios · ABO «%s» $%d/día por adset · inicio %s' % (len(PLAN['adsets']), len(PLAN['adsets']), CAMPANA, PRESUPUESTO_USD, START))


def sube():
    meta = lee(META)
    os.makedirs(os.path.join(RAIZ, '_thumbs'), exist_ok=True)
    for a in PLAN['adsets']:
        n = a['video']; ruta = os.path.join(RAIZ, 'videos', n)
        h = meta.setdefault(n, {})
        if h.get('video_id') and h.get('image_hash'):
            print('  %-24s ya estaba' % n); continue
        print('  %-24s %6.1f MB subiendo…' % (n, os.path.getsize(ruta) / 1e6), flush=True); t0 = time.time()
        if not h.get('video_id'):
            titulo = 'AR Batch#%d %s' % (a['batch'], n)
            h['video_id'] = multipart('https://graph-video.facebook.com/%s/act_%s/advideos' % (API, ACT),
                                      {'access_token': TOKEN, 'title': titulo, 'name': titulo}, ('source', ruta, 'video/mp4'))['id']
            guarda(META, meta)
        if not h.get('image_hash'):
            jpg = os.path.join(RAIZ, '_thumbs', n.rsplit('.', 1)[0] + '.jpg')
            if not os.path.exists(jpg):  # el primer cuadro es el gancho
                subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '0.4', '-i', ruta, '-frames:v', '1', '-vf', 'scale=720:-2', jpg], check=True)
            d = multipart('https://graph.facebook.com/%s/act_%s/adimages' % (API, ACT), {'access_token': TOKEN}, ('filename', jpg, 'image/jpeg'))
            h['image_hash'] = list(d['images'].values())[0]['hash']
            guarda(META, meta)
        print('     video %s · miniatura %s · %.0f s' % (h['video_id'], h['image_hash'][:12], time.time() - t0), flush=True)
    print('esperando a que Meta procese los videos…', flush=True)
    for _ in range(60):
        pend = [n for n, v in meta.items() if (get(v['video_id'], {'fields': 'status'}).get('status') or {}).get('video_status') != 'ready']
        if not pend:
            print('todos listos'); return
        print('  procesando:', ', '.join(pend), flush=True); time.sleep(20)
    print('OJO: siguen procesando, se puede crear igual y Meta los toma cuando terminen')


def crea_campana():
    d = post('act_%s/campaigns' % ACT, {
        'name': CAMPANA, 'objective': 'OUTCOME_SALES', 'status': 'PAUSED',
        'special_ad_categories': '[]', 'buying_type': 'AUCTION',
        'is_adset_budget_sharing_enabled': 'false'})
    return d['id']


def crea_adset(a, campana):
    d = post('act_%s/adsets' % ACT, {
        'name': nombre_adset(a), 'campaign_id': campana, 'status': 'PAUSED',
        'optimization_goal': 'OFFSITE_CONVERSIONS', 'billing_event': 'IMPRESSIONS',
        'promoted_object': json.dumps({'pixel_id': PIXEL, 'custom_event_type': 'PURCHASE'}),
        'targeting': json.dumps({**TARGETING, 'genders': a['generos']}),
        'daily_budget': str(PRESUPUESTO_USD * 100), 'bid_strategy': 'LOWEST_COST_WITHOUT_CAP',
        'attribution_spec': json.dumps([{'event_type': 'CLICK_THROUGH', 'window_days': 7},
                                        {'event_type': 'VIEW_THROUGH', 'window_days': 1}]),
        'start_time': START,
    })
    return d['id']


def crea_creative(a, m):
    link = link_de(a)
    vd = {'video_id': m['video_id'], 'image_hash': m['image_hash'],
          'message': a['bodies'][0], 'title': a['titles'][0],
          'call_to_action': {'type': a['cta'], 'value': {'link': link}}}
    d = post('act_%s/adcreatives' % ACT, {
        'name': 'AR Batch#%d · %s' % (a['batch'], a['video']),
        'object_story_spec': json.dumps({'page_id': PAGE, 'video_data': vd}),
        'asset_feed_spec': json.dumps({'bodies': [{'text': t} for t in a['bodies']],
                                       'titles': [{'text': t} for t in a['titles']],
                                       'optimization_type': 'DEGREES_OF_FREEDOM'}),
        'degrees_of_freedom_spec': DOF})
    return d['id']


def crea_ad(a, adset_id, creative_id):
    d = post('act_%s/ads' % ACT, {
        'name': nombre_ad(a), 'adset_id': adset_id, 'status': 'PAUSED',
        'creative': json.dumps({'creative_id': creative_id}),
        'tracking_specs': json.dumps([{'action.type': ['offsite_conversion'], 'fb_pixel': [PIXEL]}]),
    })
    return d['id']


def crea():
    meta = lee(META); hechos = lee(SALIDA)
    faltan = [a['video'] for a in PLAN['adsets'] if a['video'] not in meta]
    if faltan:
        print('faltan videos subidos (correr --sube):', faltan); return
    if not hechos.get('campaign_id'):
        hechos['campaign_id'] = crea_campana(); guarda(SALIDA, hechos)
        print('  campaña  %s' % hechos['campaign_id'], flush=True)
    for a in PLAN['adsets']:
        h = hechos.setdefault('b%d' % a['batch'], {})
        if not h.get('adset_id'):
            h['adset_id'] = crea_adset(a, hechos['campaign_id']); h['adset_name'] = nombre_adset(a); guarda(SALIDA, hechos)
            print('  adset    B%d %s' % (a['batch'], h['adset_id']), flush=True)
        if not h.get('creative_id'):
            h['creative_id'] = crea_creative(a, meta[a['video']]); guarda(SALIDA, hechos)
        if not h.get('ad_id'):
            h['ad_id'] = crea_ad(a, h['adset_id'], h['creative_id']); h['ad_name'] = nombre_ad(a); guarda(SALIDA, hechos)
        print('  ad       B%d %s %s' % (a['batch'], nombre_ad(a), h['ad_id']), flush=True)
        time.sleep(1)
    print('\nlisto: todo en PAUSED. ids en %s' % SALIDA)


def previews():
    hechos = lee(SALIDA); lineas = []
    for a in PLAN['adsets']:
        h = hechos.get('b%d' % a['batch'], {})
        if not h.get('ad_id'): continue
        d = get('%s/previews' % h['ad_id'], {'ad_format': 'MOBILE_FEED_STANDARD'})
        src = re.search(r'src="([^"]+)"', d['data'][0]['body']).group(1).replace('&amp;', '&')
        lineas.append('B%d %s\n   %s' % (a['batch'], nombre_ad(a), src))
    io.open(os.path.join(RAIZ, '_PREVIEWS.txt'), 'w', encoding='utf-8').write('\n'.join(lineas) + '\n')
    print('\n'.join(lineas))


def activar():
    hechos = lee(SALIDA)
    post(hechos['campaign_id'], {'status': 'ACTIVE'}); print('ACTIVE  campaña', hechos['campaign_id'], flush=True)
    for a in PLAN['adsets']:
        h = hechos.get('b%d' % a['batch'])
        if not h: continue
        post(h['adset_id'], {'status': 'ACTIVE'})
        post(h['ad_id'], {'status': 'ACTIVE'})
        print('ACTIVE  Batch#%d %s' % (a['batch'], nombre_ad(a)), flush=True); time.sleep(2)
    print('arranca %s' % START)


if __name__ == '__main__':
    modo = next((x for x in sys.argv[1:] if x.startswith('--')), '')
    {'--seco': seco, '--sube': sube, '--previews': previews, '--activar': activar, '': crea}[modo]()

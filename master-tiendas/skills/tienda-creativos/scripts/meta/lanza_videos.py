# -*- coding: utf-8 -*-
"""Tanda de VIDEOS de octubre en ADC12 (#175, #208 ×3, #209, #210), plan en `_PLAN_VIDEOS.json`.
Misma estructura que las tandas anteriores de Marca2 Chile: adset OFFSITE_CONVERSIONS · IMPRESSIONS ·
píxel 123456789012345 PURCHASE · Advantage+ audience ON (edad/género como sugerencia) · CL
home/recent/frequently_in · brand safety relaxed · atribución 7d clic / 1d vista / 1d vista de video ·
página Mi Camino al Bienestar + IG · video_data + asset_feed_spec (2 textos + 2 títulos) · mejoras OPT_OUT.
Un adset por batch; dentro solo cambia el video.

Uso:
  python _lanza_videos.py --seco      → valida plan y ficheros, no toca Meta
  python _lanza_videos.py --sube      → sube los videos + miniatura a los 2 s (resumible, _META_IDS.json)
  python _lanza_videos.py             → crea adsets, creativos y anuncios en PAUSED (resumible)
  python _lanza_videos.py --previews  → un link de preview por anuncio (_PREVIEWS.txt)
  python _lanza_videos.py --activar   → enciende adsets y anuncios (start_time 06:00 Chile)
"""
import io, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request, uuid
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

TOKEN = os.environ['META_TOKEN']  # SECRETO: antes leía growth-marca3\\secrets\\meta-marca3-token.txt (token app GrowthGuide)
ACT = '1234567890123456'; API = 'v21.0'   # MARCA: meta.cuenta (sin act_)
RAIZ = os.path.dirname(os.path.abspath(__file__))
PLAN = json.load(io.open(os.path.join(RAIZ, '_PLAN_VIDEOS.json'), encoding='utf-8'))
META = os.path.join(RAIZ, '_META_IDS.json')
SALIDA = os.path.join(RAIZ, '_LANZAMIENTO_IDS.json')

FECHA = '02/10'                      # prefijo del nombre del adset (por defecto; cada adset puede traer «fecha»)   # prefijo DD/MM del nombre del adset
START = '2026-10-02T06:00:00-0300'   # 06:00 Chile (por defecto; cada adset puede traer «start»)   # MARCA: meta.hora_arranque + marca.zona_horaria (fecha del día siguiente)
# claves sueltas en la línea de comando = solo esos adsets (p. ej. «--activar B176»)
SOLO = [x for x in sys.argv[1:] if not x.startswith('--')]


def plan_adsets():
    return [a for a in PLAN['adsets'] if not SOLO or a['clave'] in SOLO]
PIXEL = '123456789012345'   # MARCA: meta.pixel
# página por adset (decisión del usuario 01-oct): PDP → Marca2 · advertorial → Mi Camino al Bienestar
PAGINAS = {'MARCA2': ('123456789012345', '12345678901234567'), 'CAMINO': ('123456789012345', '12345678901234567'),   # MARCA: meta.pagina_pdp / meta.pagina_advertorial / meta.instagram (pares página↔IG)
           # página nueva de hombres (usuario 29-oct) + su IG «respaldado por la página», creado por API ese día
           'HOMBRE_SANO': ('1234567890123456', '12345678901234567')}
CBO = PLAN['_cbo']; LAND = PLAN['_landings']
DOF = json.dumps({'creative_features_spec': {
    'advantage_plus_creative': {'enroll_status': 'OPT_OUT'},
    'biz_ai': {'enroll_status': 'OPT_OUT'},
    'carousel_to_video': {'enroll_status': 'OPT_OUT'}}})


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
            if e.code in (429, 500, 503) or '"code":4,' in crudo.replace(' ', '') or '"code":17,' in crudo.replace(' ', '') or '(#613)' in crudo:
                print('    limite/transitorio, espero 60 s:', crudo[:120], flush=True); time.sleep(60); continue
            raise RuntimeError('HTTP %s %s' % (e.code, crudo[:600]))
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
    for intento in range(4):
        try:
            return json.loads(urllib.request.urlopen(req, timeout=1800).read())
        except urllib.error.HTTPError as e:
            crudo = e.read().decode('utf-8', 'replace')
            if e.code in (429, 500, 503) or '"code": 4' in crudo or 'reduce the amount' in crudo:
                print('    transitorio, espero 3 min:', crudo[:120], flush=True); time.sleep(180); continue
            raise RuntimeError('HTTP %s %s' % (e.code, crudo[:300]))
    raise RuntimeError('reintentos agotados subiendo ' + ruta)


def videos():
    for a in plan_adsets():
        for ad in a['ads']:
            yield a, ad


def seco():
    ok = True
    for a, ad in videos():
        ruta = os.path.join(RAIZ, 'videos', ad['video'] + '.mp4')
        hay = os.path.exists(ruta)
        ok &= hay
        print('  B%d %-48s %s  → %s %s' % (a['batch'], ad['video'], 'ok' if hay else 'FALTA', a['landing'], a['cta']))
        assert a['cbo'] in CBO and a['landing'] in LAND and a['cta'] in ('SHOP_NOW', 'LEARN_MORE')
        assert 1 <= len(a['bodies']) <= 5 and 1 <= len(a['titles']) <= 5
    print('plan OK' if ok else 'FALTAN FICHEROS')


def sube():
    hechos = lee(META)
    os.makedirs(os.path.join(RAIZ, '_thumbs'), exist_ok=True)
    for a, ad in videos():
        n = ad['video']; ruta = os.path.join(RAIZ, 'videos', n + '.mp4')
        h = hechos.setdefault(n, {})
        if h.get('video_id') and h.get('image_hash'):
            print('  %-48s ya estaba' % n); continue
        print('  %-48s %6.1f MB subiendo…' % (n, os.path.getsize(ruta) / 1e6), flush=True); t0 = time.time()
        if not h.get('video_id'):
            titulo = 'Batch#%d %s' % (a['batch'], n)
            h['video_id'] = multipart('https://graph-video.facebook.com/%s/act_%s/advideos' % (API, ACT),
                                      {'access_token': TOKEN, 'title': titulo, 'name': titulo}, ('source', ruta, 'video/mp4'))['id']
            guarda(META, hechos)
        if not h.get('image_hash'):
            jpg = os.path.join(RAIZ, '_thumbs', n + '.jpg')
            if not os.path.exists(jpg):
                subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '2', '-i', ruta, '-frames:v', '1', '-vf', 'scale=720:-2', jpg], check=True)
            d = multipart('https://graph.facebook.com/%s/act_%s/adimages' % (API, ACT), {'access_token': TOKEN}, ('filename', jpg, 'image/jpeg'))
            h['image_hash'] = list(d['images'].values())[0]['hash']
            guarda(META, hechos)
        print('     video %s · thumb %s · %.0f s' % (h['video_id'], h['image_hash'][:12], time.time() - t0), flush=True)
    print('esperando a que Meta procese…', flush=True)
    for _ in range(60):
        pend = [n for n, v in hechos.items() if (get(v['video_id'], {'fields': 'status'}).get('status') or {}).get('video_status') != 'ready']
        if not pend: print('  los %d listos' % len(hechos)); break
        print('  faltan %d: %s' % (len(pend), ', '.join(pend)), flush=True); time.sleep(30)


def targeting(a=None):
    return {
        'geo_locations': {'countries': ['CL'], 'location_types': ['home', 'recent', 'frequently_in']},  # MARCA: marca.pais
        'age_min': 18, 'age_max': 65, 'genders': (a or {}).get('generos') or [2],
        'brand_safety_content_filter_levels': ['FACEBOOK_RELAXED', 'AN_RELAXED'],
        'targeting_automation': {'advantage_audience': 1, 'individual_setting': {'age': 1, 'gender': 1}},
    }


def crea_adset(a):
    nombre = a['adset'].replace('DD/MM', a.get('fecha', FECHA))
    d = post('act_%s/adsets' % ACT, {
        'name': nombre, 'campaign_id': CBO[a['cbo']], 'status': 'PAUSED',
        'optimization_goal': 'OFFSITE_CONVERSIONS', 'billing_event': 'IMPRESSIONS',
        'promoted_object': json.dumps({'pixel_id': PIXEL, 'custom_event_type': 'PURCHASE'}),
        'targeting': json.dumps(targeting(a)),
        'attribution_spec': json.dumps([{'event_type': 'CLICK_THROUGH', 'window_days': 7},
                                        {'event_type': 'VIEW_THROUGH', 'window_days': 1},
                                        {'event_type': 'ENGAGED_VIDEO_VIEW', 'window_days': 1}]),
        'start_time': a.get('start', START),
    })
    return d['id'], nombre


def crea_creative(a, ad, m):
    link = LAND[a['landing']] + '?utm_source=facebook&utm_medium=paid&utm_campaign=marca2_b%d&utm_content=%s' % (
        a['batch'], ad['nombre'].split(' ')[0].lower())
    vd = {'video_id': m['video_id'], 'image_hash': m['image_hash'],
          'message': a['bodies'][0], 'title': a['titles'][0],
          'call_to_action': {'type': a['cta'], 'value': {'link': link}}}
    if a.get('descripcion'):
        vd['link_description'] = a['descripcion']
    campos = {}
    if len(a['bodies']) > 1 or len(a['titles']) > 1:
        campos['asset_feed_spec'] = json.dumps({'bodies': [{'text': t} for t in a['bodies']],
                                                'titles': [{'text': t} for t in a['titles']],
                                                'optimization_type': 'DEGREES_OF_FREEDOM'})
    page, ig = PAGINAS[a.get('pagina', 'CAMINO')]
    d = post('act_%s/adcreatives' % ACT, {
        'name': 'Batch#%d · %s' % (a['batch'], ad['nombre']),
        'object_story_spec': json.dumps({'page_id': page, 'instagram_user_id': ig, 'video_data': vd}),
        'degrees_of_freedom_spec': DOF, **campos})
    return d['id']


def crea_ad(ad, adset_id, creative_id):
    d = post('act_%s/ads' % ACT, {
        # regla del usuario 01-oct: el nombre del anuncio lleva el nombre del archivo (para hallarlo en Drive)
        'name': ad['nombre'] + (' | ' + ad['archivo'] if ad.get('archivo') else ''), 'adset_id': adset_id, 'status': 'PAUSED',
        'creative': json.dumps({'creative_id': creative_id}),
        'tracking_specs': json.dumps([{'action.type': ['offsite_conversion'], 'fb_pixel': [PIXEL]}]),
    })
    return d['id']


def crea():
    meta = lee(META); hechos = lee(SALIDA)
    for a in plan_adsets():
        h = hechos.setdefault(a['clave'], {'batch': a['batch'], 'cbo': a['cbo'], 'ads': {}})
        if any(ad['video'] not in meta for ad in a['ads']):
            print('  B%d: faltan videos subidos (correr --sube), salto' % a['batch']); continue
        if not h.get('adset_id'):
            h['adset_id'], h['adset_name'] = crea_adset(a); guarda(SALIDA, hechos)
            print('  adset    B%d %s' % (a['batch'], h['adset_id']), flush=True)
        for ad in a['ads']:
            x = h['ads'].setdefault(ad['nombre'], {'video': ad['video']})
            if not x.get('creative_id'):
                x['creative_id'] = crea_creative(a, ad, meta[ad['video']]); guarda(SALIDA, hechos)
            if not x.get('ad_id'):
                x['ad_id'] = crea_ad(ad, h['adset_id'], x['creative_id']); guarda(SALIDA, hechos)
            print('  ad       B%d %-22s %s' % (a['batch'], ad['nombre'], x['ad_id']), flush=True)
            time.sleep(1)
    print('\nlisto en PAUSED. ids en', SALIDA)


def previews():
    hechos = lee(SALIDA); lineas = []
    for a in plan_adsets():
        for nombre, x in hechos.get(a['clave'], {}).get('ads', {}).items():
            d = get('%s/previews' % x['ad_id'], {'ad_format': 'MOBILE_FEED_STANDARD'})
            src = re.search(r'src="([^"]+)"', d['data'][0]['body']).group(1).replace('&amp;', '&')
            lineas.append('B%d %-22s %s' % (a['batch'], nombre, src))
    io.open(os.path.join(RAIZ, '_PREVIEWS.txt'), 'w', encoding='utf-8').write('\n'.join(lineas) + '\n')
    print('\n'.join(lineas))


def recrea(claves):
    """Rehace el creativo de los adsets indicados (p. ej. tras cambiar la página) y se lo pone a sus anuncios."""
    meta = lee(META); hechos = lee(SALIDA)
    for a in PLAN['adsets']:
        if a['clave'] not in claves: continue
        for ad in a['ads']:
            x = hechos[a['clave']]['ads'][ad['nombre']]
            nuevo = crea_creative(a, ad, meta[ad['video']])
            post(x['ad_id'], {'creative': json.dumps({'creative_id': nuevo})})
            x.setdefault('creative_viejo', []).append(x['creative_id']); x['creative_id'] = nuevo
            guarda(SALIDA, hechos)
            print('  B%d %-22s creativo %s (página %s)' % (a['batch'], ad['nombre'], nuevo, a.get('pagina')), flush=True)


def activar():
    hechos = lee(SALIDA)
    for a in plan_adsets():
        h = hechos.get(a['clave'])
        if not h: continue
        post(h['adset_id'], {'status': 'ACTIVE'})
        for nombre, x in h['ads'].items():
            post(x['ad_id'], {'status': 'ACTIVE'}); time.sleep(1)
        print('ACTIVE  B%d (%d anuncios)' % (a['batch'], len(h['ads'])), flush=True)


if __name__ == '__main__':
    modo = next((x for x in sys.argv[1:] if x.startswith('--')), '')
    if modo == '--recrea':
        recrea(SOLO); sys.exit()
    {'--seco': seco, '--sube': sube, '--previews': previews, '--activar': activar, '': crea}[modo]()

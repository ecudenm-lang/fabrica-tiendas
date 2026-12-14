# -*- coding: utf-8 -*-
"""_lanza_ola1.py — Ola 1 de MyTienda1 en la cuenta USA (GMT-5) - USD del BM La-bm1.
1 CBO de ventas · 4 adsets (un batch = un adset, sniper: 1 cuerpo + 3 ganchos) · 12 anuncios · página MyTienda1 ·
destino PDP de la sartén con UTM · arranque 06:00 hora de la cuenta (America/New_York). Resumible: ids en _ids.json.
  python _lanza_ola1.py --seco        → muestra el plan y verifica página, píxel y videos (no escribe nada)
  python _lanza_ola1.py --sube        → sube los 12 videos + miniaturas a la cuenta
  python _lanza_ola1.py crea          → campaña + adsets + creativos + anuncios (todo PAUSED)
  python _lanza_ola1.py --previews    → links de vista previa
  python _lanza_ola1.py --activar     → enciende campaña → adsets → anuncios (start_time ya puesto)
Faltan del usuario: PAGE_ID (MyTienda1 con acceso para el usuario del token), PIXEL_ID y PRESUPUESTO."""
import io, json, os, subprocess, sys, time, urllib.error, urllib.parse, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
TOKEN = io.open(r'D:\CarpetaAnterior\growth-marca3\secrets\meta-marca3-token.txt', encoding='utf-8').read().strip()
API = 'v21.0'
ACT = '1234567890123456'                                  # USA (GMT-5) - USD · BM La-bm1 1234567890123456
CONF = json.load(io.open(os.path.join(AQUI, 'config.json'), encoding='utf-8'))   # page_id, pixel_id, presupuesto_usd
INICIO = '2026-12-08T06:00:00-0500'                       # 06:00 Nueva York = hora de la cuenta
DESC = os.path.join(os.path.expanduser('~'), 'Downloads')
URL = 'https://ejemplo.com'
IDS_P = os.path.join(AQUI, '_ids.json')
IDS = json.load(io.open(IDS_P, encoding='utf-8')) if os.path.exists(IDS_P) else {}


def guarda():
    io.open(IDS_P, 'w', encoding='utf-8').write(json.dumps(IDS, ensure_ascii=False, indent=1))


def _http(req):
    for intento in range(5):
        try:
            return json.loads(urllib.request.urlopen(req, timeout=600).read())
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if isinstance(e, urllib.error.HTTPError):
                cuerpo = e.read().decode('utf-8', 'replace')
                if e.code >= 500 or '"code":17' in cuerpo or '"code":4,' in cuerpo:
                    time.sleep(20 * (intento + 1)); continue
                raise SystemExit('Graph %s: %s' % (e.code, cuerpo[:900]))
            print('   red: %s, reintento' % e, flush=True); time.sleep(10 * (intento + 1)); continue
        except urllib.error.HTTPError as e:
            cuerpo = e.read().decode('utf-8', 'replace')
            if e.code >= 500 or '"code":17' in cuerpo or '"code":4,' in cuerpo:
                time.sleep(20 * (intento + 1)); continue
            raise SystemExit('Graph %s: %s' % (e.code, cuerpo[:900]))
    raise SystemExit('Graph: sin respuesta tras 5 intentos')


def get(path, **q):
    q['access_token'] = TOKEN
    return _http('https://graph.facebook.com/%s/%s?%s' % (API, path, urllib.parse.urlencode(q)))


def post(path, **campos):
    datos = {k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v) for k, v in campos.items()}
    datos['access_token'] = TOKEN
    return _http(urllib.request.Request('https://graph.facebook.com/%s/%s' % (API, path), data=urllib.parse.urlencode(datos).encode()))


def multipart(url, campos, archivo):
    limite = '----bb%d' % int(time.time() * 1000)
    cuerpo = io.BytesIO()
    for k, v in campos.items():
        cuerpo.write(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (limite, k, v)).encode())
    nombre, ruta, mime = archivo
    cuerpo.write(('--%s\r\nContent-Disposition: form-data; name="%s"; filename="%s"\r\nContent-Type: %s\r\n\r\n'
                  % (limite, nombre, os.path.basename(ruta), mime)).encode())
    cuerpo.write(open(ruta, 'rb').read()); cuerpo.write(('\r\n--%s--\r\n' % limite).encode())
    req = urllib.request.Request(url, data=cuerpo.getvalue(), headers={'Content-Type': 'multipart/form-data; boundary=' + limite})
    return _http(req)


def sube_video(ruta, titulo):
    """Subida por partes (resumable) de Meta: start → transfer en trozos → finish. Un POST de 100 MB de una vez da timeout."""
    U = 'https://graph-video.facebook.com/%s/act_%s/advideos' % (API, ACT)
    tam = os.path.getsize(ruta)
    r = _http(urllib.request.Request(U, data=urllib.parse.urlencode({'access_token': TOKEN, 'upload_phase': 'start', 'file_size': tam}).encode()))
    ses, vid, ini, fin = r['upload_session_id'], r['video_id'], int(r['start_offset']), int(r['end_offset'])
    with open(ruta, 'rb') as f:
        while ini < fin:
            f.seek(ini); trozo = f.read(fin - ini)
            tmp = os.path.join(AQUI, '_trozo.bin'); open(tmp, 'wb').write(trozo)
            r = multipart(U, {'access_token': TOKEN, 'upload_phase': 'transfer', 'upload_session_id': ses, 'start_offset': ini},
                          ('video_file_chunk', tmp, 'application/octet-stream'))
            ini, fin = int(r['start_offset']), int(r['end_offset'])
            print('   %s %d/%d MB' % (titulo, ini // 1048576, tam // 1048576), flush=True)
    os.remove(os.path.join(AQUI, '_trozo.bin'))
    _http(urllib.request.Request(U, data=urllib.parse.urlencode({'access_token': TOKEN, 'upload_phase': 'finish',
                                                                   'upload_session_id': ses, 'title': titulo, 'name': titulo}).encode()))
    return vid


# ------------------------------------------------------------------ plan (copy = uno por adset)
CIERRE = 'Hoy desde $79.99 (antes $160).'
BATCHES = [
 dict(b='B1', nombre='antiadherente', angulo='médico · PFAS',
      videos=['MTC_B1_H1_teardown_v2', 'MTC_B1_H2_medico_v2', 'MTC_B1_H3_tenedor_v2'],
      titulo='La última sartén que vas a comprar',
      texto="Esos rayones de tu sartén no desaparecieron: terminaron en tu comida.\n\n"
            "El antiadherente se fabrica con PFAS, químicos que se quedan en el cuerpo por años. ¿Cerámica? Sigue siendo un "
            "recubrimiento. ¿Acero? Se pega todo. ¿Hierro? Pesadísimo.\n\n"
            "MyTienda1 es 100 % titanio puro, sin recubrimiento: el mismo metal de los implantes médicos.\n"
            "✔️ Superficie martillada: el huevo y el salmón se sueltan solitos\n✔️ Aguanta espátula de metal\n"
            "✔️ Pesa menos de 2 libras\n✔️ Garantía de por vida\n\n" + CIERRE + " 👉 Pide la tuya"),
 dict(b='B2', nombre='cosas_negras', angulo='abuela y nieta · escamas',
      videos=['MTC_B2_H1_abuela_v2', 'MTC_B2_H2_pimienta_v2', 'MTC_B2_H3_escamas_v2'],
      titulo='Nada negro en sus huevos',
      texto="¿Qué son esas cositas negras en los huevos de tus nietos?\n\n"
            "No es pimienta. Es el recubrimiento de tu sartén despegándose… y se lo están comiendo.\n\n"
            "Cámbiate a MyTienda1: 100 % titanio puro, sin recubrimiento. Lo que toca su comida es titanio y nada más.\n"
            "✔️ 2 minutos al fuego, un chorrito de agua y lista\n✔️ Espátula de metal sin miedo\n"
            "✔️ Liviana: menos de 2 libras\n✔️ Garantía de por vida\n\n" + CIERRE + " 👉 Cuida lo que comen los tuyos"),
 dict(b='B3', nombre='cuenta_sartenes', angulo='hombre · la cuenta de 30 años',
      videos=['MTC_B3_H1_tickets_v1', 'MTC_B3_H2_garaje_v1', 'MTC_B3_H3_seis_sartenes_v1'],
      titulo='La más barata te salió la más cara',
      texto="Haz la cuenta: una sartén de $20 o $30 cada vez que se raya. En 30 años, casi $500 en sartenes que terminan "
            "en la basura.\n\nEso no es una sartén. Es una suscripción.\n\n"
            "MyTienda1 es 100 % titanio puro, sin recubrimiento que perder: no se raya, no se despega y tiene garantía de por vida.\n\n"
            "La compras una vez. " + CIERRE + " 👉 Cancela la suscripción"),
 dict(b='B4', nombre='empleada', angulo='empleada · los ricos no usan antiadherente',
      videos=['MTC_B4_H1_robo_v2', 'MTC_B4_H2_quince_anos_v2', 'MTC_B4_H3_ricos_v2'],
      titulo='Lo que los ricos no te cuentan',
      texto="15 años limpiando casas de ricos y nunca vi una sola sartén de teflón.\n\n"
            "Un día le pregunté a la señora. Me dijo: «Ay, mija, aquí no usamos de esas. Las prohibimos hace años».\n\n"
            "Ahora cocino como ellos: titanio puro, sin recubrimiento y con garantía de por vida.\n"
            "✔️ Nada se pega\n✔️ Aguanta espátula de metal\n✔️ Una sola sartén para toda la vida\n\n"
            + CIERRE + " 👉 Cocina como cocinan los ricos"),
]
DESCRIPCION = '100 % titanio · Garantía de por vida'


def link(b, v):
    q = {'utm_source': 'meta', 'utm_medium': 'paid', 'utm_campaign': 'ola1-usa', 'utm_content': '%s-%s' % (b['b'].lower(), v.split('_')[2].lower())}
    return URL + '?' + urllib.parse.urlencode(q)


def nombre_ad(v):
    return v                                              # regla de la casa: el anuncio lleva el nombre del archivo


# ------------------------------------------------------------------ pasos
def seco():
    print('cuenta act_%s · inicio %s · presupuesto CBO US$%s/día' % (ACT, INICIO, CONF.get('presupuesto_usd')))
    pg = CONF.get('page_id'); px = CONF.get('pixel_id')
    if pg:
        try:
            print('página', get(pg, fields='name,id'))
        except SystemExit as e:
            print('PÁGINA SIN ACCESO:', e)
    else:
        print('FALTA page_id')
    if px:
        print('píxel', get(px, fields='name,id,last_fired_time'))
    else:
        print('FALTA pixel_id')
    for b in BATCHES:
        print('\n== %s %s · %s\n   título: %s' % (b['b'], b['nombre'], b['angulo'], b['titulo']))
        for v in b['videos']:
            ruta = os.path.join(DESC, v + '.mp4')
            print('   %-32s %s  %s' % (v, 'OK' if os.path.exists(ruta) else 'NO ESTÁ', link(b, v)))


def sube():
    for b in BATCHES:
        for v in b['videos']:
            k = IDS.setdefault('videos', {}).setdefault(v, {})
            ruta = os.path.join(DESC, v + '.mp4')
            if not k.get('video_id'):
                k['video_id'] = sube_video(ruta, v); guarda(); print(v, 'video', k['video_id'], flush=True)
            if not k.get('image_hash'):
                jpg = os.path.join(AQUI, '_thumbs', v + '.jpg'); os.makedirs(os.path.dirname(jpg), exist_ok=True)
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '2', '-i', ruta, '-frames:v', '1', '-q:v', '2', jpg], check=True)
                r = multipart('https://graph.facebook.com/%s/act_%s/adimages' % (API, ACT), {'access_token': TOKEN}, ('filename', jpg, 'image/jpeg'))
                k['image_hash'] = list(r['images'].values())[0]['hash']; guarda(); print(v, 'miniatura', k['image_hash'], flush=True)
    print('subidos', len(IDS.get('videos', {})))


def locale_es():
    r = get('search', type='adlocale', q='Español')            # «Español (todos)» = 1002
    ks = [x['key'] for x in r.get('data', []) if 'todos' in x.get('name', '').lower() or x.get('name', '').lower() == 'spanish (all)']
    return ks or [1002]


def crea():
    pg, px, pres = CONF['page_id'], CONF['pixel_id'], int(round(float(CONF['presupuesto_usd']) * 100))
    if not IDS.get('campaign'):
        r = post('act_%s/campaigns' % ACT, name='CBO | OLA 1 | MyTienda1 | USA', objective='OUTCOME_SALES', status='PAUSED',
                 special_ad_categories=[], daily_budget=pres, bid_strategy='LOWEST_COST_WITHOUT_CAP')
        IDS['campaign'] = r['id']; guarda(); print('campaña', r['id'])
    loc = IDS.get('locales') or locale_es(); IDS['locales'] = loc; guarda()
    for b in BATCHES:
        a = IDS.setdefault('adsets', {}).setdefault(b['b'], {})
        if not a.get('id'):
            tg = {'geo_locations': {'countries': ['US']}, 'locales': loc, 'age_min': 18, 'age_max': 65,   # edad abierta (usuario 08-dic)
                  'targeting_automation': {'advantage_audience': 0},
                  'publisher_platforms': ['facebook', 'instagram', 'messenger']}   # usuario 08-dic: sin Advantage+ ni Audience Network
            r = post('act_%s/adsets' % ACT, name='BATCH %s | %s | %s' % (b['b'], b['nombre'], b['angulo']), campaign_id=IDS['campaign'],
                     status='PAUSED', billing_event='IMPRESSIONS', optimization_goal='OFFSITE_CONVERSIONS',
                     promoted_object={'pixel_id': px, 'custom_event_type': 'PURCHASE'}, targeting=tg, start_time=INICIO)
            a['id'] = r['id']; guarda(); print('adset', b['b'], r['id'])
        for v in b['videos']:
            k = IDS['videos'][v]
            if not k.get('creative'):
                spec = {'page_id': pg, 'video_data': {'video_id': k['video_id'], 'image_hash': k['image_hash'], 'message': b['texto'],
                                                      'title': b['titulo'], 'link_description': DESCRIPCION,
                                                      'call_to_action': {'type': 'SHOP_NOW', 'value': {'link': link(b, v)}}}}
                r = post('act_%s/adcreatives' % ACT, name=v, object_story_spec=spec,
                         degrees_of_freedom_spec={'creative_features_spec': {'advantage_plus_creative': {'enroll_status': 'OPT_OUT'}, 'biz_ai': {'enroll_status': 'OPT_OUT'}, 'carousel_to_video': {'enroll_status': 'OPT_OUT'}}})
                k['creative'] = r['id']; guarda(); print('creativo', v, r['id'])
            if not k.get('ad'):
                r = post('act_%s/ads' % ACT, name=nombre_ad(v), adset_id=a['id'], creative={'creative_id': k['creative']}, status='PAUSED',
                         tracking_specs=[{'action.type': ['offsite_conversion'], 'fb_pixel': [px]}])
                k['ad'] = r['id']; guarda(); print('anuncio', v, r['id'])
    print('creado todo en PAUSED')


def previews():
    for v, k in IDS.get('videos', {}).items():
        if k.get('ad'):
            r = get('%s/previews' % k['ad'], ad_format='MOBILE_FEED_STANDARD')
            src = r['data'][0]['body'].split('src="')[1].split('"')[0].replace('&amp;', '&') if r.get('data') else ''
            k['preview'] = src; print(v, src)
    guarda()


def activar():
    post(IDS['campaign'], status='ACTIVE'); print('campaña ACTIVE')
    for b in BATCHES:
        post(IDS['adsets'][b['b']]['id'], status='ACTIVE'); print('adset', b['b'], 'ACTIVE')
        for v in b['videos']:
            post(IDS['videos'][v]['ad'], status='ACTIVE'); print('anuncio', v, 'ACTIVE')
    for k in [IDS['campaign']] + [IDS['adsets'][b['b']]['id'] for b in BATCHES]:
        print(get(k, fields='name,effective_status,start_time'))


if __name__ == '__main__':
    a = sys.argv[1:2]
    {'--seco': seco, '--sube': sube, 'crea': crea, '--previews': previews, '--activar': activar}.get(a[0] if a else '', lambda: print(__doc__))()

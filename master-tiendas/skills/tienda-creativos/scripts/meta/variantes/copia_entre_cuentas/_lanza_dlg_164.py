# -*- coding: utf-8 -*-
"""BATCH #164 «Te lo dijo Raúl» (drama Wan, hombre: ambulancia → fantasma → «tu compadre te avisó» → 3 meses) → DLG - MX,
ONE CBO | MX | DLG (la normal), destino /pages/adv-arterias-tapadas (hombre 50-60). Adset NUEVO copiando targeting/
atribución/píxel del #158 de esa CBO. Arranca YA (pedido del usuario 14-nov: «que parta ahora»). Mismo método que _lanza_dlg_158.py.
  python -u _lanza_dlg_164.py | --previews | --activar"""
import io, json, os, re, subprocess, sys
sys.argv = [sys.argv[0], 'DLG_ONE'] + sys.argv[1:]
import _copia_cuenta as C
DLG = C.DLG; CBO = '123456789012345678'; ADSET_REF = '123456789012345678'   # #158 de la ONE CBO DLG
START = '2026-11-14T10:50:00-0600'
VIDEO = r'D:/videos/VT_FANTASMA_HOMBRE_MX/final/VT_FANTASMA_HOMBRE_v1.mp4'
PAGE = '123456789012345'   # Comunidad de apoyo a la presión arterial (advertorial)
LINK = ('https://ejemplo.com'
        '&utm_content=b164-fantasma-tedijoraul-advarterias')
ADSET_NAME = 'BATCH #164 | EXT AJO | DRAMA WAN FANTASMA | TE LO DIJO RAUL: TU COMPADRE TE AVISO TRES VECES'
AD_NAME = 'VT164 - drama fantasma wan - TE-LO-DIJO-RAUL - ADV - C1H1 | VT_FANTASMA_HOMBRE_v1.mp4'
BODIES = [
    '«A Toño nadie le avisó… o eso creía.» Su compadre Raúl se lo dijo tres veces: «tu pastilla te baja el número, pero tus '
    'arterias ya están tiesas». Toño se rió, le echó más sal a la carne y aventó la bolsa al cajón. La siguiente vez que Raúl '
    'lo vio fue en terapia intensiva.\n\nRaúl andaba en 165. Tres meses después, en 125. Lo único que hizo distinto: una '
    'cápsula de ajo negro japonés, envejecido 24 meses, cada mañana con el desayuno, junto a su pastilla de siempre.\n\n'
    'Tú ya viste el video. ¿Cuándo vas a tomar la decisión?',
    'Si tu presión no baja aunque te tomes la pastilla, tus arterias te están avisando. Tres meses de tratamiento: compra 2 '
    'bolsas y llévate la tercera gratis, con 60 días de garantía.',
]
TITLES = ['Su compadre se lo dijo tres veces', 'Tres meses de tratamiento: compra 2, lleva 3']
DESC = 'Una cápsula al día · 60 días de garantía'
SAL = os.path.join(C.RAIZ, '_IDS_DLG_164.json')
h = C.lee(SAL)

if '--previews' in sys.argv:
    r = C.req('%s/previews?ad_format=MOBILE_FEED_STANDARD' % h['ad_id'])
    src = re.search(r'src="([^"]+)"', r['data'][0]['body']).group(1).replace('&amp;', '&')
    io.open(os.path.join(C.RAIZ, '_PREVIEWS_164.txt'), 'w', encoding='utf-8').write(src + '\n')
    print(src); sys.exit(0)
if '--activar' in sys.argv:
    C.req(h['adset_id'], {'status': 'ACTIVE'}); C.req(h['ad_id'], {'status': 'ACTIVE'})
    print('ACTIVADOS adset', h['adset_id'], 'ad', h['ad_id'], 'arranca', START); sys.exit(0)

if not h.get('video_id'):
    r = subprocess.run(['curl.exe', '-s', '-F', 'source=@' + VIDEO, '-F', 'name=VT_FANTASMA_HOMBRE_v1.mp4',
                        '-F', 'access_token=' + C.TOKEN, 'https://graph-video.facebook.com/%s/act_%s/advideos' % (C.API, DLG)],
                       capture_output=True, text=True, timeout=3600)
    h['video_id'] = json.loads(r.stdout)['id']; C.guarda(SAL, h); print('video', h['video_id'], flush=True)
if not h.get('image_hash'):
    jpg = os.path.join(C.RAIZ, '_thumb_164.jpg')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '2', '-i', VIDEO, '-frames:v', '1', '-q:v', '2', jpg], check=True)
    r = subprocess.run(['curl.exe', '-s', '-F', 'filename=@' + jpg, '-F', 'access_token=' + C.TOKEN,
                        'https://graph.facebook.com/%s/act_%s/adimages' % (C.API, DLG)], capture_output=True, text=True)
    d = json.loads(r.stdout)['images']; h['image_hash'] = list(d.values())[0]['hash']; C.guarda(SAL, h); print('miniatura', h['image_hash'])

if not h.get('adset_id'):
    s = C.req('%s?fields=targeting,promoted_object,attribution_spec,optimization_goal,billing_event' % ADSET_REF)
    h['adset_id'] = C.req('act_%s/adsets' % DLG, {
        'name': ADSET_NAME, 'campaign_id': CBO, 'status': 'PAUSED', 'start_time': START,
        'optimization_goal': s['optimization_goal'], 'billing_event': s['billing_event'],
        'promoted_object': json.dumps(s['promoted_object']), 'targeting': json.dumps(s['targeting'], ensure_ascii=False),
        'attribution_spec': json.dumps(s['attribution_spec'])})['id']
    C.guarda(SAL, h); print('adset', h['adset_id'], flush=True)

if not h.get('creative_id'):
    DOF = {'creative_features_spec': {'advantage_plus_creative': {'enroll_status': 'OPT_OUT'}, 'biz_ai': {'enroll_status': 'OPT_OUT'},
                                      'carousel_to_video': {'enroll_status': 'OPT_OUT'}}}
    vd = {'video_id': h['video_id'], 'image_hash': h['image_hash'], 'call_to_action': {'type': 'LEARN_MORE', 'value': {'link': LINK}}}
    afs = {'bodies': [{'text': b} for b in BODIES], 'titles': [{'text': t} for t in TITLES], 'descriptions': [{'text': DESC}],
           'optimization_type': 'DEGREES_OF_FREEDOM'}
    h['creative_id'] = C.req('act_%s/adcreatives' % DLG, {
        'name': AD_NAME, 'object_story_spec': json.dumps({'page_id': PAGE, 'video_data': vd}, ensure_ascii=False),
        'asset_feed_spec': json.dumps(afs, ensure_ascii=False), 'degrees_of_freedom_spec': json.dumps(DOF)})['id']
    C.guarda(SAL, h); print('creativo', h['creative_id'], flush=True)
if not h.get('ad_id'):
    h['ad_id'] = C.req('act_%s/ads' % DLG, {'name': AD_NAME, 'adset_id': h['adset_id'], 'status': 'PAUSED',
                                             'creative': json.dumps({'creative_id': h['creative_id']})})['id']
    C.guarda(SAL, h); print('anuncio', h['ad_id'], flush=True)
print('LISTO en PAUSED:', json.dumps(h))

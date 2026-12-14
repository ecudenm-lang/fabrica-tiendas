# -*- coding: utf-8 -*-
"""Lanza ONE CBO AJO UK en la cuenta UK-ADC37. 16 adsets x 4 anuncios.

ESTRUCTURA
  campana  ONE CBO AJO UK          CBO, $480/dia, el presupuesto arriba y reparte Facebook
  adset    BATCH{n} - {avatar} - {angulo}     16, uno por sub-avatar+angulo
  anuncio  nota / pizarra / grabado / rayosX  4 por adset; el nombre es SOLO el formato,
           para poder agrupar por formato sobre los 16 adsets de una vez

POR QUE ES RESUMIBLE
  Cada etapa escribe sus ids en `_lanzamiento_ids.json` y al reanudar salta lo ya creado.
  Con 64 anuncios, un fallo a mitad sin esto deja la cuenta a medio construir y no hay
  forma limpia de saber que se creo y que no.

TODO SE CREA EN PAUSED
  Y se activa al final, en lote, cuando ya esta todo montado y revisado. Asi no arranca
  media campana si algo revienta por el camino.

  python lanza_one_cbo_ajo_uk.py            monta todo en PAUSED
  python lanza_one_cbo_ajo_uk.py --activar  pone campana, adsets y anuncios en ACTIVE
"""
import io
import json
import os
import subprocess
import sys
import time
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ACT = 'act_<ID_CUENTA>'
PAGE = '1234567890123456'
PIXEL = '1234567890123456'
API = 'https://graph.facebook.com/v21.0'
TOKEN = os.environ['META_TOKEN']  # SECRETO: antes leía growth-marca3\\secrets\\meta-marca3-token.txt (token app GrowthGuide)

CAMPANA = 'ONE CBO AJO UK'
PRESUPUESTO = 48000          # centavos de USD = $480/dia, en la CAMPANA

def arranque_6am():
    """Las 6:00 EN HORA DE LA CUENTA, siempre.

    No se usa el reloj de esta maquina: su base de zonas dio Europe/London como GMT en
    agosto, cuando Londres esta en BST, y eso son 60 minutos de error. La hora buena sale
    de la cabecera Date de la propia Graph API mas el offset que declara la cuenta.
    """
    import calendar
    import email.utils
    req = urllib.request.Request('%s/%s?fields=timezone_offset_hours_utc&access_token=%s'
                                 % (API, ACT, TOKEN))
    with urllib.request.urlopen(req, timeout=60) as r:
        off = int(json.loads(r.read().decode('utf-8'))['timezone_offset_hours_utc'])
        utc = calendar.timegm(email.utils.parsedate(r.headers['Date']))
    ahora = utc + off * 3600                      # epoch desplazado a hora de cuenta
    dia = ahora - ahora % 86400
    seis = dia + 6 * 3600
    if seis <= ahora + 900:                       # si las 6 ya pasaron, manana
        seis += 86400
    y = time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime(seis))
    return '%s%+03d00' % (y, off)


ARRANQUE = arranque_6am()
ESTADO = r'D:\videos\_lanzamiento_ids.json'

RAIZ = r'D:\videos\CAMPANA_AJO_UK'
CARPETA = {'C': '1_ADSET_C', 'H': '2_ADSET_H', 'B': '3_ADSET_B', 'G': '4_ADSET_G'}
# Los cuatro barren el eje del diseno. Editorial queda fuera por redundante con rayosX
# (los dos son maquetas disenadas) y el grabado porque va SIN pouch: esa diferencia no es
# de diseno y ensuciaria su lectura. Con estos cuatro, los cuatro llevan pouch.
FORMATOS = ['nota', 'pizarra', 'split', 'rayosX']

VOC = json.load(io.open('D:/apify/marca1/reports/ANGULOS_VOC.json', encoding='utf-8'))
CP = json.load(io.open('D:/videos/copies/_ad_copies_ajo_uk.json', encoding='utf-8'))
ANG = {a['code']: a for a in CP['angulos']}
DEST = CP['destinos']

# los 16, en orden: por sub-avatar (C, H, B, G) y dentro por rank de VoC
PLAN = []
for k in ('C', 'H', 'B', 'G'):
    for f in [x for x in VOC[k]['angulos'] if x['entra']]:
        PLAN.append(dict(avatar=k, code=f['code'], desc=f['desc'],
                         batch=len(PLAN) + 1))


def cargar():
    if os.path.exists(ESTADO):
        return json.load(io.open(ESTADO, encoding='utf-8'))
    return dict(campana=None, adsets={}, imagenes={}, ads={})


def guardar(s):
    io.open(ESTADO, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(s, ensure_ascii=False, indent=1))


def post(ruta, campos):
    campos = dict(campos)
    campos['access_token'] = TOKEN
    datos = urllib.parse.urlencode(campos).encode('utf-8')
    for intento in range(4):
        try:
            with urllib.request.urlopen('%s/%s' % (API, ruta), datos, timeout=120) as r:
                return json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            cuerpo = e.read().decode('utf-8', 'replace')
            # el 429 y el 500 se reintentan con techo; el resto es error nuestro y se para
            if e.code in (429, 500, 503) and intento < 3:
                time.sleep(6 * (intento + 1))
                continue
            raise SystemExit('FALLO en %s\n%s' % (ruta, cuerpo[:900]))
    raise SystemExit('sin reintentos en %s' % ruta)


def sube_imagen(ruta):
    """El campo `bytes` espera base64 y falla; se usa `filename` con curl multipart."""
    r = subprocess.run(['curl', '-s', '-F', 'filename=@%s' % ruta,
                        '%s/%s/adimages?access_token=%s' % (API, ACT, TOKEN)],
                       capture_output=True, text=True, timeout=300)
    d = json.loads(r.stdout)
    if 'images' not in d:
        raise SystemExit('imagen %s -> %s' % (ruta, r.stdout[:500]))
    return list(d['images'].values())[0]['hash']


def monta():
    s = cargar()

    # ── 1 · campana ──────────────────────────────────────────────────────────────
    if not s['campana']:
        r = post('%s/campaigns' % ACT, {
            'name': CAMPANA,
            'objective': 'OUTCOME_SALES',
            'status': 'PAUSED',
            'special_ad_categories': '[]',
            'daily_budget': PRESUPUESTO,
            'bid_strategy': 'LOWEST_COST_WITHOUT_CAP',
        })
        s['campana'] = r['id']
        guardar(s)
        print('campana %s  %s  $%.0f/dia' % (s['campana'], CAMPANA, PRESUPUESTO / 100.0))
    else:
        print('campana %s (ya estaba)' % s['campana'])

    # ── 2 · los 16 adsets ────────────────────────────────────────────────────────
    for p in PLAN:
        nombre = 'BATCH%d - %s - %s' % (p['batch'], p['avatar'], p['code'])
        if nombre in s['adsets']:
            continue
        r = post('%s/adsets' % ACT, {
            'name': nombre,
            'campaign_id': s['campana'],
            'billing_event': 'IMPRESSIONS',
            'optimization_goal': 'OFFSITE_CONVERSIONS',
            'promoted_object': json.dumps({'pixel_id': PIXEL,
                                           'custom_event_type': 'PURCHASE'}),
            'targeting': json.dumps({
                'geo_locations': {'countries': ['GB']},
                # Advantage+ audience OFF: si Meta expande el publico, el test deja de
                # medir el angulo y pasa a medir a Meta.
                'targeting_automation': {'advantage_audience': 0},
            }),
            'start_time': ARRANQUE,
            'status': 'PAUSED',
        })
        s['adsets'][nombre] = r['id']
        guardar(s)
        print('  adset %s  %s' % (r['id'], nombre))

    # ── 3 · las 64 imagenes ──────────────────────────────────────────────────────
    for p in PLAN:
        for fmt in FORMATOS:
            arch = os.path.join(RAIZ, CARPETA[p['avatar']],
                                '%s_%s.png' % (p['code'], fmt))
            clave = '%s_%s' % (p['code'], fmt)
            if clave in s['imagenes']:
                continue
            s['imagenes'][clave] = sube_imagen(arch)
            guardar(s)
            print('  img %-18s %s' % (clave, s['imagenes'][clave][:16]))

    # ── 4 · los 64 anuncios ──────────────────────────────────────────────────────
    for p in PLAN:
        a = ANG[p['code']]
        d = DEST[p['avatar']]
        nombre_adset = 'BATCH%d - %s - %s' % (p['batch'], p['avatar'], p['code'])
        for fmt in FORMATOS:
            clave = '%s_%s' % (p['code'], fmt)
            if clave in s['ads']:
                continue
            creativo = post('%s/adcreatives' % ACT, {
                'name': '%s %s' % (p['code'], fmt),
                'object_story_spec': json.dumps({
                    'page_id': PAGE,
                    'link_data': {
                        'image_hash': s['imagenes'][clave],
                        'link': d['url'],
                        'message': a['copies'][0],
                        'name': a['headlines'][0],
                        'description': a['description'],
                        'call_to_action': {'type': 'LEARN_MORE',
                                           'value': {'link': d['url']}},
                    }}),
                # Mejoras de creativo OFF, misma razon que Advantage+: si Meta reescribe
                # el texto o recorta la imagen, el test deja de medir lo nuestro.
                # `standard_enhancements` esta deprecado desde 2025; hay que apagarlas una
                # por una. La que mas importa es text_optimizations, que reescribe el copy.
                'degrees_of_freedom_spec': json.dumps({
                    'creative_features_spec': {
                        f: {'enroll_status': 'OPT_OUT'} for f in (
                            'text_optimizations', 'image_touchups', 'enhance_cta',
                            'image_brightness_and_contrast', 'inline_comment',
                            'image_templates', 'add_text_overlay')}}),
            })
            r = post('%s/ads' % ACT, {
                'name': fmt,
                'adset_id': s['adsets'][nombre_adset],
                'creative': json.dumps({'creative_id': creativo['id']}),
                'status': 'PAUSED',
            })
            s['ads'][clave] = r['id']
            guardar(s)
            print('  ad  %s  %-14s en %s' % (r['id'], fmt, nombre_adset))

    print('')
    print('montado: 1 campana · %d adsets · %d imagenes · %d anuncios  (todo PAUSED)'
          % (len(s['adsets']), len(s['imagenes']), len(s['ads'])))


def activa():
    s = cargar()
    n = 0
    for k, i in s['ads'].items():
        post(i, {'status': 'ACTIVE'})
        n += 1
    print('%d anuncios ACTIVE' % n)
    for k, i in s['adsets'].items():
        post(i, {'status': 'ACTIVE'})
    print('%d adsets ACTIVE' % len(s['adsets']))
    post(s['campana'], {'status': 'ACTIVE'})
    print('campana ACTIVE · arranca %s' % ARRANQUE)


if '--activar' in sys.argv:
    activa()
else:
    monta()

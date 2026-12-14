# -*- coding: utf-8 -*-
"""ONE CBO de Marca4 Chile: campana + 4 adsets + 10 anuncios de video.

QUE MONTA
  Campana OUTCOME_SALES a $150/dia con el presupuesto EN LA CAMPANA (one-CBO: Facebook
  reparte, y las unicas palancas son lanzar campanas nuevas o pausar). Cuatro adsets, uno
  por capa de conciencia, y dentro de cada uno sus videos compartiendo copy.

  Arranque a las **06:00 hora de la cuenta**. PANDA 4 esta en America/Santiago, que es la
  del mercado, asi que las 06:00 de la cuenta son las 06:00 de Chile.

POR QUE UN COPY POR ADSET Y SOLO LA VARIANTE 1
  Dentro de un adset la unica variable tiene que ser el VIDEO. Si los anuncios de un mismo
  adset llevaran copies distintos, el test mediria copy+video mezclados y no diria cual
  video funciona. La **variante 2 queda de reserva**: es la otra entrada al mismo angulo, y
  se lanza cuando este angulo gane, para separar angulo de ejecucion.

TRES COSAS APAGADAS A PROPOSITO
  · **Advantage+ audience OFF** (`targeting_automation.advantage_audience = 0`): si Meta
    expande el publico, el test deja de medir la capa y pasa a medir a Meta.
  · **Mejoras de creativo OFF**, una por una — `standard_enhancements` esta deprecado desde
    2025. La que mas importa es `text_optimizations`, que **reescribe el copy**.
  · **Sin bid cap**: LOWEST_COST_WITHOUT_CAP. El cost cap es la palanca de la zombie, no la
    del arranque.

LA HORA NO SALE DEL RELOJ DE ESTA MAQUINA
  Su base de zonas ya dio una vez Europe/London como GMT en agosto — 60 minutos de error.
  Se calcula desde la cabecera `Date` de la Graph API mas el `timezone_offset_hours_utc`
  que declara la cuenta.

ENCENDER TAMBIEN VA POR API, Y NO ES OPCIONAL
  Un adset creado por la API **no se puede activar desde Ads Manager**: la interfaz lo
  rechaza pidiendo actualizar la segmentacion por lugar (#1870194), que es una validacion
  de la UI y no del objeto, y desde ahi no tiene arreglo. Asi que `--activar` enciende
  adsets Y anuncios por API. Encender con `start_time` puesto **no lanza nada**: siguen
  esperando a su hora.

EL CUPO, QUE HOY ES EL RIESGO REAL
  PANDA 4 tiene **cero anuncios activos**, y el cupo de ads_management es
  `60 + 400 x anuncios_activos` por hora: o sea **60 llamadas/hora**, el suelo. Montar esto
  son ~30 escrituras. Por eso el script es **resumible** —los ids se guardan tras CADA
  paso— y vigila el cupo entre llamadas. El cron de `bz-sync` esta pausado para la ventana
  de lanzamiento y **hay que volver a encenderlo despues**:
      select cron.alter_job(3, active := true);
  En cuanto los 10 anuncios esten activos el cupo pasa a 4.060/hora y esto deja de doler.
"""
import io
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

TOKEN = os.environ['META_TOKEN']  # SECRETO: antes leía growth-marca3\\secrets\\meta-marca3-token.txt (token app GrowthGuide)
API = 'https://graph.facebook.com/v21.0'
ACT = 'act_<ID_CUENTA>'                     # PANDA 4 · USD · America/Santiago
PAGE = '1234567890123456'                        # Observatorio de Salud Visual
PIXEL = '1234567890123456'                       # MARCA3
PRESUPUESTO = 15000                              # centavos de USD = $150/dia
PAIS = 'CL'

CAMPANA = 'Marca4 CL - ONE CBO - videos'
DESTINO = 'https://ejemplo.com'

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDS = os.path.join(RAIZ, 'assets', 'videos_mx', '_META_IDS.json')
COPIES = os.path.join(RAIZ, 'assets', 'videos_mx', '_AD_COPIES_CL.json')
ESTADO = os.path.join(RAIZ, 'assets', 'videos_mx', '_LANZAMIENTO_IDS.json')


# ── cupo ────────────────────────────────────────────────────────────────────────
def cupo(cabeceras):
    h = cabeceras.get('X-Business-Use-Case-Usage')
    if not h:
        return 0, 0
    peor, esp = 0, 0
    for v in json.loads(h).values():
        for x in v:
            peor = max(peor, x.get('call_count', 0), x.get('total_time', 0),
                       x.get('total_cputime', 0))
            esp = max(esp, x.get('estimated_time_to_regain_access', 0))
    return peor, esp


def llama(ruta, campos=None, metodo='POST'):
    """Una llamada, con reintento ante 429 usando el tiempo que dice la propia cabecera."""
    url = '%s/%s' % (API, ruta)
    for _ in range(5):
        try:
            if campos is None:
                req = urllib.request.Request(
                    url + ('&' if '?' in url else '?') + 'access_token=' +
                    urllib.parse.quote(TOKEN))
            else:
                d = dict(campos, access_token=TOKEN)
                req = urllib.request.Request(
                    url, data=urllib.parse.urlencode(d).encode('utf-8'), method=metodo)
            with urllib.request.urlopen(req, timeout=180) as r:
                p, _e = cupo(r.headers)
                if p >= 95:                    # deja aire para el siguiente paso
                    print('      (cupo %d%%, respiro 60 s)' % p, flush=True)
                    time.sleep(60)
                return json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            crudo = e.read().decode('utf-8', 'replace')
            if e.code == 429 or 'too many calls' in crudo.lower():
                _p, esp = cupo(e.headers)
                m = max(esp, 3)
                print('      429 — esperando %d min' % m, flush=True)
                time.sleep(m * 60 + 10)
                continue
            raise RuntimeError('HTTP %s en %s: %s' % (e.code, ruta, crudo[:400]))
    raise RuntimeError('429 persistente en %s' % ruta)


def arranque_6am():
    """Las 06:00 EN HORA DE LA CUENTA. Ver la cabecera del modulo."""
    import calendar
    import email.utils
    url = ('%s/%s?fields=timezone_offset_hours_utc&access_token=%s'
           % (API, ACT, urllib.parse.quote(TOKEN)))
    with urllib.request.urlopen(url, timeout=60) as r:
        off = int(json.loads(r.read().decode('utf-8'))['timezone_offset_hours_utc'])
        utc = calendar.timegm(email.utils.parsedate(r.headers['Date']))
    ahora = utc + off * 3600
    seis = (ahora - ahora % 86400) + 6 * 3600
    if seis <= ahora + 900:                        # si las 6 ya pasaron, manana
        seis += 86400
    return ('%s%+03d00' % (time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime(seis)), off),
            seis - ahora)


def cargar():
    if os.path.exists(ESTADO):
        return json.load(io.open(ESTADO, encoding='utf-8'))
    return {'campana': None, 'adsets': {}, 'creativos': {}, 'ads': {}}


def guardar(s):
    io.open(ESTADO, 'w', encoding='utf-8').write(
        json.dumps(s, ensure_ascii=False, indent=1))


def main():
    activar = '--activar' in sys.argv
    med = json.load(io.open(IDS, encoding='utf-8'))
    doc = json.load(io.open(COPIES, encoding='utf-8'))
    s = cargar()

    faltan = [v for a in doc['adsets'] for v in a['videos'] if v not in med]
    if faltan:
        print('FALTAN VIDEOS POR SUBIR: %s' % ', '.join(faltan))
        sys.exit(1)

    arr, faltan_s = arranque_6am()
    print('arranque %s  (dentro de %.1f h)\n' % (arr, faltan_s / 3600.0))

    # ── 1 · campana ─────────────────────────────────────────────────────────────
    if not s['campana']:
        r = llama('%s/campaigns' % ACT, {
            'name': CAMPANA,
            'objective': 'OUTCOME_SALES',
            'status': 'PAUSED',
            'special_ad_categories': '[]',
            'daily_budget': str(PRESUPUESTO),
            'bid_strategy': 'LOWEST_COST_WITHOUT_CAP',
        })
        s['campana'] = r['id']
        guardar(s)
    print('campana %s  %s  $%.0f/dia' % (s['campana'], CAMPANA, PRESUPUESTO / 100.0))

    # ── 2 · los 4 adsets ────────────────────────────────────────────────────────
    for a in doc['adsets']:
        n = a['adset']
        if n in s['adsets']:
            print('  adset %s  %s (ya estaba)' % (s['adsets'][n], n))
            continue
        r = llama('%s/adsets' % ACT, {
            'name': n,
            'campaign_id': s['campana'],
            'billing_event': 'IMPRESSIONS',
            'optimization_goal': 'OFFSITE_CONVERSIONS',
            'promoted_object': json.dumps({'pixel_id': PIXEL,
                                           'custom_event_type': 'PURCHASE'}),
            'targeting': json.dumps({
                'geo_locations': {'countries': [PAIS]},
                'targeting_automation': {'advantage_audience': 0},
            }),
            'start_time': arr,
            'status': 'PAUSED',
        })
        s['adsets'][n] = r['id']
        guardar(s)
        print('  adset %s  %s' % (r['id'], n))

    # ── 3 · los 10 anuncios ─────────────────────────────────────────────────────
    for a in doc['adsets']:
        # variante 1 para todos los videos del adset: la unica variable es el VIDEO
        copy, titular = a['copies'][0], a['headlines'][0]
        enlace = '%s?utm_campaign=vp_cl_%s' % (DESTINO, a['batch'].lower())
        for v in a['videos']:
            if v in s['ads']:
                print('    ad %s  %-14s (ya estaba)' % (s['ads'][v], v))
                continue
            if v not in s['creativos']:
                c = llama('%s/adcreatives' % ACT, {
                    'name': v,
                    'object_story_spec': json.dumps({
                        'page_id': PAGE,
                        'video_data': {
                            'video_id': med[v]['video_id'],
                            'image_hash': med[v]['image_hash'],
                            'message': copy,
                            'title': titular,
                            'link_description': a['description'],
                            'call_to_action': {'type': 'LEARN_MORE',
                                               'value': {'link': enlace}},
                        }}),
                    'degrees_of_freedom_spec': json.dumps({
                        'creative_features_spec': {
                            f: {'enroll_status': 'OPT_OUT'} for f in (
                                'text_optimizations', 'image_touchups', 'enhance_cta',
                                'image_brightness_and_contrast', 'inline_comment',
                                'image_templates', 'add_text_overlay',
                                'video_auto_crop', 'adapt_to_placement')}}),
                })
                s['creativos'][v] = c['id']
                guardar(s)
            r = llama('%s/ads' % ACT, {
                'name': v,
                'adset_id': s['adsets'][a['adset']],
                'creative': json.dumps({'creative_id': s['creativos'][v]}),
                'status': 'PAUSED',
            })
            s['ads'][v] = r['id']
            guardar(s)
            print('    ad %s  %-14s  %s' % (r['id'], v, a['batch']))

    print('\n%d adsets · %d anuncios · TODO EN PAUSED' % (len(s['adsets']), len(s['ads'])))

    if activar:
        print('\n── ENCENDIENDO (siguen esperando a las 06:00) ────────────────────')
        # LA CAMPANA TAMBIEN, y es el fallo que casi se cuela: encender los adsets y los
        # anuncios NO basta. Con la campana en PAUSED no arranca nada a las 06:00, y en
        # Ads Manager todo se ve encendido salvo la fila de arriba. Va PRIMERO: si algo
        # revienta a media activacion, es mejor una campana viva con adsets apagados
        # (no gasta) que adsets vivos colgando de una campana muerta (parece roto).
        llama(s['campana'], {'status': 'ACTIVE'})
        print('  CAMPANA ON  %s' % CAMPANA)
        for n, i in s['adsets'].items():
            llama(i, {'status': 'ACTIVE'})
            print('  adset  ON  %s' % n)
        for v, i in s['ads'].items():
            llama(i, {'status': 'ACTIVE'})
            print('  ad     ON  %s' % v)
        print('\nlisto. Arranca %s' % arr)
    else:
        print('\npara encender:  python -u _lanza_cbo_cl.py --activar')
    print('\nRECORDATORIO: reactivar el cron de bz-sync cuando esto este arriba ->')
    print('  select cron.alter_job(3, active := true);')


if __name__ == '__main__':
    main()

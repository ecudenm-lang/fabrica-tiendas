# -*- coding: utf-8 -*-
"""Tras --activar: comenta en cada tarjeta madre de ClickUp los ids del lanzamiento y la pasa a «testeando».
Escribe con el token de El usuario (CLICKUP_TOKEN de motor-creativos-dtc\\.env), pedido del usuario 01-oct.
Uso: python _clickup_lanzado.py [--seco]"""
import io, json, os, re, sys, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
RAIZ = os.path.dirname(os.path.abspath(__file__))
TOK = os.environ['CLICKUP_TOKEN']  # SECRETO: antes lo leía de motor-creativos-dtc\\.env (token de Usuario)
PLAN = json.load(io.open(os.path.join(RAIZ, '_PLAN_VIDEOS.json'), encoding='utf-8'))
IDS = json.load(io.open(os.path.join(RAIZ, '_LANZAMIENTO_IDS.json'), encoding='utf-8'))
META = json.load(io.open(os.path.join(RAIZ, '_META_IDS.json'), encoding='utf-8'))
SECO = '--seco' in sys.argv
SOLO = [x for x in sys.argv[1:] if not x.startswith('--')]  # claves sueltas = solo esos batches
NOMBRE_CBO = {'PRINCIPAL': 'ONECBO - CORE', 'RT': 'RT | Linfático - Most Aware', 'HOMBRES': 'ONECBO - HOMBRES', 'MENOPAUSIA': '28/1 - Linfatico - Menopausia'}
LANDING = {'ADV': 'advertorial /pages/adv-cl-angiologo (CTA Más información)', 'PDP': 'PDP /products/marca2-pdp-nueva (CTA Comprar)',
           'ADV_OG': 'advertorial OG /pages/advertorial-gotas (CTA Más información)', 'PDP_HOMBRE': 'PDP Hombre /products/gotas-marca2-hombre (CTA Comprar)',
           'GOTAS_MARCA2': 'PDP /products/gotas-marca2 (CTA Comprar)',
           'ADV_MENO': 'advertorial menopausia /pages/menopausia-10razones (CTA Más información)',
           'ADV_HOMBRE': 'advertorial hombres /pages/advertorial-gotas-hombres (CTA Más información)'}


def api(metodo, ruta, cuerpo=None):
    req = urllib.request.Request('https://api.clickup.com/api/v2/' + ruta, method=metodo,
                                 data=json.dumps(cuerpo).encode('utf-8') if cuerpo is not None else None,
                                 headers={'Authorization': TOK, 'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=60).read() or b'{}')


for a in PLAN['adsets']:
    if SOLO and a['clave'] not in SOLO: continue
    h = IDS[a['clave']]; tarea = PLAN['_clickup'][str(a['batch'])]
    lineas = ['🚀 LANZADO · arranca %s (Chile)' % a.get('start', a.get('fecha', '02/10') + ' 06:00'),
              'Cuenta ADC12 act_<ID_CUENTA> · campaña %s %s' % (NOMBRE_CBO[a['cbo']], PLAN['_cbo'][a['cbo']]),
              'Página %s + IG · destino %s' % ({'MARCA2': 'Marca2', 'CAMINO': 'Mi Camino al Bienestar', 'HOMBRE_SANO': 'El Camino del Hombre Sano'}[a['pagina']], LANDING[a['landing']]),
              'Adset: %s · %s' % (h['adset_name'], h['adset_id'])]
    for nombre, x in h['ads'].items():
        lineas.append('%s · %s → ad %s · creative %s · video %s' % (nombre, x['video'], x['ad_id'], x['creative_id'], META[x['video']]['video_id']))
    lineas.append('utm_campaign=marca2_b%d' % a['batch'])
    texto = '\n'.join(lineas)
    print('—— %s\n%s' % (tarea, texto))
    if SECO: continue
    api('POST', 'task/%s/comment' % tarea, {'comment_text': texto, 'notify_all': False})
    api('PUT', 'task/%s' % tarea, {'status': 'testeando'})
    print('   comentado y a «testeando»')

# -*- coding: utf-8 -*-
"""11-nov: B32 (#237, mujeres) y B33 (#202, hombres) en CUENTA 4, dentro de las CBO ya separadas por género.
Reusa _lanza_canciones_ar (subida, creativo, anuncio). Adset con start_time 11-nov 06:00 AR; cada CBO +US$30.
  python _lanza_c4_1111.py --sube       → sube videos + miniaturas a la cuenta
  python _lanza_c4_1111.py              → crea adsets/creativos/anuncios en PAUSED (start 06:00)
  python _lanza_c4_1111.py --previews   → links de preview
  python _lanza_c4_1111.py --activar    → enciende adset + anuncio y sube +30 cada CBO (solo con OK del usuario)
"""
import io, json, os, re, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import _lanza_canciones_ar as L

L.ACT = '1234567890123456'
L.PLAN = json.load(io.open(os.path.join(L.RAIZ, '_PLAN_CANCIONES_C4_1111.json'), encoding='utf-8'))
L.LAND = L.PLAN['_landings']
L.META = os.path.join(L.RAIZ, '_META_CANCIONES_C4_1111.json')
L.SALIDA = os.path.join(L.RAIZ, '_LANZAMIENTO_IDS_C4_1111.json')
L.FECHA = '11/11'
START = '2026-11-11T06:00:00-0300'


def crea():
    meta = L.lee(L.META); h = L.lee(L.SALIDA)
    for a in L.PLAN['adsets']:
        assert meta.get(a['video'], {}).get('image_hash'), 'falta subir ' + a['video']
        x = h.setdefault('b%d' % a['batch'], {})
        if not x.get('adset_id'):
            x['adset_id'] = L.post('act_%s/adsets' % L.ACT, {
                'name': L.nombre_adset(a), 'campaign_id': a['campana'], 'status': 'PAUSED',
                'optimization_goal': 'OFFSITE_CONVERSIONS', 'billing_event': 'IMPRESSIONS',
                'promoted_object': json.dumps({'pixel_id': L.PIXEL, 'custom_event_type': 'PURCHASE'}),
                'targeting': json.dumps({**L.TARGETING, 'genders': a['generos']}),
                'attribution_spec': json.dumps([{'event_type': 'CLICK_THROUGH', 'window_days': 7},
                                                {'event_type': 'VIEW_THROUGH', 'window_days': 1}]),
                'start_time': START})['id']
            x['adset_name'] = L.nombre_adset(a); L.guarda(L.SALIDA, h)
        if not x.get('creative_id'):
            x['creative_id'] = L.crea_creative(a, meta[a['video']]); L.guarda(L.SALIDA, h)
        if not x.get('ad_id'):
            x['ad_id'] = L.crea_ad(a, x['adset_id'], x['creative_id']); x['ad_name'] = L.nombre_ad(a); L.guarda(L.SALIDA, h)
        print('  B%d adset %s · ad %s · campaña %s' % (a['batch'], x['adset_id'], x['ad_id'], a['campana']), flush=True)
    print('listo en PAUSED · start', START)


def activar():
    h = L.lee(L.SALIDA)
    for a in L.PLAN['adsets']:
        x = h['b%d' % a['batch']]
        if not x.get('presupuesto_subido'):
            act = int(L.get(a['campana'], {'fields': 'daily_budget'})['daily_budget'])
            L.post(a['campana'], {'daily_budget': str(act + 3000)})
            x['presupuesto_subido'] = '%d→%d' % (act // 100, act // 100 + 30); L.guarda(L.SALIDA, h)
        L.post(x['adset_id'], {'status': 'ACTIVE'}); L.post(x['ad_id'], {'status': 'ACTIVE'})
        print('ACTIVE B%d · CBO %s US$%s/día' % (a['batch'], a['campana'], x['presupuesto_subido']), flush=True)
    for a in L.PLAN['adsets']:
        x = h['b%d' % a['batch']]
        s = L.get(x['adset_id'], {'fields': 'effective_status,start_time'}); d = L.get(x['ad_id'], {'fields': 'effective_status'})
        print('  B%d adset %s (start %s) · ad %s' % (a['batch'], s['effective_status'], s['start_time'], d['effective_status']))


if __name__ == '__main__':
    if '--sube' in sys.argv:
        L.sube()
    elif '--previews' in sys.argv:
        L.previews()
    elif '--activar' in sys.argv:
        activar()
    else:
        crea()

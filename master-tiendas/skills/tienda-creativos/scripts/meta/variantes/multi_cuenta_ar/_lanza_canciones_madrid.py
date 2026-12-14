# -*- coding: utf-8 -*-
"""05-nov: las 6 canciones AR (B26-B31, mismos videos, copies, públicos, página y píxel que la CBO canciones de PANDA 4)
en otra cuenta de PANDA CL: PANDA - MADRID 4 (123456789012345, USD) y PANDA - MADRID 2 (123456789012345, EUR).
CBO «Marca2 AR - ONE CBO - canciones» con el presupuesto que diga el usuario; arranca YA (sin start_time futuro).
Resumible: ids por cuenta en _META_CANCIONES_<TAG>.json y _LANZAMIENTO_IDS_CANCIONES_<TAG>.json.
  python _lanza_canciones_madrid.py M4 --sube
  python _lanza_canciones_madrid.py M4 --presupuesto 1000      → crea en PAUSED
  python _lanza_canciones_madrid.py M4 --activar
"""
import json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import _lanza_canciones_ar as L

CUENTAS = {'M4': '123456789012345', 'M2': '123456789012345', 'C4': '1234567890123456'}  # C4 = CUENTA 4 - PESO ARGENTINO (BM ALVEX 1), 07-nov
TAG = sys.argv[1]; assert TAG in CUENTAS, TAG
L.ACT = CUENTAS[TAG]
L.META = os.path.join(L.RAIZ, '_META_CANCIONES_%s.json' % TAG)
L.SALIDA = os.path.join(L.RAIZ, '_LANZAMIENTO_IDS_CANCIONES_%s.json' % TAG)
L.FECHA = sys.argv[sys.argv.index('--fecha') + 1] if '--fecha' in sys.argv else '05/11'
CAMPANA = 'Marca2 AR - ONE CBO - canciones'


def arg(nombre):
    return sys.argv[sys.argv.index(nombre) + 1] if nombre in sys.argv else None


def crea(presupuesto):
    meta = L.lee(L.META); h = L.lee(L.SALIDA)
    faltan = [a['video'] for a in L.PLAN['adsets'] if not meta.get(a['video'], {}).get('image_hash')]
    assert not faltan, 'faltan videos subidos: %s' % faltan
    if not h.get('campaign_id'):
        h['campaign_id'] = L.post('act_%s/campaigns' % L.ACT, {
            'name': CAMPANA, 'objective': 'OUTCOME_SALES', 'status': 'PAUSED',
            'special_ad_categories': '[]', 'buying_type': 'AUCTION',
            'daily_budget': str(int(presupuesto) * 100), 'bid_strategy': 'LOWEST_COST_WITHOUT_CAP'})['id']
        L.guarda(L.SALIDA, h); print('  campaña CBO %s ($%s/día)' % (h['campaign_id'], presupuesto), flush=True)
    for a in L.PLAN['adsets']:
        b = 'b%d' % a['batch']; x = h.setdefault(b, {})
        if not x.get('adset_id'):
            x['adset_id'] = L.post('act_%s/adsets' % L.ACT, {
                'name': L.nombre_adset(a), 'campaign_id': h['campaign_id'], 'status': 'PAUSED',
                'optimization_goal': 'OFFSITE_CONVERSIONS', 'billing_event': 'IMPRESSIONS',
                'promoted_object': json.dumps({'pixel_id': L.PIXEL, 'custom_event_type': 'PURCHASE'}),
                'targeting': json.dumps({**L.TARGETING, 'genders': a['generos']}),
                'attribution_spec': json.dumps([{'event_type': 'CLICK_THROUGH', 'window_days': 7},
                                                {'event_type': 'VIEW_THROUGH', 'window_days': 1}]),
                # --start «2026-11-07T06:00:00-0300» (07-nov, C4); sin --start arranca al encender
                **({'start_time': arg('--start')} if arg('--start') else {})})['id']
            x['adset_name'] = L.nombre_adset(a); L.guarda(L.SALIDA, h)
        if not x.get('creative_id'):
            x['creative_id'] = L.crea_creative(a, meta[a['video']]); L.guarda(L.SALIDA, h)
        if not x.get('ad_id'):
            x['ad_id'] = L.crea_ad(a, x['adset_id'], x['creative_id']); x['ad_name'] = L.nombre_ad(a); L.guarda(L.SALIDA, h)
        print('  B%d adset %s · ad %s' % (a['batch'], x['adset_id'], x['ad_id']), flush=True)
        time.sleep(1)
    print('listo en PAUSED · ids en', L.SALIDA)


def activar():
    h = L.lee(L.SALIDA)
    L.post(h['campaign_id'], {'status': 'ACTIVE'}); print('ACTIVE  CBO', h['campaign_id'], flush=True)
    for a in L.PLAN['adsets']:
        x = h['b%d' % a['batch']]
        L.post(x['adset_id'], {'status': 'ACTIVE'}); L.post(x['ad_id'], {'status': 'ACTIVE'})
        print('ACTIVE  Batch#%d' % a['batch'], flush=True); time.sleep(2)


if __name__ == '__main__':
    if '--sube' in sys.argv:
        L.sube()
    elif '--activar' in sys.argv:
        activar()
    else:
        crea(arg('--presupuesto'))

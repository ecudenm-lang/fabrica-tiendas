# -*- coding: utf-8 -*-
"""25-oct (pedido del usuario): los 7 BOFU de «RT | BOFU AJO10 | MX» pasan a la oferta nueva de Kaching, COMPRA 1 + 1 GRATIS
a $799 (antes $699), EDITANDO los mismos anuncios (sin adsets nuevos), y la campaña se prende a $40/día.
- Imágenes: D1, D3, E2, F3 y F4 desde bofu/gen799 (editadas con nano: solo cambian las cifras). A3 y B2 no dicen precio.
- Copy: $699 → $799 y $350 → $400 en textos y títulos (B86, B88, B89, B90). El link sigue siendo /discount/AJO10 (10% extra).
- Cada anuncio recibe un creativo NUEVO (mismo link, misma página); Meta deja el anuncio en PAUSED al cambiarlo.
   python _edita_799.py            → sube imágenes, crea creativos y los asigna (resumible, _RT_799_IDS.json)
   python _edita_799.py --previews → links de preview
   python _edita_799.py --activar  → campaña $40/día ACTIVE → adsets → anuncios"""
import base64, io, json, os, re, subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.argv_orig = sys.argv[:]; sys.argv = [sys.argv[0]]
import _lanza as L                       # post/get/link/DOF/PAGE del lanzador de BOFU
sys.argv = sys.argv_orig
RT = json.load(io.open(os.path.join(AQUI, '_RT_IDS.json'), encoding='utf-8'))
LZ = json.load(io.open(os.path.join(AQUI, '_LANZAMIENTO_IDS.json'), encoding='utf-8'))
SAL = os.path.join(AQUI, '_RT_799_IDS.json')
GEN = r'D:\apify\marca1\bofu\gen799'
NUEVAS = ['D1_350_cada_bolsa', 'D3_menos_que_su_cafe', 'E2_oh_no_pretexto', 'F3_mala_noticia', 'F4_tianguis_marchante']
CAMPANA = RT['campaign_id']; PRESUPUESTO = 4000          # $40/día


def precio(s):
    return s.replace('$699', '$799').replace('$350', '$400')


def lee(): return json.load(io.open(SAL, encoding='utf-8')) if os.path.exists(SAL) else {}
def guarda(o): io.open(SAL, 'w', encoding='utf-8').write(json.dumps(o, ensure_ascii=False, indent=1))


def adset_de(img):
    for a in L.PLAN['adsets']:
        for ad in a['ads']:
            if ad['img'] == img: return a, ad
    raise KeyError(img)


def edita():
    h = lee()
    for img, ad_id in RT['ads'].items():
        a, ad = adset_de(img)
        a2 = dict(a, bodies=[precio(b) for b in a['bodies']], titles=[precio(t) for t in a['titles']])
        cambia_img = img in NUEVAS
        if not cambia_img and a2['bodies'] == a['bodies'] and a2['titles'] == a['titles']:
            print('  %-24s sin cambios (no dice precio)' % img); continue
        x = h.setdefault(img, {'ad_id': ad_id})
        if cambia_img and not x.get('hash'):
            jpg = os.path.join(GEN, img + '.jpg')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(GEN, img + '.png'), '-q:v', '2', jpg], check=True)
            d = L.post('act_%s/adimages' % L.ACT, {'bytes': base64.b64encode(open(jpg, 'rb').read()).decode(), 'name': 'VT%d_%s_799.jpg' % (a['batch'], img)})
            x['hash'] = list(d['images'].values())[0]['hash']; guarda(h)
        if not x.get('creative_id'):
            hh = x.get('hash') or json.load(io.open(L.META, encoding='utf-8'))[img]
            cid = L.crea_creative(a2, ad, hh)
            x['creative_id'] = cid; x['bodies'] = a2['bodies']; x['titles'] = a2['titles']; guarda(h)
        if not x.get('asignado'):
            L.post(ad_id, {'creative': json.dumps({'creative_id': x['creative_id']})})
            x['asignado'] = time.strftime('%Y-%m-%d %H:%M'); guarda(h)
        print('  %-24s ad %s ← creativo %s%s' % (img, ad_id, x['creative_id'], ' (imagen $799)' if cambia_img else ' (solo copy)'), flush=True)
        time.sleep(2)


def previews():
    lineas = []
    for img, ad_id in RT['ads'].items():
        d = L.get('%s/previews' % ad_id, {'ad_format': 'MOBILE_FEED_STANDARD'})
        lineas.append('%-24s %s' % (img, re.search(r'src="([^"]+)"', d['data'][0]['body']).group(1).replace('&amp;', '&')))
    io.open(os.path.join(AQUI, '_PREVIEWS_799.txt'), 'w', encoding='utf-8').write('\n'.join(lineas) + '\n')
    print('\n'.join(lineas))


def activar():
    L.post(CAMPANA, {'daily_budget': PRESUPUESTO, 'status': 'ACTIVE'}); print('campaña ACTIVE · $%d/día' % (PRESUPUESTO // 100))
    for k, s in RT['adsets'].items():
        L.post(s, {'status': 'ACTIVE'}); print('  adset', k, 'ACTIVE')
    for img, ad_id in RT['ads'].items():
        L.post(ad_id, {'status': 'ACTIVE'}); print('  ad', img, 'ACTIVE'); time.sleep(1)


if __name__ == '__main__':
    modo = next((x for x in sys.argv[1:] if x.startswith('--')), '')
    {'--previews': previews, '--activar': activar, '': edita}[modo]()

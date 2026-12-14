# Destinos con datos de Shopify: la landing real de cada visita (utm -> anuncio), gasto repartido por sesiones
import json, io, collections
cs = json.load(io.open('_campaigns.json', encoding='utf-8'))
AJO = {c['id'] for c in cs if c['created_time'] >= '2026-05-28'}
ads = json.load(io.open('_ads_ajo.json', encoding='utf-8'))
vida = [r for r in json.load(io.open('_ins_vida.json', encoding='utf-8')) if r['campaign_id'] in AJO]
S = json.load(io.open('_shop_utm_ajo.json', encoding='utf-8')) + json.load(io.open('_shop_utm_nombres.json', encoding='utf-8'))
exec(open('_real.py', encoding='utf-8').read().split('# reparte cada fila')[0].split("TAB = json.load")[0])  # helpers
ad_spend = {r['ad_id']: float(r['spend']) for r in vida}
ad_adset = {r['ad_id']: r['adset_id'] for r in vida}
adset_ads = collections.defaultdict(list)
for r in vida: adset_ads[r['adset_id']].append(r['ad_id'])
import urllib.parse


def links(c):
    L = []; o = c.get('object_story_spec') or {}; ld = o.get('link_data') or {}
    if ld.get('link'): L.append(ld['link'])
    v = (((o.get('video_data') or {}).get('call_to_action') or {}).get('value') or {}).get('link')
    if v: L.append(v)
    for x in (c.get('asset_feed_spec') or {}).get('link_urls') or []:
        if x.get('website_url'): L.append(x['website_url'])
    return L


cambio = json.load(io.open('_cambio_links.json', encoding='utf-8'))
txt2ad = {}
for k, a in ads.items():
    for l in links(a.get('creative') or {}):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(l).query)
        if 'utm_content' in q: txt2ad[q['utm_content'][0]] = k
for k, v in cambio.items():
    for l in ([v['link_viejo']] if isinstance(v['link_viejo'], str) else v['link_viejo'] or []):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(l).query)
        if 'utm_content' in q: txt2ad[q['utm_content'][0]] = k


def norm(p):
    p = (p or '?').rstrip('/') or '/'
    low = p.lower()
    if low == '/pages/adv-ajo2pr': return '/pages/adv-ajo2PR'
    return p


# sesiones por (anuncio, landing)
AL = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0.0]))
for r in S:
    uc = r.get('utm_content') or ''
    v = [int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_reached_checkout']), int(r['sessions_that_completed_checkout'])]
    if uc in ads: tgt = {uc: 1.0}
    elif uc in adset_ads:
        tot = sum(ad_spend[a] for a in adset_ads[uc]) or 1
        tgt = {a: ad_spend[a] / tot for a in adset_ads[uc]}
    elif uc in txt2ad: tgt = {txt2ad[uc]: 1.0}
    else: continue
    for a, w in tgt.items():
        x = AL[a][norm(r['landing_page_path'])]
        for i in range(4): x[i] += v[i] * w
# landing por anuncio y gasto repartido
L = collections.defaultdict(lambda: {'ses': 0, 'atc': 0, 'chk': 0, 'compras': 0, 'spend': 0, 'ads': set()})
for a, d in AL.items():
    tot = sum(x[0] for x in d.values()) or 1
    for land, x in d.items():
        g = L[land]; g['ses'] += x[0]; g['atc'] += x[1]; g['chk'] += x[2]; g['compras'] += x[3]
        g['spend'] += ad_spend.get(a, 0) * x[0] / tot; g['ads'].add(a)
out = []
for land, g in L.items():
    if g['ses'] < 100: continue
    g['ads'] = len(g['ads']); g['landing'] = land
    g['cvr'] = 100 * g['compras'] / g['ses']; g['atc_rate'] = 100 * g['atc'] / g['ses']; g['chk_rate'] = 100 * g['chk'] / g['ses']
    g['cpa'] = g['spend'] / max(g['compras'], 1)
    out.append(g)
out.sort(key=lambda g: -g['ses'])
json.dump(out, io.open('_destinos_real.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('%-42s %8s %7s %6s %6s %6s %7s %5s' % ('landing', 'sesiones', 'gasto', 'compras', 'ATC%', 'CVR%', 'CPA', 'ads'))
for g in out:
    print('%-42s %8.0f %7.0f %6.0f %6.1f %6.2f %7.1f %5d' % (g['landing'][:42], g['ses'], g['spend'], g['compras'], g['atc_rate'], g['cvr'], g['cpa'], g['ads']))

# Cruza las sesiones de Shopify (utm) con los anuncios de Meta: ventas "reales" por creativo y por destino
import json, io, collections, urllib.parse
cs = json.load(io.open('_campaigns.json', encoding='utf-8'))
AJO = {c['id'] for c in cs if c['created_time'] >= '2026-05-28'}
ads = json.load(io.open('_ads_ajo.json', encoding='utf-8'))
vida = [r for r in json.load(io.open('_ins_vida.json', encoding='utf-8')) if r['campaign_id'] in AJO]
cambio = json.load(io.open('_cambio_links.json', encoding='utf-8'))
S = json.load(io.open('_shop_utm_ajo.json', encoding='utf-8')) + json.load(io.open('_shop_utm_nombres.json', encoding='utf-8'))
TAB = json.load(io.open('_tabla.json', encoding='utf-8'))
GV = json.load(io.open('_grupos.json', encoding='utf-8'))
GI = json.load(io.open('_grupos_img.json', encoding='utf-8'))


def act(r, k, t='actions'):
    for a in r.get(t) or []:
        if a['action_type'] == k: return float(a['value'])
    return 0


ad_adset = {r['ad_id']: r['adset_id'] for r in vida}
ad_spend = {r['ad_id']: float(r['spend']) for r in vida}
ad_meta = {r['ad_id']: act(r, 'purchase') for r in vida}
adset_ads = collections.defaultdict(list)
for r in vida: adset_ads[r['adset_id']].append(r['ad_id'])


def links(c):
    L = []; o = c.get('object_story_spec') or {}; ld = o.get('link_data') or {}
    if ld.get('link'): L.append(ld['link'])
    v = (((o.get('video_data') or {}).get('call_to_action') or {}).get('value') or {}).get('link')
    if v: L.append(v)
    for x in (c.get('asset_feed_spec') or {}).get('link_urls') or []:
        if x.get('website_url'): L.append(x['website_url'])
    return L


# utm_content textual -> anuncio
txt2ad = {}
for k, a in ads.items():
    for l in links(a.get('creative') or {}):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(l).query)
        if 'utm_content' in q: txt2ad[q['utm_content'][0]] = k
for k, v in cambio.items():
    for l in ([v['link_viejo']] if isinstance(v['link_viejo'], str) else v['link_viejo'] or []):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(l).query)
        if 'utm_content' in q: txt2ad[q['utm_content'][0]] = k

# reparte cada fila de Shopify a anuncios
real = collections.defaultdict(lambda: [0.0, 0.0, 0.0])   # ad -> sesiones, carrito, compras
real_land = collections.defaultdict(lambda: [0, 0, 0])     # landing -> sesiones, carrito, compras (solo PANDA 7)
sin = [0, 0]
for r in S:
    uc = r.get('utm_content') or ''
    s, c, p = int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_completed_checkout'])
    if r['utm_campaign'] in AJO or not r['utm_campaign'].isdigit():
        x = real_land[r['landing_page_path']]; x[0] += s; x[1] += c; x[2] += p
    if uc in ads: tgt = {uc: 1.0}
    elif uc in adset_ads:
        tot = sum(ad_spend[a] for a in adset_ads[uc]) or 1
        tgt = {a: ad_spend[a] / tot for a in adset_ads[uc]}
    elif uc in txt2ad: tgt = {txt2ad[uc]: 1.0}
    else:
        sin[0] += s; sin[1] += p; continue
    for a, w in tgt.items():
        y = real[a]; y[0] += s * w; y[1] += c * w; y[2] += p * w
print('sin mapear: sesiones %d compras %d' % tuple(sin))
print('compras reales mapeadas %.0f  vs Meta %.0f' % (sum(v[2] for v in real.values()), sum(ad_meta.values())))
json.dump({'ad': real, 'landing': real_land}, io.open('_real.json', 'w', encoding='utf-8'), ensure_ascii=False)

# por creativo
ad2g = {}
for g in GV:
    for a in g['ads']: ad2g[a['ad_id']] = g['id']
for g in GI:
    for a in g['ads']: ad2g[a['ad_id']] = g['id']
G = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
for a, v in real.items():
    if a in ad2g:
        x = G[ad2g[a]]; x[0] += v[0]; x[1] += v[1]; x[2] += v[2]
for r in TAB:
    v = G.get(r['id'], [0, 0, 0]); r['ses_real'] = round(v[0]); r['atc_real'] = round(v[1]); r['compras_real'] = round(v[2], 1)
json.dump(TAB, io.open('_tabla.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n== videos: Meta vs Shopify (compras en la misma sesión)')
for r in sorted([r for r in TAB if r['tipo'] == 'video'], key=lambda r: -r['compras'])[:22]:
    print('%-42s Meta %4.0f  Shopify %5.1f  ratio %.2f  CPA real %6.1f  ses %6d' % (r['nombre'][:42], r['compras'], r['compras_real'], r['compras_real'] / max(r['compras'], 1), r['spend'] / max(r['compras_real'], 0.5), r['ses_real']))
print('\n== imagenes')
for r in sorted([r for r in TAB if r['tipo'] != 'video'], key=lambda r: -r['compras'])[:22]:
    print('%-42s Meta %4.0f  Shopify %5.1f  ratio %.2f  CPA real %6.1f' % (r['adset'][:42], r['compras'], r['compras_real'], r['compras_real'] / max(r['compras'], 1), r['spend'] / max(r['compras_real'], 0.5)))

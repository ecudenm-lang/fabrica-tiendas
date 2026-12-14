# -*- coding: utf-8 -*-
"""27-oct: qué anuncios ENCENDIDOS de PANDA 7 llegan a la tienda sin utm. Solo lee.
Mira el link del creative (object_story_spec / asset_feed_spec) y sus url_tags. Guarda _auditoria.json."""
import io, json, os, sys
sys.path.insert(0, r'D:\apify\marca1\informe_panda7')
import meta
AQUI = os.path.dirname(os.path.abspath(__file__))

CF = 'creative{id,name,url_tags,object_story_spec,asset_feed_spec,effective_object_story_id,object_type,call_to_action_type}'
ads = meta.todas(meta.ACT + '/ads', {'fields': 'id,name,effective_status,campaign{id,name,effective_status},adset{id,name,effective_status},' + CF,
                                      'filtering': json.dumps([{'field': 'effective_status', 'operator': 'IN', 'value': ['ACTIVE', 'PENDING_REVIEW', 'IN_PROCESS', 'WITH_ISSUES']}]),
                                      'limit': 200})


def links(c):
    s = c.get('object_story_spec') or {}
    out = []
    ld = s.get('link_data') or {}
    if ld.get('link'): out.append(ld['link'])
    v = ((ld.get('call_to_action') or {}).get('value') or {}).get('link')
    if v: out.append(v)
    vd = s.get('video_data') or {}
    v = ((vd.get('call_to_action') or {}).get('value') or {}).get('link')
    if v: out.append(v)
    for u in (c.get('asset_feed_spec') or {}).get('link_urls') or []:
        if u.get('website_url'): out.append(u['website_url'])
    return out


filas = []
for a in ads:
    c = a.get('creative') or {}
    ls = links(c)
    tags = c.get('url_tags') or ''
    con = 'utm_' in tags or any('utm_' in l for l in ls)
    filas.append({'ad': a['id'], 'nombre': a['name'], 'estado': a['effective_status'], 'campana': a['campaign']['name'],
                  'camp_estado': a['campaign']['effective_status'], 'adset': a['adset']['name'], 'creative': c.get('id'),
                  'post': c.get('effective_object_story_id'), 'afs': bool(c.get('asset_feed_spec')), 'oss': bool(c.get('object_story_spec')),
                  'links': ls, 'url_tags': tags, 'con_utm': con})
json.dump(filas, io.open(os.path.join(AQUI, '_auditoria.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(filas), 'encendidos ·', sum(not f['con_utm'] for f in filas), 'sin utm\n')
for f in sorted(filas, key=lambda f: (f['con_utm'], f['campana'], f['nombre'])):
    print('%s | %s | %s | %s | afs=%s oss=%s | %s | tags=%s' % ('OK ' if f['con_utm'] else 'SIN', f['campana'][:28], f['nombre'][:60], f['estado'],
          f['afs'], f['oss'], (f['links'] or ['(sin link en spec)'])[0][:110], f['url_tags'][:60]))

# Inventario PANDA 7: insights por anuncio (vida entera, y por mes) + creativo/video
import io, json, time, urllib.parse, urllib.request, sys, os
TOKEN = os.environ['META_TOKEN']  # SECRETO: antes leía secrets\\meta-marca3-token.txt
ACT = 'act_<ID_CUENTA>'
G = 'https://graph.facebook.com/v21.0/'
OUT = r'D:\apify\marca1\informe_panda7'

def get(path, params):
    q = urllib.parse.urlencode({**params, 'access_token': TOKEN})
    url = path if path.startswith('http') else G + path + '?' + q
    for i in range(6):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            body = e.read().decode('utf-8', 'replace')
            print('HTTP', e.code, body[:300], flush=True)
            if e.code in (400,) and 'limit' not in body.lower(): raise
            time.sleep(20 * (i + 1))
        except Exception as e:
            print('ERR', e, flush=True); time.sleep(10)
    raise SystemExit('fallo ' + path)

def todas(path, params):
    out = []; d = get(path, params)
    while True:
        out += d.get('data', [])
        nxt = d.get('paging', {}).get('next')
        if not nxt: break
        d = get(nxt, {})
    return out

campos = 'ad_id,ad_name,adset_id,adset_name,campaign_id,campaign_name,spend,impressions,clicks,actions,action_values,video_thruplay_watched_actions,video_p25_watched_actions'
modo = sys.argv[1] if len(sys.argv) > 1 else 'vida'
if modo == 'vida':
    rows = todas(ACT + '/insights', {'level': 'ad', 'date_preset': 'maximum', 'fields': campos, 'limit': 500})
    json.dump(rows, io.open(OUT + r'\_ins_vida.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('anuncios con datos:', len(rows))
elif modo == 'mes':
    rows = todas(ACT + '/insights', {'level': 'ad', 'date_preset': 'maximum', 'time_increment': 'monthly', 'fields': 'ad_id,spend,actions,action_values', 'limit': 500})
    json.dump(rows, io.open(OUT + r'\_ins_mes.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('filas mes:', len(rows))
elif modo == 'semana':
    rows = todas(ACT + '/insights', {'level': 'ad', 'date_preset': 'maximum', 'time_increment': 7, 'fields': 'ad_id,spend,actions,action_values', 'limit': 500})
    json.dump(rows, io.open(OUT + r'\_ins_semana.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('filas semana:', len(rows))
elif modo == 'ads':
    ads = todas(ACT + '/ads', {'fields': 'id,name,created_time,effective_status,creative{id,video_id,object_type,thumbnail_url,body,title,object_story_spec,asset_feed_spec,effective_object_story_id}', 'limit': 200})
    json.dump(ads, io.open(OUT + r'\_ads.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('ads:', len(ads))

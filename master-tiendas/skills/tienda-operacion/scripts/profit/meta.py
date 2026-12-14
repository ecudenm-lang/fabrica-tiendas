import io, json, time, urllib.parse, urllib.request, sys, os
sys.stdout.reconfigure(encoding='utf-8')
TOKEN = os.environ['META_TOKEN']  # SECRETO: antes leía secrets\\meta-marca3-token.txt
ACT = 'act_<ID_CUENTA>'; G = 'https://graph.facebook.com/v21.0/'
def get(path, params):
    url = path if path.startswith('http') else G + path + '?' + urllib.parse.urlencode({**params, 'access_token': TOKEN})
    for i in range(5):
        try:
            with urllib.request.urlopen(url, timeout=180) as r: return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            b = e.read().decode('utf-8','replace'); print('HTTP', e.code, b[:300])
            if 'limit' not in b.lower(): raise
            time.sleep(30*(i+1))
    raise SystemExit('fallo')
def todas(path, params):
    out=[]; d=get(path, params)
    while True:
        out += d.get('data', []); n = d.get('paging',{}).get('next')
        if not n: break
        d = get(n, {})
    return out
F='campaign_name,adset_name,ad_id,ad_name,spend,impressions,inline_link_clicks,actions,action_values'
if __name__=="__main__":
  ads = todas(ACT+'/insights', {'level':'ad','time_range':json.dumps({'since':'2026-10-05','until':'2026-10-19'}),'time_increment':1,'fields':F,'limit':500})
  json.dump(ads, io.open('meta_ads.json','w',encoding='utf-8'), ensure_ascii=False)
  print('ok', len(ads))

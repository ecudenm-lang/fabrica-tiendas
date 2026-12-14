import meta, json, io
ads = meta.todas(meta.ACT+'/insights', {'level':'ad','time_range':json.dumps({'since':'2026-05-20','until':'2026-10-23'}),'time_increment':7,
    'fields':'campaign_name,adset_name,ad_id,ad_name,spend,impressions,inline_link_clicks,frequency,actions,action_values','limit':500})
json.dump(ads, io.open('ads_sem.json','w',encoding='utf-8'), ensure_ascii=False); print('ads', len(ads))
pl = meta.todas(meta.ACT+'/insights', {'level':'account','time_range':json.dumps({'since':'2026-05-20','until':'2026-10-23'}),'time_increment':7,'breakdowns':'publisher_platform,platform_position',
    'fields':'spend,impressions,inline_link_clicks,actions','limit':500})
json.dump(pl, io.open('placements.json','w',encoding='utf-8'), ensure_ascii=False); print('pl', len(pl))

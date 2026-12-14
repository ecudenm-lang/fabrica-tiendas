import sys; sys.argv=['x','none']
exec(open('_inventario.py',encoding='utf-8').read().split("modo =")[0])
cs=json.load(io.open('_campaigns.json',encoding='utf-8'))
AJO={c['id'] for c in cs if c['created_time']>='2026-05-28'}
rows=[r for r in json.load(io.open('_ins_vida.json',encoding='utf-8')) if r['campaign_id'] in AJO]
ids=sorted({r['ad_id'] for r in rows})
print('anuncios ajo con datos',len(ids))
out={}
F='id,name,created_time,effective_status,creative{id,video_id,object_type,thumbnail_url,body,title,object_story_spec,asset_feed_spec,effective_object_story_id}'
for i in range(0,len(ids),50):
    d=get('',{'ids':','.join(ids[i:i+50]),'fields':F})
    out.update(d); print(i,flush=True)
json.dump(out,io.open('_ads_ajo.json','w',encoding='utf-8'),ensure_ascii=False)

import json, io, collections, sys
sys.stdout.reconfigure(encoding='utf-8')
A=json.load(io.open('placements.json',encoding='utf-8'))
def act(a,k):
    for x in a.get('actions') or []:
        if x['action_type']==k: return float(x['value'])
    return 0.
W=collections.defaultdict(lambda: collections.defaultdict(lambda:[0.,0.,0.,0.]))
for a in A:
    k=a['publisher_platform']+'/'+a['platform_position']
    if k.startswith('facebook/feed'): k='fb feed'
    elif k.startswith('instagram/instagram_stories') or 'story' in k: k='stories'
    elif 'reels' in k: k='reels'
    elif k.startswith('audience_network'): k='AudNet'
    elif k.startswith('instagram'): k='ig otro'
    else: k='fb otro'
    v=W[a['date_start'][5:]][k]; v[0]+=float(a['spend']); v[1]+=float(a.get('inline_link_clicks',0)); v[2]+=act(a,'landing_page_view'); v[3]+=act(a,'offsite_conversion.fb_pixel_purchase')
for w in sorted(W):
    t=sum(v[0] for v in W[w].values())
    print(w, ' '.join('%s %2.0f%%(LPV/clk %2.0f%%)'%(k,100*v[0]/t,100*v[2]/max(v[1],1)) for k,v in sorted(W[w].items(), key=lambda kv:-kv[1][0])[:5]))

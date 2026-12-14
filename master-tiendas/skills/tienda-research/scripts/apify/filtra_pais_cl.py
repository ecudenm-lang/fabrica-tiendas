# Filtra los resultados de busqueda (YouTube y TikTok) por señal CHILENA y escribe los inputs de comentarios.
import json, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
CL = re.compile(r'\b(chile|chileno|chilena|santiago|fonasa|isapre|\bges\b|pabell[oó]n|valpara[ií]so|concepci[oó]n|antofagasta|temuco|vi[ñn]a del mar|las condes|cl[ií]nica alemana|hospital del salvador|los andes|pasteur|matinal|mega\b|tvn|chilevisi[oó]n|chv|canal 13|t13|contigo en la ma[ñn]ana|mucho gusto|bienvenidos|redsalud|indisa|dávila|davila|u\.? de chile|uc\b|cruz verde|salcobrand|ahumada|\bpo\b|cachai|fome|al tiro|senama|adulto mayor)\b', re.I)
TEMA = re.compile(r'\b(catarata\w*|ojos?|vista|visi[oó]n|oftalm\w*|macul\w*|retin\w*|presbicia|glaucoma|lentes?|lute[ií]na|ocular|cieg[oa]s?|ceguera|cristalino|[oó]ptic\w*|borros[oa])\b', re.I)
NEG = re.compile(r'(iguaz|llanada|hotel|viaj|pensi[oó]n|\bpgu\b|parto|rodilla|cesante|pr[oó]tesis|licencia|salto del|desaparici|\bcaso\b|psic[oó]pata|diezmo|abus[oó]|misias)', re.I)
def tema(*txt):
    j=' '.join(t for t in txt if t)
    return bool(TEMA.search(j)) and not NEG.search(j)
def score(*txt):
    s=' '.join(t for t in txt if t)
    return len(set(m.lower() for m in CL.findall(s)))

# --- YouTube
try:
    y=json.load(open('raw/cl/yt-search-CL.json',encoding='utf-8'))+json.load(open('raw/cl/yt-search-CL2.json',encoding='utf-8'))
except FileNotFoundError: y=[]
vids=[]
for r in y:
    ch=r.get('channel') or {}
    chn=ch.get('name','') if isinstance(ch,dict) else str(ch)
    sc=score(r.get('title'),r.get('description'),chn,' '.join(r.get('keywords') or []))
    c=r.get('comments') or 0
    if isinstance(c,str): c=int(re.sub(r'\D','',c) or 0)
    if not tema(r.get('title'),r.get('description'),chn): sc=0
    vids.append((sc,c,r.get('title','')[:70],chn,r['url']))
vids.sort(key=lambda x:(-x[0],-x[1]))
print(f'YT: {len(y)} resultados, con señal CL: {sum(1 for v in vids if v[0]>0)}')
for v in vids[:40]: print(v[0],v[1],v[2],'|',v[3],'|',v[4])
sel=[v for v in vids if v[0]>0 and v[1]>=3]
sel=list({v[4]:v for v in sel}.values())
json.dump({"videoUrls":[v[4] for v in sel],"maxCommentsPerVideo":500,"proxyConfiguration":{"useApifyProxy":True}},open('config/inputs/youtube-comments-CL.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('-> youtube-comments-CL.json con',len(sel),'videos, comentarios sumados',sum(v[1] for v in sel))

# --- TikTok
try:
    t=json.load(open('raw/cl/tiktok-CL.json',encoding='utf-8'))
except FileNotFoundError: t=[]
tk=[]
for r in t:
    a=r.get('authorMeta') or {}
    reg=(a.get('region') or '')
    sc=score(r.get('text'),a.get('name'),a.get('nickName'),a.get('signature'),' '.join(h.get('name','') for h in (r.get('hashtags') or []) if isinstance(h,dict)))
    if reg.upper()=='CL': sc+=3
    if not tema(r.get('text'),a.get('name')): sc=0
    tk.append((sc,r.get('commentCount') or 0,reg,(r.get('text') or '')[:60],a.get('name'),r.get('webVideoUrl')))
tk.sort(key=lambda x:(-x[0],-x[1]))
print(f'\nTT: {len(t)} resultados, region CL: {sum(1 for v in tk if v[2].upper()=="CL")}, con señal: {sum(1 for v in tk if v[0]>0)}')
for v in tk[:40]: print(v[0],v[1],v[2],v[3],'|',v[4],'|',v[5])
sel=[v for v in tk if v[0]>0 and v[1]>=10 and v[5]]
sel=list({v[5]:v for v in sel}.values())
json.dump({"urls":[v[5] for v in sel],"shouldScrapeReplies":True,"maxItems":300},open('config/inputs/tiktok-comments-CL.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('-> tiktok-comments-CL.json con',len(sel),'videos, comentarios sumados',sum(v[1] for v in sel))

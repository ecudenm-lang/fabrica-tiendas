# -*- coding: utf-8 -*-
import json, os, re
RAW = os.path.join(os.path.dirname(__file__), '..', 'raw')
REP = os.path.join(os.path.dirname(__file__), '..', 'reports')
def load(f): return json.load(open(os.path.join(RAW,f), encoding='utf-8'))
def w(f, s): open(os.path.join(REP,f),'w',encoding='utf-8').write(s)

REL = ['garlic','blood pressure','hypertension','cholesterol','artery','arterial','allicin','sac','s-allyl','systolic','diastolic','circulation','cardio','heart','aged garlic','odourless','odorless','kyolic','nitric']  # MARCA: lexico del nicho

# ---------- META ADS GB ----------
ads = load('meta_ads_uk_garlic.json')
def adtext(s):
    if not s: return ''
    parts=[]
    b=s.get('body');
    if isinstance(b,dict) and b.get('text'): parts.append(b['text'])
    for k in ('title','linkDescription','caption','ctaText'):
        v=s.get(k)
        if v and str(v).strip(): parts.append(str(v).strip())
    for c in (s.get('cards') or []):
        cb=c.get('body');
        if isinstance(cb,dict) and cb.get('text'): parts.append(cb['text'])
        if c.get('title'): parts.append(str(c['title']))
    return '\n'.join(parts)
rows=[]; seen=set()
for a in ads:
    s=a.get('snapshot') or {}
    txt=adtext(s).strip()
    if not txt: continue
    low=txt.lower()
    if not any(t in low for t in REL): continue
    key=re.sub(r'\s+',' ',low)[:140]
    if key in seen: continue
    seen.add(key)
    # days running
    sd=a.get('startDate'); ed=a.get('endDate')
    days=''
    try:
        if sd: days=str(round((int(ed)-int(sd))/86400)) if ed else 'activo'
    except: days=''
    rows.append((a.get('pageName',''), a.get('startDateFormatted',''), a.get('endDateFormatted',''), a.get('isActive'), s.get('countryIsoCode',''), txt))
out=['META AD LIBRARY GB — nicho ajo/presion — %d ads relevantes (dedup) de %d totales\n'%(len(rows),len(ads))]
for page,sf,ef,act,cc,txt in rows:
    out.append('════ %s │ %s→%s │ active=%s │ %s'%(page,sf,ef,act,cc))
    out.append(txt[:1400].strip())
    out.append('')
w('_digest_ads_gb.txt','\n'.join(out))

# ---------- TIKTOK GB ----------
tk = load('tiktok_uk_garlic.json')
def views(x): return x.get('playCount') or 0
tk2=[x for x in tk if (x.get('text') or '').strip()]
tk2.sort(key=views, reverse=True)
out=['TIKTOK GB — ajo/presion — top %d por views (de %d)\n'%(min(80,len(tk2)),len(tk))]
for x in tk2[:80]:
    hts=' '.join('#'+h.get('name','') for h in (x.get('hashtags') or [])[:8])
    out.append('▶ %s views │ %s likes │ %s coment │ @%s'%(x.get('playCount'),x.get('diggCount'),x.get('commentCount'),(x.get('authorMeta') or {}).get('name','')))
    out.append((x.get('text') or '').strip()[:280])
    out.append(hts); out.append('')
w('_digest_tiktok_gb.txt','\n'.join(out))

# ---------- TRUSTPILOT ----------
def pagetext(x): return x.get('markdown') or x.get('text') or ''
tp = load('trustpilot_uk_garlic.json')
out=['TRUSTPILOT (crawl) — %d paginas\n'%len(tp)]
for x in tp:
    out.append('════ %s'%x.get('url',''))
    out.append(pagetext(x)[:4000].strip()); out.append('')
w('_digest_trustpilot.txt','\n'.join(out))

# ---------- FORUMS ----------
fo = load('forums_uk_garlic.json')
out=['HEALTHUNLOCKED (crawl) — %d paginas\n'%len(fo)]
for x in fo:
    out.append('════ %s'%x.get('url',''))
    out.append(pagetext(x)[:4000].strip()); out.append('')
w('_digest_forums.txt','\n'.join(out))

for f in ['_digest_ads_gb.txt','_digest_tiktok_gb.txt','_digest_trustpilot.txt','_digest_forums.txt']:
    p=os.path.join(REP,f); print(f, os.path.getsize(p),'bytes')

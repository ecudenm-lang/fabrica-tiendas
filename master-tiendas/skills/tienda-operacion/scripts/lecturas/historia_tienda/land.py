import json, io, collections, datetime as dt, sys, re
sys.stdout.reconfigure(encoding='utf-8')
P=[o for o in json.load(io.open('pedidos.json',encoding='utf-8')) if not o['cancelledAt'] and not o.get('test')]
def wk(o):
    d=dt.datetime.fromisoformat(o['createdAt'].replace('Z','+00:00'))-dt.timedelta(hours=6); return (d-dt.timedelta(days=d.weekday())).strftime('%m-%d')
def tipo(lp):
    p=re.sub(r'https?://[^/]+','',lp or '').split('?')[0].lower()
    if not p: return 'sin'
    if p.startswith('/pages/adv') or 'advertorial' in p or 'listicle' in p or p.startswith('/pages/lp'): return 'ADV'
    if p.startswith('/products'): return 'PDP'
    if p in ('/','') : return 'home'
    if 'checkout' in p or 'cart' in p: return 'chk'
    return 'otro'
S=collections.defaultdict(collections.Counter); F=collections.defaultdict(collections.Counter)
for o in P:
    if (o['shippingAddress'] or {}).get('countryCodeV2')!='MX': continue
    cj=o.get('customerJourneySummary') or {}
    S[wk(o)][tipo((cj.get('lastVisit') or {}).get('landingPage'))]+=1
    F[wk(o)][tipo((cj.get('firstVisit') or {}).get('landingPage'))]+=1
print('MX pedidos por landing de la ÚLTIMA visita (y de la primera)')
for w in sorted(S):
    n=sum(S[w].values()); print(w, n, ' '.join('%s %2.0f%%'%(k,100*v/n) for k,v in S[w].most_common()), '   | 1ª:', ' '.join('%s %2.0f%%'%(k,100*v/n) for k,v in F[w].most_common(3)))

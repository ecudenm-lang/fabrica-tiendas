import json, io, collections, sys
sys.stdout.reconfigure(encoding='utf-8')
P=[o for o in json.load(io.open('pedidos.json',encoding='utf-8')) if not o['cancelledAt']]
C=collections.Counter(); L=collections.Counter(); N=collections.Counter()
for o in P:
    if not ('2026-05-10'<=o['createdAt'][:10]<='2026-05-28'): continue
    lv=((o.get('customerJourneySummary') or {}).get('lastVisit') or {})
    u=lv.get('utmParameters') or {}
    C[(u.get('source'),(u.get('campaign') or '')[:40])]+=1
    L[(lv.get('landingPage') or '').split('?')[0].replace('https://ejemplo.com','')[:50]]+=1
    N[o['sourceName']]+=1
print(N.most_common(5)); print(C.most_common(15)); print(L.most_common(10))

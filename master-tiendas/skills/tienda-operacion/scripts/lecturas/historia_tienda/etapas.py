import json, io, collections, datetime as dt, sys
sys.stdout.reconfigure(encoding='utf-8')
R=json.load(io.open('meta_dia_pais.json',encoding='utf-8'))
P=[o for o in json.load(io.open('pedidos.json',encoding='utf-8')) if not o['cancelledAt'] and not o.get('test')]
E=[('1 buena (4 países)','2026-05-25','2026-08-02'),('2 caída','2026-08-03','2026-09-13'),('3 con 1+1','2026-09-14','2026-10-11'),('4 ahora','2026-10-12','2026-10-23')]
def act(a,k,c='actions'):
    for x in a.get(c) or []:
        if x['action_type']==k: return float(x['value'])
    return 0.
aj=lambda l: 'ajo' in l['title'].lower()
for paises in (['MX'],None):
  print('\n==', 'MX' if paises else 'TIENDA ENTERA')
  print('%-20s %5s %8s %6s %8s %6s %6s %6s %5s %5s %7s %6s'%('etapa','días','gasto/d','ped/d','venta/d','AOV','CPA','AOV-CPA','MER','bolsas','$/bolsa','LPV/clk'))
  for n,a,b in E:
    d=(dt.date.fromisoformat(b)-dt.date.fromisoformat(a)).days+1
    sp=sum(float(x['spend']) for x in R if a<=x['date_start']<=b and (not paises or x['country'] in paises))
    clk=sum(float(x.get('inline_link_clicks',0)) for x in R if a<=x['date_start']<=b and (not paises or x['country'] in paises))
    lpv=sum(act(x,'landing_page_view') for x in R if a<=x['date_start']<=b and (not paises or x['country'] in paises))
    L=[o for o in P if a<=(dt.datetime.fromisoformat(o['createdAt'].replace('Z','+00:00'))-dt.timedelta(hours=6)).date().isoformat()<=b and (not paises or (o['shippingAddress'] or {}).get('countryCodeV2') in paises)]
    v=sum(float(o['totalPriceSet']['shopMoney']['amount']) for o in L); n_=len(L)
    bol=sum(l['quantity'] for o in L for l in o['lineItems']['nodes'] if aj(l))
    print('%-20s %5d %8.0f %6.1f %8.0f %6.1f %6.1f %6.1f %5.2f %5.2f %7.1f %5.0f%%'%(n,d,sp/d,n_/d,v/d,v/n_,sp/n_,v/n_-sp/n_,v/sp,bol/n_,v/bol,100*lpv/clk))

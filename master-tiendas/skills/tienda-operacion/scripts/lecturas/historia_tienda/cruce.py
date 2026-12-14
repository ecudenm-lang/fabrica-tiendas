import json, io, collections, datetime as dt, sys
sys.stdout.reconfigure(encoding='utf-8')
R=json.load(io.open('meta_dia_pais.json',encoding='utf-8'))
P=[o for o in json.load(io.open('pedidos.json',encoding='utf-8')) if not o['cancelledAt'] and not o.get('test')]
def wk(d): d=dt.date.fromisoformat(d); return (d-dt.timedelta(days=d.weekday())).isoformat()
def act(a,k,c='actions'):
    for x in a.get(c) or []:
        if x['action_type']==k: return float(x['value'])
    return 0.
M=collections.defaultdict(lambda: collections.defaultdict(float))
for a in R:
    k=(wk(a['date_start']), a['country'] if a['country'] in ('MX','US','ES','CL') else 'otro')
    m=M[k]; m['sp']+=float(a['spend']); m['imp']+=float(a['impressions']); m['clk']+=float(a.get('inline_link_clicks',0))
    m['lpv']+=act(a,'landing_page_view'); m['atc']+=act(a,'offsite_conversion.fb_pixel_add_to_cart'); m['ic']+=act(a,'offsite_conversion.fb_pixel_initiate_checkout'); m['pu']+=act(a,'offsite_conversion.fb_pixel_purchase')
SH=collections.defaultdict(lambda:[0,0.])
for o in P:
    d=(dt.datetime.fromisoformat(o['createdAt'].replace('Z','+00:00'))-dt.timedelta(hours=6)).date().isoformat()
    c=(o['shippingAddress'] or {}).get('countryCodeV2'); c=c if c in ('MX','US','ES','CL') else 'otro'
    SH[(wk(d),c)][0]+=1; SH[(wk(d),c)][1]+=float(o['totalPriceSet']['shopMoney']['amount'])
paises=sys.argv[1:] or ['MX']
semanas=sorted({k[0] for k in M}|{k[0] for k in SH})
print('semana     gasto   CPM   CTR  CPC  LPV/clk ATC/LPV IC/ATC  px-compras | Shopify ped  venta   MER  CPA-real  AOV')
for s in semanas:
    m=collections.defaultdict(float)
    for c in paises:
        for kk,v in M[(s,c)].items(): m[kk]+=v
    ped=sum(SH[(s,c)][0] for c in paises); ven=sum(SH[(s,c)][1] for c in paises)
    if not m['sp'] and not ped: continue
    sp=m['sp']
    print('%s %7.0f %5.1f %4.2f%% %4.2f %5.0f%% %6.1f%% %5.0f%% %6.0f | %5d %7.0f %5.2f %7s %5.1f'%(s,sp,1000*sp/max(m['imp'],1),100*m['clk']/max(m['imp'],1),sp/max(m['clk'],1),100*m['lpv']/max(m['clk'],1),100*m['atc']/max(m['lpv'],1),100*m['ic']/max(m['atc'],1),m['pu'],ped,ven,ven/sp if sp else 0,('%.1f'%(sp/ped)) if ped else '-',ven/max(ped,1)))

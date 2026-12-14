"""Profit Marca1 MX por día (día de Chile = el de Meta): ventas netas − IVA (si va incluido) − COGS por frascos − comisiones
Shopify Payments − gasto Meta. COGS de la tabla que bajó el usuario el 24-oct (USD por pack, México)."""
from q import *
import _vs, meta, collections, datetime as dt, sys

COGS = {1: 6.70, 2: 9.60, 3: 12.80, 4: 15.80, 5: 19.20, 6: 22.40, 7: 26.20, 8: 29.20}
def cogs(n):
    if n <= 0: return 0.0
    if n <= 8: return COGS[n]
    return COGS[8] + cogs(n - 8)
DESDE = sys.argv[1] if len(sys.argv) > 1 else '2026-10-01'
CL = dt.timezone(dt.timedelta(hours=-3))

out, cur = [], None
while True:
    after = ', after:"%s"' % cur if cur else ''
    r = _vs.gql(sh, t, '''{ orders(first:100%s, sortKey:CREATED_AT, query:"created_at:>=%sT03:00:00Z") { pageInfo{hasNextPage endCursor}
      nodes { id name createdAt cancelledAt test taxesIncluded paymentGatewayNames
        currentTotalPriceSet{shopMoney{amount currencyCode}} currentTotalTaxSet{shopMoney{amount}}
        lineItems(first:20){ nodes { title currentQuantity requiresShipping } } } } }''' % (after, DESDE))
    d = r['data']['orders']; out += d['nodes']
    if not d['pageInfo']['hasNextPage']: break
    cur = d['pageInfo']['endCursor']

titulos = collections.Counter()
for o in out:
    for li in o['lineItems']['nodes']:
        titulos[(li['title'], li['requiresShipping'])] += li['currentQuantity']
print('productos vendidos (título, físico) → unidades:')
for k, v in titulos.most_common(): print('  ', k, v)

# comisiones reales de Shopify Payments por pedido
fee = collections.defaultdict(float); cur = None; nfee = 0
while True:
    after = ', after:"%s"' % cur if cur else ''
    r = _vs.gql(sh, t, '''{ shopifyPaymentsAccount { balanceTransactions(first:100%s, query:"processed_at:>=%s") { pageInfo{hasNextPage endCursor}
      nodes { type fee{amount} associatedOrder{ id } } } } }''' % (after, DESDE))
    if r.get('errors') or not (r.get('data') or {}).get('shopifyPaymentsAccount'):
        print('sin comisiones de Payments:', str(r)[:300]); break
    d = r['data']['shopifyPaymentsAccount']['balanceTransactions']
    for n in d['nodes']:
        if n.get('associatedOrder'): fee[n['associatedOrder']['id']] += float(n['fee']['amount']); nfee += 1
    if not d['pageInfo']['hasNextPage']: break
    cur = d['pageInfo']['endCursor']
print('transacciones con comisión:', nfee)

dia = collections.defaultdict(lambda: collections.Counter())
for o in out:
    if o['test'] or o['cancelledAt']: continue
    tot = float(o['currentTotalPriceSet']['shopMoney']['amount'])
    if tot <= 0: continue
    iva = float(o['currentTotalTaxSet']['shopMoney']['amount']) if o['taxesIncluded'] else 0.0
    fr = sum(li['currentQuantity'] for li in o['lineItems']['nodes'] if li['title'].lower().startswith(('extracto de ajo', 'pack')))
    k = dt.datetime.fromisoformat(o['createdAt'].replace('Z', '+00:00')).astimezone(CL).strftime('%Y-%m-%d')
    c = dia[k]; c['pedidos'] += 1; c['ventas'] += tot; c['iva'] += iva; c['frascos'] += fr; c['cogs'] += cogs(fr); c['fee'] += fee.get(o['id'], 0.0)

gasto = {}
for r in meta.todas(meta.ACT + '/insights', {'level': 'account', 'time_increment': 1, 'fields': 'spend,account_currency',
                                             'time_range': json.dumps({'since': DESDE, 'until': time.strftime('%Y-%m-%d')})}):
    gasto[r['date_start']] = float(r['spend'])

print('\n%-10s %4s %4s %9s %7s %8s %7s %8s %9s %6s' % ('día', 'ped', 'fras', 'ventas', 'IVA', 'COGS', 'comis', 'Meta', 'PROFIT', 'ROAS'))
T = collections.Counter()
for k in sorted(set(dia) | set(gasto)):
    c = dia[k]; g = gasto.get(k, 0.0)
    p = c['ventas'] - c['iva'] - c['cogs'] - c['fee'] - g
    T.update(c); T['meta'] += g; T['profit'] += p
    print('%-10s %4d %4d %9.2f %7.2f %8.2f %7.2f %8.2f %9.2f %6.2f' % (k, c['pedidos'], c['frascos'], c['ventas'], c['iva'], c['cogs'], c['fee'], g, p, c['ventas'] / g if g else 0))
print('%-10s %4d %4d %9.2f %7.2f %8.2f %7.2f %8.2f %9.2f %6.2f' % ('TOTAL', T['pedidos'], T['frascos'], T['ventas'], T['iva'], T['cogs'], T['fee'], T['meta'], T['profit'], T['ventas'] / T['meta'] if T['meta'] else 0))
neto = T['ventas'] - T['iva'] - T['cogs'] - T['fee']
print('margen antes de ads por pedido $%.2f · ROAS de equilibrio %.2f · ticket $%.2f · frascos/pedido %.2f' % (
    neto / max(T['pedidos'], 1), T['ventas'] / neto if neto else 0, T['ventas'] / max(T['pedidos'], 1), T['frascos'] / max(T['pedidos'], 1)))

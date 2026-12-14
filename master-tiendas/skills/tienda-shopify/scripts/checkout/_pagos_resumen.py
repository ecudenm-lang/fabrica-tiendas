# -*- coding: utf-8 -*-
import json, io, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
P = json.load(io.open('_pedidos_pagos.json', encoding='utf-8'))
def metodo(o):
    tx = [t for t in o['transactions'] if t['kind'] in ('SALE', 'AUTHORIZATION', 'CAPTURE') and t['status'] == 'SUCCESS']
    if not tx: return None
    t = tx[0]; g = (t['gateway'] or '').lower(); pd = t.get('paymentDetails') or {}
    w = (pd.get('wallet') or ''); co = (pd.get('company') or '')
    tn = pd.get('__typename') or ''
    if 'paypal' in g or tn == 'PaypalWalletPaymentDetails': return 'PayPal'
    if tn == 'ShopPayInstallmentsPaymentDetails': return 'Shop Pay a plazos'
    if w == 'SHOPIFY_PAY' or g == 'shop_pay': return 'Shop Pay'
    if w == 'APPLE_PAY': return 'Apple Pay'
    if w in ('GOOGLE_PAY', 'ANDROID_PAY'): return 'Google Pay'
    if g == 'shopify_payments': return 'Tarjeta ' + (co or '¿?')
    return g or '¿?'
validos = [o for o in P if not o['test'] and not o['cancelledAt'] and o['displayFinancialStatus'] in ('PAID', 'PARTIALLY_REFUNDED', 'REFUNDED', 'PARTIALLY_PAID', 'AUTHORIZED')]
sin = [o for o in validos if metodo(o) is None]
print('pedidos', len(P), '| válidos', len(validos), '| sin transacción OK', len(sin), collections.Counter(o['displayFinancialStatus'] for o in P).most_common())
def tabla(lst, titulo):
    c = collections.Counter(metodo(o) for o in lst if metodo(o)); n = sum(c.values())
    print('\n##', titulo, '·', n, 'pedidos')
    for k, v in c.most_common(): print('  %-22s %5d  %5.1f %%' % (k, v, 100 * v / n))
tabla(validos, 'TODO (05-may → 11-nov)')
mes = collections.defaultdict(list)
for o in validos: mes[o['createdAt'][:7]].append(o)
cols = ['Shop Pay', 'Tarjeta Visa', 'Tarjeta Mastercard', 'Tarjeta American Express', 'PayPal', 'Google Pay', 'Apple Pay']
print('\nmes      n     ' + '  '.join('%-8s' % k.replace('Tarjeta ', '')[:8] for k in cols) + '  otros')
for m in sorted(mes):
    c = collections.Counter(metodo(o) for o in mes[m] if metodo(o)); n = sum(c.values())
    otros = n - sum(c[k] for k in cols)
    print('%s  %4d  ' % (m, n) + '  '.join('%6.1f%% ' % (100 * c[k] / n) for k in cols) + ' %5.1f%%' % (100 * otros / n))
print('\notros detalle:', collections.Counter(metodo(o) for o in validos if metodo(o) not in cols).most_common(10))

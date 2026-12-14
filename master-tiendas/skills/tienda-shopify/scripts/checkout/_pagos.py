# -*- coding: utf-8 -*-
"""Métodos de pago de Marca1 desde el primer pedido: gateway + marca de tarjeta + wallet (Shop Pay, Apple/Google Pay)."""
import sys, json, urllib.request, collections, io, time
sys.path.insert(0, '.'); sys.stdout.reconfigure(encoding='utf-8')
import _vt as V
Q = '''query($c:String){ orders(first:250, after:$c, sortKey:CREATED_AT) { pageInfo{hasNextPage endCursor}
 nodes { name createdAt cancelledAt displayFinancialStatus test paymentGatewayNames
  totalPriceSet{ presentmentMoney{amount currencyCode} }
  transactions(first:10){ kind status gateway paymentIcon{altText} paymentDetails{ __typename ... on CardPaymentDetails{ company wallet } } } } } }'''
def gql(v):
    for i in range(5):
        try:
            r = urllib.request.Request('https://%s/admin/api/%s/graphql.json' % (V.SHOP, V.API), data=json.dumps({'query': Q, 'variables': v}).encode(),
                                       headers={'X-Shopify-Access-Token': V.TOK, 'Content-Type': 'application/json'})
            d = json.loads(urllib.request.urlopen(r, timeout=90).read())
            if 'errors' in d: print(d['errors']); time.sleep(5); continue
            return d['data']['orders']
        except Exception as e: print('reintento', e); time.sleep(5)
    raise SystemExit('falló')
todos, c = [], None
while True:
    o = gql({'c': c}); todos += o['nodes']
    if not o['pageInfo']['hasNextPage']: break
    c = o['pageInfo']['endCursor']
io.open('_pedidos_pagos.json', 'w', encoding='utf-8').write(json.dumps(todos, ensure_ascii=False))
print(len(todos), 'pedidos', todos[0]['createdAt'][:10], '→', todos[-1]['createdAt'][:10])

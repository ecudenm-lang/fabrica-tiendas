# -*- coding: utf-8 -*-
import json, io, os, urllib.request, urllib.parse, urllib.error
CREDS = os.path.expanduser('~/shopify_data/marca2_ar/creds.json')
API = '2025-01'
TEMA = 123456789012
def token():
    c = json.load(io.open(CREDS, encoding='utf-8'))
    d = urllib.parse.urlencode({'client_id': c['client_id'], 'client_secret': c['client_secret'], 'grant_type': 'client_credentials'}).encode()
    r = urllib.request.urlopen(urllib.request.Request('https://%s/admin/oauth/access_token' % c['shop'], data=d), timeout=30)
    return c['shop'], json.loads(r.read())['access_token']
def gql(shop, tok, q, v=None):
    req = urllib.request.Request('https://%s/admin/api/%s/graphql.json' % (shop, API), data=json.dumps({'query': q, 'variables': v or {}}).encode('utf-8'), headers={'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=60).read())
def rest(shop, tok, path, data=None, method=None):
    req = urllib.request.Request('https://%s/admin/api/%s/%s' % (shop, API, path), data=json.dumps(data).encode('utf-8') if data is not None else None, method=method or ('POST' if data is not None else 'GET'), headers={'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=90).read() or b'{}')
    except urllib.error.HTTPError as e:
        raise SystemExit('HTTP %s %s\n%s' % (e.code, path, e.read().decode('utf-8', 'replace')[:2000]))
def asset(shop, tok, key, valor=None, tema=TEMA):
    if valor is None:
        return rest(shop, tok, 'themes/%s/assets.json?asset[key]=%s' % (tema, urllib.parse.quote(key)))['asset'].get('value')
    return rest(shop, tok, 'themes/%s/assets.json' % tema, {'asset': {'key': key, 'value': valor}}, 'PUT')

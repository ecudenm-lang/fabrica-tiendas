# -*- coding: utf-8 -*-
"""Helper Shopify Marca1 (client_credentials): token, temas, assets."""
import io, json, os, urllib.parse, urllib.request
C = json.load(io.open(os.path.expanduser('~/shopify_data/marca1/creds.json'), encoding='utf-8'))
SHOP = C['shop']; API = C.get('api_version') or '2025-07'

def token():
    d = urllib.parse.urlencode({'client_id': C['client_id'], 'client_secret': C['client_secret'], 'grant_type': 'client_credentials'}).encode()
    return json.loads(urllib.request.urlopen(urllib.request.Request('https://%s/admin/oauth/access_token' % SHOP, data=d), timeout=30).read())['access_token']

TOK = token()

def get(path):
    r = urllib.request.Request('https://%s/admin/api/%s/%s' % (SHOP, API, path), headers={'X-Shopify-Access-Token': TOK})
    return json.loads(urllib.request.urlopen(r, timeout=90).read())

def asset(tema, key, valor=None):
    base = 'https://%s/admin/api/%s/themes/%s/assets.json' % (SHOP, API, tema)
    if valor is None:
        return get('themes/%s/assets.json?asset[key]=%s' % (tema, urllib.parse.quote(key)))['asset']['value']
    r = urllib.request.Request(base, data=json.dumps({'asset': {'key': key, 'value': valor}}).encode('utf-8'), method='PUT',
                               headers={'X-Shopify-Access-Token': TOK, 'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(r, timeout=120).read())

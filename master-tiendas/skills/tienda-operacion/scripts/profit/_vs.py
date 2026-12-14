# -*- coding: utf-8 -*-
"""Helper Shopify de Marca1 World (client_credentials, ~/shopify_data/marca1/creds.json)."""
import json, io, os, sys, urllib.request, urllib.parse, urllib.error
sys.path.insert(0, r'D:\apify\marca2\argentina\scripts')
import _ar
CREDS = os.path.expanduser('~/shopify_data/marca1/creds.json')
TEMA = 123456789012


def token():
    c = json.load(io.open(CREDS, encoding='utf-8'))
    d = urllib.parse.urlencode({'client_id': c['client_id'], 'client_secret': c['client_secret'], 'grant_type': 'client_credentials'}).encode()
    r = urllib.request.urlopen(urllib.request.Request('https://%s/admin/oauth/access_token' % c['shop'], data=d), timeout=30)
    return c['shop'], json.loads(r.read())['access_token']


gql, rest = _ar.gql, _ar.rest


def asset(shop, tok, key, valor=None, tema=TEMA):
    return _ar.asset(shop, tok, key, valor, tema)

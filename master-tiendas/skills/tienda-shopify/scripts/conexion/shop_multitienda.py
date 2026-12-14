# -*- coding: utf-8 -*-
"""Acceso Shopify por client_credentials (metodo vigente)."""
import json, os, urllib.request, urllib.parse, time

CREDS = {
    'bz': r'C:\Users\<usuario>\shopify_data\creds.json',
    'vt': r'C:\Users\<usuario>\shopify_data\marca1\creds.json',
}
_cache = {}


def creds(store):
    return json.load(open(CREDS[store], encoding='utf-8-sig'))


def token(store):
    if store in _cache and _cache[store][1] > time.time():
        return _cache[store][0]
    c = creds(store)
    data = urllib.parse.urlencode({
        'grant_type': 'client_credentials',
        'client_id': c['client_id'],
        'client_secret': c['client_secret'],
    }).encode()
    r = urllib.request.Request('https://%s/admin/oauth/access_token' % c['shop'], data=data)
    tok = json.load(urllib.request.urlopen(r, timeout=40))['access_token']
    _cache[store] = (tok, time.time() + 20 * 3600)
    return tok


def req(store, path, method='GET', body=None):
    c = creds(store)
    url = 'https://%s/admin/api/%s/%s' % (c['shop'], c.get('api_version', '2025-01'), path)
    data = None
    if body is not None:
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode('utf-8')
    r = urllib.request.Request(url, data=data, method=method)
    r.add_header('X-Shopify-Access-Token', token(store))
    r.add_header('Content-Type', 'application/json; charset=utf-8')
    try:
        resp = urllib.request.urlopen(r, timeout=90)
        return resp.status, json.loads(resp.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'ignore')


def pages(store):
    s, d = req(store, 'pages.json?limit=250&fields=id,title,handle,template_suffix,updated_at,published_at')
    return d.get('pages', []) if s == 200 else []


def page(store, pid):
    s, d = req(store, 'pages/%s.json' % pid)
    return d.get('page') if s == 200 else None


def themes(store):
    s, d = req(store, 'themes.json')
    return d.get('themes', []) if s == 200 else []


def asset(store, theme_id, key):
    s, d = req(store, 'themes/%s/assets.json?asset[key]=%s' % (theme_id, urllib.parse.quote(key)))
    return d.get('asset') if s == 200 else None


def asset_list(store, theme_id):
    s, d = req(store, 'themes/%s/assets.json' % theme_id)
    return d.get('assets', []) if s == 200 else []

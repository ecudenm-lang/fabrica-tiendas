# -*- coding: utf-8 -*-
"""Baja creativos + copies de un resultado guardado de TrendTrack search_ads."""
import json, io, os, sys, urllib.request

SRC = sys.argv[1]
DST = sys.argv[2]
os.makedirs(DST, exist_ok=True)

d = json.load(io.open(SRC, encoding='utf-8'))
out = io.open(os.path.join(DST, '_COPIES.md'), 'w', encoding='utf-8')
out.write(u'# Ads activos - TrendTrack, 29-ago-2026\n\n')

def baja(url, ruta):
    r = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    io.open(ruta, 'wb').write(urllib.request.urlopen(r, timeout=90).read())

for i, a in enumerate(d['data'], 1):
    ad, c, m, au = a['advertiser'], a['content'], a['metrics'], a['audience']
    slug = u'%02d_%s' % (i, u''.join(ch for ch in ad['name'] if ch.isalnum())[:22])
    out.write(u'## %s | %s\n' % (slug, ad['name']))
    out.write(u'- pagina FB %s | ads vivos %s | reach30d %s | likes %s\n' % (
        ad['facebookPageId'], ad.get('liveAdsCount'), ad.get('reach30d'), ad.get('facebookLikes')))
    out.write(u'- reach ad %s | spend est %s USD | dias %s | duplicados %s\n' % (
        m.get('reach'), m.get('estimatedSpend'), a.get('daysRunning'), m.get('duplicates')))
    out.write(u'- paises %s | main %s | edad %s-%s\n' % (
        u','.join(au.get('targetedCountries') or []), au.get('mainCountry'),
        au.get('ageMin'), au.get('ageMax')))
    out.write(u'- CTA %s -> %s\n' % (c.get('callToAction'), c.get('landingPageUrl')))
    out.write(u'- media %s\n\n' % a['media']['type'])
    out.write(u'### copy\n\n```\n%s\n```\n\n' % (c.get('body') or u''))
    if c.get('transcript'):
        out.write(u'### transcript\n\n```\n%s\n```\n\n' % c['transcript'])

    u_media = a['media'].get('mediaUrl') or a['media'].get('thumbnailUrl')
    if u_media:
        ext = '.mp4' if a['media']['type'] == 'video' else '.jpg'
        try:
            baja(u_media, os.path.join(DST, slug + ext))
            print('OK', slug + ext)
        except Exception as e:
            print('FALLO', slug, e)
    t = a['media'].get('thumbnailUrl')
    if t and a['media']['type'] == 'video':
        try:
            baja(t, os.path.join(DST, slug + '_thumb.jpg'))
        except Exception:
            pass

out.close()
print('listo ->', DST)

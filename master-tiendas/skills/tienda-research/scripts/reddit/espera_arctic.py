# -*- coding: utf-8 -*-
"""Espera a que el volcado de Arctic termine y deja el resumen medido.

Existe porque la vez anterior me quede ciego 18 minutos mirando la fecha de un
archivo: aqui el que avisa es el propio final del proceso, no yo preguntando.
"""
import io, json, os, subprocess, sys, time, collections
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
S = r'D:\apify\marca1\raw\voc_arctic.json'

def vivo():
    r = subprocess.run(['powershell','-NoProfile','-Command',
        "@(Get-CimInstance Win32_Process -Filter \"Name like '%python%'\" | "
        "Where-Object { $_.CommandLine -like '*voc_reddit_arctic*' }).Count"],
        capture_output=True, text=True)
    return (r.stdout.strip() or '0') != '0'

t0 = time.time(); ult = -1; quieto = 0
while True:
    time.sleep(60)
    try:                                  # puede pillarlo a medio escribir
        n = len(json.load(io.open(S, encoding='utf-8'))) if os.path.exists(S) else 0
    except (ValueError, OSError):
        continue
    quieto = quieto + 1 if n == ult else 0
    ult = n
    if not vivo():
        print('PROCESO TERMINADO tras %.0f min' % ((time.time()-t0)/60)); break
    if quieto >= 12:
        print('ATASCADO: %d textos sin moverse en 12 minutos' % n); break

d = json.load(io.open(S, encoding='utf-8'))
uk = [x for x in d if x['uk']]
print('textos totales: %d | con marcador UK: %d (%.0f%%)' % (len(d), len(uk), 100.0*len(uk)/max(1,len(d))))
for et, corpus in (('TODO', d), ('SOLO UK', uk)):
    c = collections.Counter(x['capa'] for x in corpus)
    print('\n%s (%d)' % (et, len(corpus)))
    for k, v in c.most_common():
        print('   %-14s %6d  %5.1f%%' % (k, v, 100.0*v/max(1,len(corpus))))
print('\npor subreddit:', dict(collections.Counter(x['sub'] for x in d).most_common()))
print('posts vs comentarios:', dict(collections.Counter(x['tipo'] for x in d)))

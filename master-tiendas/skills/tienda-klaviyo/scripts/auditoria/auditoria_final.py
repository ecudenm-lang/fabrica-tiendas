# -*- coding: utf-8 -*-
"""FASE 4b · auditoria final sobre lo que REALMENTE esta sirviendo.

Ojo con esto, que es la trampa que casi me cuela un falso negativo: al crear un flow,
Klaviyo **copia** las plantillas y les da ids nuevos. Asi que auditar las 22 que yo cree no
sirve de nada: hay que auditar **las copias que cuelgan de los flows**, que son las que
salen en los correos.
"""
import io
import os
import json
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
K = os.environ['KLAVIYO_API_KEY']  # SECRETO: antes se leía de D:/CarpetaAnterior/tools/klaviyo_key.txt
REV = '2025-07-15'
# MARCA: flows VIEJOS que deben quedar en draft (klaviyo.flows de la marca anterior)
CANELA = {'KLV016': 'Welcome', 'KLV046': 'Cart', 'KLV002': 'Browse',
          'KLV068': 'PostPurchase', 'KLV063': 'Winback'}
# MARCA: klaviyo.flows (los nuevos)
AJO = json.load(io.open('D:/CarpetaAnterior/KLAVIYO_AJO/mapa_flows.json', encoding='utf-8'))

# MARCA: lista de prohibidos de la marca vieja (ver transforma_vp.PROHIBIDO)
PROHIBIDO = ['MCT', 'cinnamon', 'Cinnamon', 'Ceylon', 'cassia', 'cinnamaldehyde',
             'blood sugar', 'mmHg', 'marca2', 'marca1', 'marca2-chile',
             '/pages/contacto', 'comdiscount', 'htthttps',
             '#8B4513', '#D89768', '#9F3F3F', '#16342C',
             '4.8 out of 5', '12.400', 'on packs of two']


def api(ruta):
    p = subprocess.run(['curl', '-sSg', 'https://a.klaviyo.com/api' + ruta,
                        '-H', 'Authorization: Klaviyo-API-Key %s' % K,
                        '-H', 'revision: %s' % REV],
                       capture_output=True, text=True, encoding='utf-8')
    try:
        return json.loads(p.stdout)
    except Exception:
        return {}


print('1 · LOS 5 DE CANELA, tienen que estar en draft')
ok_canela = True
for fid, n in CANELA.items():
    st = ((api('/flows/%s' % fid).get('data') or {}).get('attributes') or {}).get('status')
    ok = st == 'draft'
    ok_canela = ok_canela and ok
    print('   %-14s %-8s %s' % (n, st, 'OK' if ok else '<-- SIGUE VIVO'))

print('')
print('2 · LOS 5 DEL AJO, tienen que estar en live')
ok_ajo = True
copias = []
for nombre, fid in AJO.items():
    d = api('/flows/%s?additional-fields%%5Bflow%%5D=definition' % fid)
    at = (d.get('data') or {}).get('attributes') or {}
    st = at.get('status')
    defin = at.get('definition') or {}
    mails = [a for a in defin.get('actions', []) if a.get('type') == 'send-email']
    for i, a in enumerate(mails, 1):
        t = ((a.get('data') or {}).get('message') or {}).get('template_id')
        if t:
            copias.append(('%s-E%d' % (nombre.split()[0].upper(), i), t))
    ok = st == 'live'
    ok_ajo = ok_ajo and ok
    print('   %-34s %-6s %d correos  %s'
          % (nombre[:34], st, len(mails), 'OK' if ok else '<-- NO ESTA VIVO'))

print('')
print('3 · LAS %d PLANTILLAS QUE SIRVEN (las copias del flow)' % len(copias))
sucias = []
tot_enuk = 0
for etq, tid in copias:
    d = api('/templates/%s' % tid)
    a = (d.get('data') or {}).get('attributes') or {}
    h = a.get('html') or ''
    if not h:
        sucias.append((etq, tid, ['no se pudo leer']))
        continue
    f = [p for p in PROHIBIDO if p in h]
    sin = [u for u in re.findall(r'href="(https://ejemplo.com\.com[^"]*)"', h)
           if '/en-uk/' not in u]
    if sin:
        f.append('%d enlaces sin /en-uk/' % len(sin))
    tot_enuk += len(re.findall(r'href="https://ejemplo.com\.com/en-uk/', h))
    if f:
        sucias.append((etq, tid, f))

if sucias:
    print('   FALLOS:')
    for etq, tid, f in sucias:
        print('     %-18s %s  %s' % (etq, tid, '; '.join(f)))
else:
    print('   las %d limpias: cero terminos prohibidos, cero enlaces sin /en-uk/' % len(copias))
    print('   %d enlaces a /en-uk/ en total' % tot_enuk)

print('')
print('=' * 70)
if ok_canela and ok_ajo and not sucias:
    print('TERMINADO. Canela apagada, el ajo en vivo, las 22 plantillas limpias.')
else:
    print('REVISAR: %s%s%s' % ('canela sigue viva · ' if not ok_canela else '',
                               'el ajo no esta vivo · ' if not ok_ajo else '',
                               '%d plantillas sucias' % len(sucias) if sucias else ''))

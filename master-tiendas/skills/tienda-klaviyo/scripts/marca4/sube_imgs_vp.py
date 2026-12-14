# -*- coding: utf-8 -*-
"""Sube las 24 imagenes de Marca4 al CDN de Klaviyo y escribe el mapa viejo -> nuevo.
Cada id viejo (8 primeros caracteres del nombre en cloudfront, correos en ESPANOL de canela)
apunta a la URL nueva que hace SU MISMO PAPEL en el correo."""
import io
import json
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
K = os.environ['KLAVIYO_API_KEY']  # SECRETO: antes se leía de D:/CarpetaAnterior/tools/klaviyo_key.txt
DIR = 'D:/CarpetaAnterior/KLAVIYO_VP/finales'  # MARCA: tiendas/<slug>/klaviyo/finales

MAPA = {
    # cromo: los logos. Los cuatro eran Marca3 / Marca1
    '7af4a499': 'L1_logo_verde.png',          # logo cabecera (oscuro)
    '1ae51d6c': 'L2_logo_blanco_pie.png',     # pie, blanco sobre verde
    'af9f4d66': 'L2_logo_blanco_pie.png',     # idem (segundo id, misma pieza)
    'fabced42': 'L3_logo_blanco_b.png',       # era Marca1 blanco
    # solo tipografia
    '0750f9a5': 'A1_duda.jpg',
    'd875e9e1': 'A2_carrito.jpg',
    '448c924e': 'A6_vence_manana.jpg',
    '19e08985': 'A3_sigue_disponible.jpg',
    '05e914d9': 'A4_gracias.jpg',
    '41ffb8ec': 'A5_continuar_rutina.jpg',
    '5a8f143d': 'C4_cinco_cosas.jpg',
    'ae423b29': 'C6_faq.jpg',
    # marca, foto + tipo
    '1245c33d': 'B1_en_camino.jpg',
    '34ad7e73': 'B2_personas_como_tu.jpg',
    'ab01d0b6': 'B3_verte_de_nuevo.jpg',
    '0f758769': 'B4_vip.jpg',
    'eee96df2': 'B5_detalle.jpg',
    '72bebfa9': 'B6_mas_de_10000.jpg',
    'b6e8147c': 'B6_mas_de_10000.jpg',
    # producto y mensaje
    'ce266d02': 'C1_envio_gratis.jpg',
    '289fc270': 'C2_hero.jpg',
    '42db5399': 'C3_mas_eligen.jpg',
    'f5c45c40': 'C5_sigue_esperandote.jpg',
    'f222c7b9': 'C5_sigue_esperandote.jpg',
    'd6c2c4c6': 'C7_bienvenida_10.jpg',
    '94cb31d0': 'C8_carrito_cerrarse.jpg',
    'e844aa38': 'C9_90_dias.jpg',
}


def sube(ruta, nombre):
    p = subprocess.run([
        'curl', '-sSg', '-X', 'POST', 'https://a.klaviyo.com/api/images/',
        '-H', 'Authorization: Klaviyo-API-Key %s' % K, '-H', 'revision: 2025-07-15',
        '-F', 'file=@%s' % ruta, '-F', 'name=%s' % nombre, '-F', 'hidden=false',
    ], capture_output=True, text=True, encoding='utf-8')
    t = (p.stdout or '').strip()
    try:
        d = json.loads(t)
    except Exception:
        return None, t[:180]
    if 'errors' in d:
        return None, json.dumps(d['errors'])[:200]
    return d['data']['attributes'].get('image_url'), d['data']['id']


subidas = {}   # archivo -> url (cada archivo se sube UNA vez aunque sirva a dos ids)
nuevo = {}
fallos = []
for ident, arch in MAPA.items():
    ruta = os.path.join(DIR, arch)
    if not os.path.exists(ruta):
        fallos.append('%s: falta %s' % (ident, arch))
        continue
    if arch not in subidas:
        url, extra = sube(ruta, 'VP %s' % arch.rsplit('.', 1)[0])
        if not url:
            fallos.append('%s: %s' % (ident, extra))
            print('  %-9s ERROR %s' % (ident, extra))
            continue
        subidas[arch] = url
        print('  %-28s %4d KB -> %s' % (arch, os.path.getsize(ruta) // 1024, url.split('/')[-1]))
    nuevo[ident] = subidas[arch]

io.open('D:/CarpetaAnterior/KLAVIYO_VP/mapa_imgs.json', 'w', encoding='utf-8').write(
    json.dumps({'mapa': nuevo, 'papeles': MAPA}, ensure_ascii=False, indent=1))
print('')
print('ids mapeados %d de %d · archivos subidos %d' % (len(nuevo), len(MAPA), len(subidas)))
for f in fallos:
    print('  FALLO', f)

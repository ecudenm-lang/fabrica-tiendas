# -*- coding: utf-8 -*-
"""Bloque de pouch reforzado + runner concurrente de 8 slots. Compartido.

EL FALLO QUE ARREGLA
  En los formatos rayos-X, editorial y split el pouch salia con el DEGRADADO LAVADO:
  blanco-rosa el 85% y una franja granate minima abajo, cuando el real es blanco arriba
  y GRANATE PROFUNDO en la mitad inferior. Revisado en hoja de contactos: ~28 de 34.

  Causa: en esos tres scripts el pouch se describia de pasada ("reproduce its shape,
  colours and look faithfully") y vive dentro de una composicion ILUSTRADA, asi que el
  modelo lo dibuja al estilo de la ilustracion y lo armoniza con el fondo claro. Los
  tableros de pizarra salieron mejor porque ahi se decia "real photography, sharp".

  Variantes del mismo fallo vistas en la hoja: maqueta de etiqueta inventada con los
  callouts en lista vertical (RX_B1, RX_B2) y el logotipo cambiado por una "b" (RX_H5).

EL BLOQUE
  Dice la PROPORCION del degradado, prohibe aclararlo, prohibe reordenar la etiqueta y
  insiste en que es una fotografia insertada, no un dibujo al estilo de la pieza.

CONCURRENCIA
  El plan de Higgsfield admite 8 jobs simultaneos; pasarse devuelve rate_limit_reached.
  `mapea` mantiene la cola llena con 8 hilos.
"""
import json
import os
import subprocess
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HOME = os.path.expanduser('~')
HF = os.path.join(HOME, 'AppData', 'Roaming', 'npm', 'higgsfield.cmd')
# Recorte LIMPIO, solo el envase. La referencia anterior era la ficha de producto
# entera y el modelo se llevaba su banner al creativo: en ED_G5 la franja granate
# salio diciendo "FREE EXCLUSIVE E-BOOK WITH EVERY ORDER TODAY!", que ni lo pedi
# ni podemos decir ("TODAY" es urgencia falsa, prohibida en ajo).
POUCH_ID = '371ce2a9-17dc-4a4d-8cf4-ee99fece53ad'
SLOTS = 8

REF = (
 "The attached reference photo is the real Marca3 pouch. What matters most is that it "
 "is RECOGNISABLY THE SAME PRODUCT, so keep its LAYOUT exactly as the reference has it, "
 "in this order down the pouch: the serif Marca3 logotype at the top, then the product "
 "name across two lines, then a small dark pill containing the ageing claim, then garlic "
 "bulbs and golden softgels filling the lower half, then a row of four small badges, then "
 "a bottom band. Do NOT re-order any of that, do NOT turn the small callouts into a "
 "vertical list, do NOT replace the logotype with a single letter or a symbol, and do NOT "
 "invent a different label design. "
 "It is a stand-up pouch, white at the top shading into maroon over the lower half. The "
 "exact shade of maroon can vary a little, but the lower part must still clearly read as "
 "maroon rather than as pale pink or near-white, so that it looks like the same product as "
 "the reference. Render it as a photograph placed into the picture rather than redrawn in "
 "the style of the surrounding artwork. "
 "Take ONLY the pouch itself from the reference. Ignore anything else that may appear around it, and never copy any banner, promotional strip, badge, seal or benefit list into the picture. "
 "Show the pouch at a MODEST size, sitting inside the composition rather than being presented to camera: it should take up no more than about a fifth of the picture width and it must not be the largest element in the frame. Keep it small and faithful rather than large and re-designed. "
)


def _uno(job):
    """job = dict(prompt=..., dest=..., ratio=...). Devuelve (nombre, estado)."""
    nombre = os.path.basename(job['dest']).replace('.png', '')
    cmd = [HF, 'generate', 'create', 'nano_banana_2',
           '--prompt', job['prompt'], '--image', job.get('ref', POUCH_ID),
           '--aspect_ratio', job.get('ratio', '1:1'), '--resolution', job.get('res', '1k'),
           '--wait', '--wait-timeout', '12m', '--json']
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=900)
        js = json.loads(r.stdout[r.stdout.index('{'):r.stdout.rindex('}') + 1])
    except Exception as e:
        return nombre, 'FALLO %s' % str(e)[:40]
    if isinstance(js, list):
        js = js[0] if js else {}
    u = js.get('result_url')
    # el id de la referencia en la URL = nos devolvio la ENTRADA, no el resultado
    if not u or job.get('ref', POUCH_ID) in u:
        return nombre, 'SIN IMAGEN (%s)' % js.get('status')
    os.makedirs(os.path.dirname(job['dest']), exist_ok=True)
    urllib.request.urlretrieve(u, job['dest'])
    return nombre, 'ok %d KB' % (os.path.getsize(job['dest']) // 1024)


def mapea(jobs, slots=SLOTS):
    """Lanza los jobs manteniendo `slots` en vuelo. Imprime cada uno al acabar."""
    print('%d jobs · %d slots · %d cr' % (len(jobs), slots, 2 * len(jobs)), flush=True)
    ok = fal = 0
    with ThreadPoolExecutor(max_workers=slots) as pool:
        for nombre, estado in pool.map(_uno, jobs):
            print('  %-34s %s' % (nombre, estado), flush=True)
            if estado.startswith('ok'):
                ok += 1
            else:
                fal += 1
    print('')
    print('%d ok · %d fallos' % (ok, fal), flush=True)
    return ok, fal

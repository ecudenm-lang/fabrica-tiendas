# -*- coding: utf-8 -*-
"""25-oct (pedido del usuario): los BOFU ganadores con la oferta nueva de Kaching, COMPRA 1 + 1 GRATIS a $799 (antes $699).
Edición con nano-banana-2-1 en kie: la pieza original como referencia y SOLO cambian las cifras; todo lo demás igual.
$699 → $799 · $350 c/u → $400 c/u · café $1.350 vs $350 → vs $400, ahorro $1.000 → $950. A3 y B2 no dicen precio: se copian.
   python _799.py   → gen799/<pieza>.png"""
import os, shutil, sys
sys.path.insert(0, r'D:\videos\VT_CALCO_GOTA_MX')
sys.argv = [sys.argv[0], 'nada']
import _kf

AQUI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(AQUI, 'gen'); OUT = os.path.join(AQUI, 'gen799'); os.makedirs(OUT, exist_ok=True)
FIJO = (" Keep EVERYTHING else pixel-identical: same layout, same fonts and weights, same colors, same pouches with the exact "
        "same English labels, same photos, same buttons and same position and size of every text block. Change only the "
        "numbers listed; spell every other word exactly as in the original. Portrait 4:5.")
CAMBIOS = {
 'D1_350_cada_bolsa': "Change the big price '$350 C/U' to '$400 C/U' and, under '¡EL 1+1 TERMINA HOY!', change 'Compra 1, lleva 2 · $699' to 'Compra 1, lleva 2 · $799'.",
 'D3_menos_que_su_cafe': "Under '2 bolsas = 2 meses' change the big price '$350' to '$400' (keep 'AL MES · ENVÍO GRATIS'); in the dark red band change 'Se ahorra $1.000 al mes.' to 'Se ahorra $950 al mes.'; in the small footer change 'Compra 1, lleva 2 por $699' to 'Compra 1, lleva 2 por $799'. The coffee side stays '$45 al día x 30 días = $1.350'.",
 'E2_oh_no_pretexto': "Change the big price '$699' to '$799'. The crossed-out price '$1.398' stays exactly the same.",
 'F3_mala_noticia': "Change 'COMPRE 1 RECIBA 2 $699' to 'COMPRE 1 RECIBA 2 $799' (only the number changes).",
 'F4_tianguis_marchante': "On the yellow sign change the price '$699' to '$799' (same handwritten style).",
}
trab = {}
for pieza, txt in CAMBIOS.items():
    if os.path.exists(os.path.join(OUT, pieza + '.png')): continue   # resumible
    u = _kf.sube(os.path.join(SRC, pieza + '.png'))
    trab[pieza] = {'prompt': 'Follow this image specification exactly: edit the reference image. ' + txt + FIJO,
                   'aspect_ratio': '4:5', 'resolution': '2K', 'output_format': 'png', 'image_input': [u]}
_kf.corre(trab, OUT)
for pieza in ('A3_le_pedimos_perdon', 'B2_remate_bodega'):
    shutil.copy(os.path.join(SRC, pieza + '.png'), os.path.join(OUT, pieza + '.png'))
print('listo', sorted(os.listdir(OUT)))

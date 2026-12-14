# -*- coding: utf-8 -*-
"""05-nov: todas las copias (DLG ONE/RT/ZOMBIE y PANDA 5) arrancan el 06-nov 06:00 México: start_time en cada adset.
Imprime los adsets donde Meta no lo acepta (p. ej. porque ya entregaron)."""
import io, json, os, sys
sys.argv = [sys.argv[0], 'DLG_ONE']
import _copia_cuenta as C
START = '2026-11-06T06:00:00-0600'
ARCH = {'DLG_ONE': '_IDS_DLG_ONE.json', 'DLG_RT': '_IDS_DLG_RT.json', 'DLG_ZOMBIE': '_IDS_DLG_ZOMBIE.json', 'PANDA5': '_IDS_PANDA5.json'}
malos = {}
for tag, f in ARCH.items():
    h = C.lee(os.path.join(C.RAIZ, f)); ok = 0
    for a in h['adsets'].values():
        try:
            C.req(a, {'start_time': START}); ok += 1
        except RuntimeError as e:
            malos[a] = tag; print('  no aceptó', tag, a, str(e)[:300], flush=True)
    print(tag, ok, 'de', len(h['adsets']), 'con start_time', START, flush=True)
C.guarda(os.path.join(C.RAIZ, '_ARRANQUE_FALLIDOS.json'), malos)

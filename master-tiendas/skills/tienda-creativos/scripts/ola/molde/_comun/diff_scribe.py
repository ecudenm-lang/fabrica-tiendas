# -*- coding: utf-8 -*-
"""diff_scribe.py — qué palabras del guion de cada variante NO oye Scribe y qué oye de más (desde ola1/)."""
import difflib, io, json, os, re, sys, unicodedata
OLA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def n2(s): return re.sub(r'[^a-z0-9 ]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
for B, ver in [('B1_antiadherente', 'v2'), ('B2_cosas_negras', 'v1'), ('B3_cuenta_sartenes', 'v1'), ('B4_empleada', 'v1')]:
    for h in ('H1', 'H2', 'H3'):
        g = os.path.join(OLA, B, 'remotion', 'src', 'guion_%s.txt' % h)
        c = os.path.join(OLA, B, '_render', 'scribe_%s_%s.json' % (h, ver))
        if not (os.path.exists(g) and os.path.exists(c)): print(B, h, 'falta'); continue
        gu = n2(io.open(g, encoding='utf-8').read()).split()
        oi = n2(json.load(io.open(c, encoding='utf-8')).get('text', '')).split()
        print('==', B[:2], h)
        for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, gu, oi).get_opcodes():
            if op != 'equal':
                print('  %-7s guion[%s] -> oido[%s]' % (op, ' '.join(gu[a1:a2]), ' '.join(oi[b1:b2])))

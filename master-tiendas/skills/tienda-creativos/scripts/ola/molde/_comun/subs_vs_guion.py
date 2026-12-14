# -*- coding: utf-8 -*-
"""subs_vs_guion.py — compara el texto de los SUBTÍTULOS (palabras de cada beat en _base.json) con la línea del guion."""
import importlib.util, io, json, os, re, sys, unicodedata
OLA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def n2(s): return re.sub(r'[^a-z0-9 ]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()).split()
for B in sorted(d for d in os.listdir(OLA) if d[:1] == 'B' and os.path.isdir(os.path.join(OLA, d))):
    sp = importlib.util.spec_from_file_location('p' + B, os.path.join(OLA, B, 'plan.py')); p = importlib.util.module_from_spec(sp)
    sys.path.insert(0, os.path.join(OLA, '_comun')); cwd = os.getcwd(); os.chdir(os.path.join(OLA, B)); sp.loader.exec_module(p); os.chdir(cwd)
    base = json.load(io.open(os.path.join(OLA, B, 'remotion', 'src', '_base.json'), encoding='utf-8'))['beats']
    for t in p.TOMAS:
        b = base.get(t['id']); sub = ' '.join(w[0] for w in b['palabras']) if b else ''
        if n2(sub) != n2(t.get('linea', '')):
            print('%s %-4s guion: %s\n          subs : %s' % (B[:2], t['id'], t.get('linea', ''), sub))

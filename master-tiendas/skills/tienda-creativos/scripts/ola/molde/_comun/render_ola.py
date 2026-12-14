# -*- coding: utf-8 -*-
"""render_ola.py — los 12 videos de la Ola 1 EN SERIE (un render a la vez, concurrencia 1 por memoria).
Por batch: arma_sniper instala (si falta _base.json) → por gancho: variante → final.py → Scribe del final vs el guion de ESA
variante (final.py compara contra el plan entero, que trae los 3 ganchos). Resumible: salta los videos que ya están en Descargas.
Uso: python -u _comun/render_ola.py [B1 B2 …] [--version v2] [--todo]   (desde ola1/)"""
import difflib, io, json, os, re, subprocess, sys, unicodedata

OLA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = 'D:/FabricaTiendas/.claude/skills/fabrica-videos/scripts'
sys.path.insert(0, SK)
from comun import scribe  # noqa: E402

BATCH = [('B1_antiadherente', 'P13', {'H1': 'teardown', 'H2': 'medico', 'H3': 'tenedor'}),
         ('B2_cosas_negras', 'P02', {'H1': 'abuela', 'H2': 'pimienta', 'H3': 'escamas'}),
         ('B3_cuenta_sartenes', 'P05', {'H1': 'tickets', 'H2': 'garaje', 'H3': 'seis_sartenes'}),
         ('B4_empleada', 'P13', {'H1': 'robo', 'H2': 'quince_anos', 'H3': 'ricos'})]
args = sys.argv[1:]
VER = args[args.index('--version') + 1] if '--version' in args else 'v1'
EXTRA = ['--todo'] if '--todo' in args else []
solo = [a for a in args if a.startswith('B')]
DESC = os.path.join(os.path.expanduser('~'), 'Downloads')
env = dict(os.environ, FAB_CONC='1', PYTHONIOENCODING='utf-8')


def n2(s):
    return re.sub(r'[^a-z0-9 ]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())


res = []
for carpeta, cambio, hooks in BATCH:
    if solo and carpeta[:2] not in solo:
        continue
    d = os.path.join(OLA, carpeta)
    if not os.path.exists(os.path.join(d, 'remotion', 'src', '_base.json')):
        print('== instala', carpeta, flush=True)
        subprocess.run([sys.executable, '-u', os.path.join(OLA, '_comun', 'arma_sniper.py'), 'instala'], cwd=d, env=env, check=True)
    for h, nombre in hooks.items():
        out = 'MTC_%s_%s_%s_%s.mp4' % (carpeta[:2], h, nombre, VER)
        if os.path.exists(os.path.join(DESC, out)):
            print('ya está', out, flush=True); continue
        print('== %s %s' % (carpeta[:2], h), flush=True)
        subprocess.run([sys.executable, '-u', os.path.join(OLA, '_comun', 'arma_sniper.py'), 'variante', h], cwd=d, env=env, check=True)
        subprocess.run([sys.executable, '-u', os.path.join(SK, 'final.py'), '--nombre', out, '--cambio', cambio] + EXTRA, cwd=d, env=env, check=True)
        guion = io.open(os.path.join(d, 'remotion', 'src', 'guion_%s.txt' % h), encoding='utf-8').read()
        oido = scribe(os.path.join(DESC, out), cache=os.path.join(d, '_render', 'scribe_%s_%s.json' % (h, VER)), idioma='es').get('text', '')
        pct = 100 * difflib.SequenceMatcher(None, n2(oido).split(), n2(guion).split()).ratio()
        dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                                             os.path.join(DESC, out)]).strip())
        res.append({'video': out, 'dur': round(dur, 1), 'scribe_pct': round(pct, 1)})
        print('VERIFICA %s · %.1f s · Scribe %.1f %% del guion de la variante' % (out, dur, pct), flush=True)
        io.open(os.path.join(OLA, '_render_ola.json'), 'a', encoding='utf-8').write(json.dumps(res[-1], ensure_ascii=False) + '\n')
print('FIN', len(res), 'videos', flush=True)

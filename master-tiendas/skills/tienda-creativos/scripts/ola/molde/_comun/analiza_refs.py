# -*- coding: utf-8 -*-
"""Desarma las referencias de la ola (ola.json «refs»: [id, batch, rol]), EN SERIE (un proceso pesado a la vez).
Igual que analiza_ref.py de la fábrica pero SIN Scribe: la transcripción sale del research (<tienda>/<ola.json «research»>/
medios.json, videos en media_raw/<id>.mp4). Si hace falta Scribe, se corre analiza_ref.py encima y agrega ref.scribe.json.
Salida por referencia en <ola>/refs/<id>/ref/: ref.mp4, _cortes.json, Pnn.jpg, _hojas/hoja_NN.jpg, _transcripcion.txt
Uso (desde la ola): python -u _comun/analiza_refs.py"""
import io, json, os, re, shutil, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _rutas import OLA, TIENDA, CONF, FUENTE  # noqa: E402
AQUI = OLA                                                 # refs/ va en la carpeta de la ola
V2 = os.path.join(TIENDA, CONF.get('research', 'research/ads/v2'))
RAW = os.path.join(V2, 'media_raw')
UMBRAL = '0.28'
REFS = [tuple(r) for r in CONF['refs']]                     # (id, batch, rol)
_mj = os.path.join(V2, 'medios.json')
med = {m['id']: m for m in json.load(io.open(_mj, encoding='utf-8'))} if os.path.exists(_mj) else {}
FT = os.path.relpath(FUENTE, AQUI).replace('\', '/')      # drawtext corre con cwd=AQUI: ruta relativa sin «C:»


def ff(*a):
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-threads', '2'] + list(a), check=False, cwd=AQUI)


def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).strip())


resumen = []
for rid, b, rol in REFS:
    R = os.path.join(AQUI, 'refs', rid, 'ref')
    H = os.path.join(R, '_hojas'); F = os.path.join(R, '_fr')
    os.makedirs(H, exist_ok=True); os.makedirs(F, exist_ok=True)
    REF = os.path.join(R, 'ref.mp4')
    if not os.path.exists(REF):
        shutil.copy(os.path.join(RAW, rid + '.mp4'), REF)
    m = med.get(rid, {})
    io.open(os.path.join(R, '_transcripcion.txt'), 'w', encoding='utf-8').write(
        'batch %s · %s\nmarca %s · pais %s · idioma %s · formato %s\nangulo %s · gancho: %s\n\nTRANSCRIPCION (%s):\n%s\n\nCOPY:\n%s\n'
        % (b, rol, m.get('marca'), m.get('pais'), m.get('idioma'), m.get('formato'), m.get('angulo'), m.get('gancho'),
           'es' if m.get('transcripcion_es') else 'original', m.get('transcripcion'), m.get('copy')))
    if os.listdir(F):
        print('ya estaba', rid, flush=True)
    else:
        print('==', b, rid, rol, flush=True)
        out = subprocess.run(['ffmpeg', '-hide_banner', '-threads', '2', '-i', REF, '-vf', "select='gt(scene,%s)',showinfo" % UMBRAL,
                              '-an', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
        cortes = [0.0] + [float(x) for x in re.findall(r'pts_time:([\d.]+)', out)]
        D = dur(REF)
        planos = [(a, c) for a, c in zip(cortes, cortes[1:] + [D]) if c - a > 0.15]
        json.dump(planos, io.open(os.path.join(R, '_cortes.json'), 'w'), indent=0)
        for i, (a, c) in enumerate(planos, 1):
            t = '%.2f' % ((a + c) / 2)
            ff('-ss', t, '-i', REF, '-frames:v', '1', '-q:v', '2', os.path.join(R, 'P%02d.jpg' % i))
            ff('-ss', t, '-i', REF, '-frames:v', '1', '-vf',
               "scale=240:-2,drawtext=fontfile=%s:text='P%02d %.1fs':x=6:y=6:fontsize=22:fontcolor=yellow:box=1:boxcolor=black" % (FT, i, a),
               os.path.join(F, 'p%03d.jpg' % i))
        for k in range(0, len(planos), 12):
            ff('-start_number', str(k + 1), '-i', os.path.join(F, 'p%03d.jpg'), '-frames:v', '1', '-vf', 'tile=6x2',
               os.path.join(H, 'hoja_%02d.jpg' % (k // 12 + 1)))
    planos = json.load(io.open(os.path.join(R, '_cortes.json')))
    resumen.append('%s %s %-26s %5.1fs %3d planos  hojas=%d' % (b, rid, rol, dur(REF), len(planos), len(os.listdir(H))))
    print(resumen[-1], flush=True)
io.open(os.path.join(AQUI, 'refs', '_resumen.txt'), 'w', encoding='utf-8').write('\n'.join(resumen) + '\n')
print('FIN', flush=True)

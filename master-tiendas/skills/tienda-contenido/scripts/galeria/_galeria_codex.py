# -*- coding: utf-8 -*-
"""Galeria de PDP por CODEX (gpt-image, hoy el modelo nuevo), con DOS referencias adjuntas por `-i`:
la pieza ACTUAL de la galeria (layout y contenido ya aprobados) y el envase MX (etiqueta exacta).
Reusa el spec JSON de `_galeria_json.py` (mismo copy, misma estructura) y pide una version MEJOR:
mas profundidad, mas nitidez, letra chica perfecta, que es la ventaja medida de Codex.

  python -u _galeria_codex.py G1_hero [G2_beneficios ...]     -> assets/galeria_vp_codex/<n>.png
El PNG nuevo se detecta por DIFERENCIA en ~/.codex/generated_images (regla de la casa: nunca
pedirle a Codex que copie el archivo).
"""
import io, json, os, shutil, subprocess, sys, time, importlib.util
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HOME = os.path.expanduser('~')
CODEX = os.path.join(HOME, 'AppData', 'Roaming', 'npm', 'codex.cmd')
GEN = os.path.join(HOME, '.codex', 'generated_images')
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ACTUAL = os.path.join(RAIZ, 'assets', 'galeria_vp')
DEST = os.path.join(RAIZ, 'assets', 'galeria_vp_codex')
spec = importlib.util.spec_from_file_location('g', os.path.join(RAIZ, 'scripts', '_galeria_json.py'))
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)

MEJORA = ('Use the FIRST attached image as the approved layout and content, and the SECOND attached image as the exact '
          'product (copy both labels letter by letter). Produce an upgraded version of the first image: same grid, same '
          'Spanish text, but with real depth and premium finish — textured paper background with a soft vignette, the product '
          'photographed with studio key light, a highlight down the glass, contact shadow and a faint reflection, cards '
          'with subtle drop shadows, filled seals, heavy tight typography, every word razor sharp and correctly accented. '
          'Square 1:1, highest quality. ')


def inventario():
    return {f for f in os.listdir(GEN)} if os.path.isdir(GEN) else set()


def nuevos_png(antes):
    out = []
    for d in inventario() - antes:
        p = os.path.join(GEN, d)
        if os.path.isdir(p):
            out += [os.path.join(p, f) for f in os.listdir(p) if f.lower().endswith('.png')]
        elif p.lower().endswith('.png'):
            out.append(p)
    return out


def tira(nombre):
    ref, envase, prompt = g.PIEZAS[nombre]
    actual = os.path.join(ACTUAL, nombre + '.png')
    os.makedirs(DEST, exist_ok=True)
    orden = (MEJORA + prompt + ' When done, reply with ONLY the absolute path of the PNG you created. '
             'Do NOT copy, move or rename the file. Do not run any shell command.')
    antes = inventario(); t0 = time.time()
    r = subprocess.run([CODEX, 'exec', '--skip-git-repo-check', '-i', actual, '-i', envase, '--', orden],
                       capture_output=True, text=True, timeout=600, encoding='utf-8', errors='replace')
    io.open(os.path.join(DEST, '_log_%s.txt' % nombre), 'w', encoding='utf-8').write(r.stdout + '\n--- stderr ---\n' + r.stderr)
    time.sleep(3)
    n = sorted(nuevos_png(antes), key=os.path.getmtime)
    if not n:
        return nombre, 'SIN IMAGEN (%d s) — ver _log_%s.txt' % (time.time() - t0, nombre)
    dst = os.path.join(DEST, nombre + '.png'); shutil.copy(n[-1], dst)
    return nombre, 'ok %d KB · %d s' % (os.path.getsize(dst) // 1024, time.time() - t0)


if __name__ == '__main__':
    for n in sys.argv[1:] or ['G1_hero']:
        print('%-16s %s' % tira(n), flush=True)

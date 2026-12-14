# -*- coding: utf-8 -*-
"""Lotes de fotos con gpt_image via CODEX CLI. Reemplaza al CLI de Higgsfield
ahora que se acabaron los creditos: es el MISMO modelo, otra puerta.

Sigue METODO_FOTOS_REALISTAS.md al pie de la letra:
  · la constante STYLE se concatena a TODOS los prompts;
  · cada prompt lleva sus 4 capas (encuadre / objetos / EL DETALLE HUMANO / luz);
  · ratio por arquetipo: 1:1 escena, 3:4 POV o documento, 3:2 horizontal.

TRES COSAS QUE SE APRENDIERON A GOLPES
  1. NUNCA pedirle a Codex que copie o mueva el archivo. El sandbox le deniega el
     Copy-Item, y cuando eso falla el modelo concluye que no pudo generar nada y
     lo dice ("NO PUEDO GENERAR IMAGENES") aunque la imagen ya exista. Se le pide
     que genere y devuelva la RUTA; la copia la hacemos nosotros desde
     ~/.codex/generated_images/.
  2. Sin STYLE devuelve foto de banco de imagenes. Con STYLE, documental.
  3. Node no puede lanzar un .cmd de npm (ENOENT sin extension, EINVAL con ella).
     Python si. Por eso este runner es Python y no .mjs, igual que el de Higgsfield.

USO
  python batch_fotos_codex.py <fotos_input.json> [nombre_lote]

FORMATO fotos_input.json
  [ {"n":"E_hero", "ratio":"3:2", "prompt":"<las 4 capas, SIN el STYLE>"} ]
"""
import io
import json
import os
import shutil
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HOME = os.path.expanduser('~')
CODEX = os.path.join(HOME, 'AppData', 'Roaming', 'npm', 'codex.cmd')
GEN = os.path.join(HOME, '.codex', 'generated_images')

# El pouch REAL del ajo UK, bajado del producto en Shopify. Sin pasarle esto,
# el modelo se inventa la etiqueta y sale un producto que no existe.
POUCH = os.path.join('D:', os.sep, 'videos', 'assets', 'pouch_uk', 'prod1.jpg')

# La constante que mata el look de stock. No se toca.
STYLE = (
 "Candid documentary photograph, shot on a consumer phone camera. "
 "Available natural light only, no studio lighting, no flash. "
 "Slightly imperfect framing, mild handheld tilt, ordinary depth of field. "
 "Real lived-in British home, authentic UK details: UK three-pin sockets, "
 "electric kettle, sash or uPVC window, mugs of tea. White British people. "
 "Muted realistic colour, no colour grading, no filter. "
 "No captions, no watermarks, no logos, no graphic overlays. "
 "Must not look like an advertisement or stock photography."
)


def inventario():
    """PNG ya presentes. El archivo nuevo se detecta por diferencia, no por la
    ruta que diga el modelo: asi da igual si contesta raro."""
    out = set()
    if not os.path.isdir(GEN):
        return out
    for d in os.listdir(GEN):
        sub = os.path.join(GEN, d)
        if not os.path.isdir(sub):
            continue
        for f in os.listdir(sub):
            if f.lower().endswith('.png'):
                out.add(os.path.join(sub, f))
    return out


def genera(toma):
    partes = []
    if toma.get('pouch'):
        partes.append(
          'First look at the reference image %s . It shows the Marca3 "Odourless '
          'Aged Garlic Extract" pouch: matte white with a deep maroon gradient at the '
          'bottom, garlic bulbs and golden softgels, "Aged 24 Months" in a maroon pill. '
          'Reproduce that pouch EXACTLY as it appears there — same shape, same '
          'colours, same wording, correctly spelled. Do not invent a different label.'
          % POUCH)
    partes += [
      'Generate one photorealistic image, aspect ratio %s.' % toma['ratio'],
      toma['prompt'].strip(), STYLE,
      'When it is done, reply with ONLY the absolute path of the PNG you created.',
      'Do NOT copy, move or rename the file. Do not run any shell command.',
    ]
    orden = ' '.join(partes)
    antes = inventario()
    subprocess.run([CODEX, 'exec', '--skip-git-repo-check', orden],
                   capture_output=True, text=True, timeout=420,
                   encoding='utf-8', errors='replace')
    nuevos = [f for f in inventario() if f not in antes]
    if not nuevos:
        return None
    nuevos.sort(key=lambda f: os.path.getmtime(f), reverse=True)
    return nuevos[0]


def main():
    entrada = sys.argv[1] if len(sys.argv) > 1 else 'fotos_input.json'
    lote = sys.argv[2] if len(sys.argv) > 2 else 'lote'
    tomas = json.load(io.open(entrada, encoding='utf-8'))
    for t in tomas:
        assert t.get('n') and t.get('prompt'), 'toma sin n/prompt'
        t['ratio'] = t.get('ratio', '1:1')

    dest = os.path.join(os.getcwd(), 'assets_codex', lote)
    os.makedirs(dest, exist_ok=True)
    os.makedirs('config', exist_ok=True)
    print('=' * 84)
    print('  FOTOS · gpt_image via CODEX — lote "%s" — %d tomas' % (lote, len(tomas)))
    print('  STYLE aplicado a todas · destino %s' % dest)
    print('=' * 84)

    mapa, ok, fallos = {}, 0, 0
    for i, t in enumerate(tomas, 1):
        print('  [%d/%d] %-26s %-4s ... ' % (i, len(tomas), t['n'], t['ratio']),
              end='', flush=True)
        t0 = time.time()
        try:
            src = genera(t)
        except subprocess.TimeoutExpired:
            print('TIMEOUT'); fallos += 1; continue
        except Exception as e:
            print('FALLO %s' % str(e)[:60]); fallos += 1; continue
        if not src:
            print('SIN IMAGEN'); fallos += 1; continue
        fin = os.path.join(dest, '%s.png' % t['n'])
        shutil.copyfile(src, fin)
        kb = os.path.getsize(fin) // 1024
        mapa[t['n']] = dict(archivo=fin, origen=src, ratio=t['ratio'], kb=kb)
        print('OK  %d KB  (%ds)' % (kb, int(time.time() - t0)))
        ok += 1

    ruta = os.path.join('config', 'fotos_map_%s.json' % lote)
    io.open(ruta, 'w', encoding='utf-8').write(json.dumps(mapa, ensure_ascii=False, indent=1))
    print('-' * 84)
    print('  LOTE "%s": %d ok · %d fallos' % (lote, ok, fallos))
    print('  imagenes -> %s' % dest)
    print('  mapa     -> %s' % ruta)
    print('-' * 84)
    print('  Revisa contra los 5 criterios de rechazo del metodo:')
    print('  1 parece stock · 2 texto/logos indebidos · 3 pais equivocado')
    print('  4 anatomia u objeto deforme · 5 no muestra lo del brief')
    print('-' * 84)


if __name__ == '__main__':
    main()

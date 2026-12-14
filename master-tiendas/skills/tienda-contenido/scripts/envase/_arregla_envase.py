# -*- coding: utf-8 -*-
"""Arregla el ENVASE de una pieza ya terminada, editandola en vez de re-tirarla.

EL CASO
  La portada del ebook salio bien de una: el mockup 3D, el titulo, el subtitulo con su
  tilde, el lomo, la banda verde y el bodegon. Lo unico roto es la etiqueta, y roto por
  UN CARACTER cada vez, que es el fallo clasico de este modelo:

    · «PROTECCIÓN **CCULAR**»      -> la O se convirtio en C
    · «**ALIIVIO** RAPIDO»          -> una I de mas
    · «**lontss** de contacto»      -> lentes

  Re-tirar la portada entera para arreglar tres letras es volver a tirar los dados con el
  titulo, el bodegon y la perspectiva. Ya paso con ED_C4 en el ajo: se re-tiro por un sello
  y volvio con el cuerpo del texto destrozado.

LA RECETA, QUE ES LA DE §6.58 CON LA CORRECCION DEL 30-ago
  `nano_banana_2` acepta varias referencias. Se pasan **TRES**:
    1. la pieza terminada — lo que hay que conservar intacto,
    2. el FRASCO real,
    3. la CAJA real, por separado.
  La tercera no es un lujo: pasando solo dos, el frasco sale bien y **la caja conserva la
  etiqueta vieja**, y re-tirar no lo arregla. Hay que nombrar las dos piezas por separado.

  Y los DELETREOS EXACTOS van escritos en el prompt. La regla de oro sola («reproduce the
  label exactly») falla una de cada dos veces; lo que funciona es listar las palabras que
  el modelo tiende a torcer.

  El crudo se guarda en `_raw/` ANTES de sobrescribir — regla de produccion de §6.6: tener
  el crudo es lo que permite deshacer sin gastar un credito.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

HF = os.path.expanduser('~/AppData/Roaming/npm/higgsfield.cmd')
if not os.path.exists(HF):
    HF = 'higgsfield'

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRASCO = os.path.join(RAIZ, 'assets', 'mockup_mx', 'MX_frasco.png')
CAJA = os.path.join(RAIZ, 'assets', 'mockup_mx', 'MX_caja.png')

DELETREOS = (
    "The wording on the pack must be spelled letter for letter as follows, and these are "
    "the words this model keeps getting wrong: "
    "on the carton, the two headline lines read SPRAY DE / PROTECCION OCULAR — the second "
    "word is O-C-U-L-A-R, beginning with the letter O, never CCULAR and never OCCULAR. "
    "Under it, ALIVIO RAPIDO Y DURADERO — A-L-I-V-I-O, with one single letter I after the "
    "L, never ALIIVIO. "
    "Under it, Refresca y Protege. "
    "Lower on the carton, Marca4 as one word with a capital V and a capital P. "
    "Under that, Compatible con lentes de contacto — the word is l-e-n-t-e-s, never lontss "
    "and never lentss. "
    "At the foot of the carton, 10ml and Contenido neto. "
    "On the bottle label, Marca4 and, under the photograph, SPRAY DE PROTECCION "
    "OCULAR. "
    "Every one of those words is Spanish. No English word appears anywhere on the pack."
)

# Segunda pasada: dos de los tres fallos se arreglaron con la lista de deletreos, pero
# «CCULAR» sobrevivio. Repetir la misma lista da el mismo resultado —ya esta medido en el
# ajo—; lo que funciona es NOMBRAR EL ERROR CONCRETO que hay en la pieza, no describir lo
# correcto. Va primero, antes de cualquier otra instruccion.
CORRECCION = (
    "The carton in the artwork you are given currently reads PROTECCION CCULAR, with a "
    "letter C where a letter O belongs. That single word is wrong and must be fixed. The "
    "carton has to read PROTECCION OCULAR: O, C, U, L, A, R. The word starts with the "
    "letter O. Fix that word and change nothing else about the artwork. "
)

PROMPT = (
    CORRECCION +
    "You are given three images. The FIRST is a finished book-cover artwork. The SECOND is "
    "a photograph of the real product bottle. The THIRD is a photograph of the real "
    "product carton. "
    "Return the FIRST image again, completely unchanged in every respect — same layout, "
    "same cream cover, same 3D book shape and perspective, same title, same subtitle, same "
    "spine, same green band, same bowls, same food, same reading glasses, same cloth, same "
    "light and shadows, same crop — with ONE single exception: the bottle and the carton "
    "that appear in it are replaced by the real bottle from the second image and the real "
    "carton from the third image, each at exactly the same position, the same size and the "
    "same angle as the one it replaces. "
    "Treat the bottle and the carton as two separate objects and correct both. "
    "Do not re-draw, re-letter, re-word, re-colour, move, resize or re-compose anything "
    "else. Do not touch the title, the subtitle, the spine or the brand band. Do not add "
    "anything. "
    + DELETREOS
)


def tira(pieza, salida=None):
    pieza = os.path.abspath(pieza)
    crudo = os.path.join(os.path.dirname(pieza), '_raw')
    os.makedirs(crudo, exist_ok=True)
    guardado = os.path.join(crudo, os.path.basename(pieza))
    if not os.path.exists(guardado):
        shutil.copy2(pieza, guardado)          # el crudo, antes de tocar nada
    salida = salida or pieza

    cmd = [HF, 'generate', 'create', 'nano_banana_2', '--prompt', PROMPT,
           '--image', pieza, '--image', os.path.abspath(FRASCO),
           '--image', os.path.abspath(CAJA),
           '--aspect_ratio', '2:3', '--resolution', '2k',
           '--wait', '--wait-timeout', '12m', '--json']
    r = subprocess.run(cmd, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', timeout=900)
    u = None
    try:
        js = json.loads(r.stdout[r.stdout.index('['):r.stdout.rindex(']') + 1])
        u = (js[0] if isinstance(js, list) and js else js).get('result_url')
    except Exception:
        pass
    if not u:
        # la ULTIMA, porque las primeras son las de ENTRADA
        urls = re.findall(r'https://\S+?/hf_[\w-]+\.png', r.stdout)
        u = urls[-1] if urls else None
    if not u:
        return 'SIN IMAGEN: %s' % (r.stderr or r.stdout)[-200:]
    urllib.request.urlretrieve(u, salida)
    return 'ok %d KB  (crudo en %s)' % (os.path.getsize(salida) // 1024,
                                        os.path.relpath(guardado, RAIZ))


if __name__ == '__main__':
    p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        RAIZ, 'assets', 'regalos_vp', 'VP_ebook_portada.png')
    print(tira(p))

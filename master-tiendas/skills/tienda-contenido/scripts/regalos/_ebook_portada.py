# -*- coding: utf-8 -*-
"""La portada del ebook de Marca4, sobre el molde de la del ajo.

QUE SE CONSERVA DEL AJO, Y POR QUE
  La portada del ajo funciona por cuatro cosas concretas, no por el tema: el **mockup 3D de
  tapa dura** con lomo y paginas visibles, el **fondo crema** con doble filete fino, el
  **bodegon cenital de cuencos redondos de distinto tamano** ocupando los dos tercios de
  abajo, y la **banda de color al pie** con la marca en versalitas espaciadas. Eso es el
  molde y viaja entero. Lo que cambia es el contenido de los cuencos, el idioma y el color.

DOS REFERENCIAS, no una descripcion
  La portada del ajo para la forma del libro y la reticula; **nuestro frasco de Mexico**
  para la identidad del producto. Describir el envase con palabras es volver a tirar los
  dados con la etiqueta que ya estaba bien — la leccion de la caja del 29-ago.

EL CONTENIDO DEL BODEGON
  Objetos de RUTINA, no un recetario: el spray como heroe, unas gafas de leer modernas, un
  pano doblado, y cuencos con arandanos, hoja verde oscura, yema de huevo y zanahoria —
  que son la luteina de verdad y ademas dan el contraste de color que en el ajo daban la
  remolacha y la col. La calendula va de ACENTO en un cuenco pequeno, nunca alfombrando:
  es la correccion del usuario del 30-ago («menos flores, mas cosas modernas»).

DOS TRAMPAS QUE YA COSTARON UNA TANDA CADA UNA
  · el prompt **no puede empezar por `{`** — la API devuelve HTTP 500 sin mas; va detras de
    una frase de encabezado;
  · **sin `indent` y en una linea**, porque un salto de linea crudo lo rompe al pasarlo por
    argv en Windows.
  Y **2K**, no 1K: la regla de «1K es mejor para realismo documental» no vale para letra
  chica dentro de una ilustracion, y aqui hay titulo, subtitulo, lomo y marca.
"""
import json
import os
import re
import subprocess
import sys
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

HF = os.path.expanduser('~/AppData/Roaming/npm/higgsfield.cmd')
if not os.path.exists(HF):
    HF = 'higgsfield'

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF_AJO = os.path.join(RAIZ, 'assets', 'regalos_ref', 'bz_ebook_portada.png')
BOTELLA = os.path.join(RAIZ, 'assets', 'mockup_mx', 'MX_duo.png')
DEST = os.path.join(RAIZ, 'assets', 'regalos_vp')

TITULO = ['RUTINA DE', 'CUIDADO OCULAR']
SUBTITULO = 'Diez minutos al día para descansar la vista'

ESPEC = {
    "task": "Rebuild the FIRST reference image — a 3D hardcover book mockup — keeping its "
            "shape, its perspective, its cream cover, its thin double-rule frame, its "
            "overhead still-life of round bowls and its coloured band at the foot. Replace "
            "the subject, the language and the colour with the specification below.",
    "canvas": {
        "aspect": "2:3 portrait",
        "background": "solid black, edge to edge, with nothing else on it",
        "book": "one closed hardcover book standing upright, seen slightly from the left "
                "so the spine and the page block are both visible, exactly as in the "
                "reference — same tilt, same soft shadow"
    },
    "brand": {
        "name": "Marca4",
        "palette": {
            "cover": "warm cream, the colour of uncoated paper",
            "ink": "deep emerald green, the green of the product carton",
            "band": "the same deep emerald green"
        },
        "note": "the name Marca3 belongs to another brand and appears nowhere"
    },
    "typography": {
        "title": {
            "text": TITULO,
            "set": "two centred lines in a high-contrast serif, generous letterspacing, "
                   "deep emerald green, the largest type on the cover",
            "spelling": "RUTINA DE CUIDADO OCULAR — with no accent on any of those words"
        },
        "subtitle": {
            "text": SUBTITULO,
            "set": "one centred line in an italic serif, dark warm grey, well under the "
                   "title",
            "spelling": "the word día carries an accent on the i, and vista is spelled "
                        "v-i-s-t-a"
        },
        "spine": {
            "text": "RUTINA DE CUIDADO OCULAR",
            "set": "running bottom to top along the spine in the same serif, cream on "
                   "green"
        },
        "band": {
            "text": "MARCA4",
            "set": "centred in cream capitals with wide letterspacing on the green band "
                   "across the foot of the cover, one single word with no space in it"
        }
    },
    "still_life": {
        "framing": "overhead, filling the lower two thirds of the cover, arranged as a "
                   "loose grid of round ceramic bowls of different sizes on the cream, "
                   "with clear cream showing between them",
        "hero": "the 10 mL clear glass pump-spray bottle and its tall narrow green carton "
                "from the SECOND reference image, lying together at the left of the "
                "arrangement, reproduced from that reference without changing the label",
        "items": ["row one — a shallow bowl of blueberries",
                  "row one — a bowl of dark leafy greens, loosely piled",
                  "row two — a small dish holding two deep orange egg yolks",
                  "row two — a bowl of carrot batons",
                  "row three — a pair of thin modern reading glasses lying flat, folded",
                  "row three — a small folded white cotton cloth",
                  "row three — one small dish of loose calendula petals, and that is the "
                  "only place any flower appears"],
        "light": "soft daylight from the upper left, gentle shadows under each bowl, the "
                 "quiet look of a well-made cookbook photograph"
    },
    "forbidden": [
        "any word in English anywhere on the book",
        "the word EXACTLY, the word text, the word title or any other instruction printed "
        "on the cover",
        "the name Marca3",
        "garlic, garlic bulbs, beetroot, sardines, walnuts or any other item from the "
        "reference photograph",
        "flowers scattered across the cover or used as a border — the petals stay inside "
        "their one small dish",
        "any eye, eyeball, iris or medical diagram drawn on the cover",
        "a second book, a stack of books, an open book or a tablet",
        "any object overlapping and hiding a letter of the title, the subtitle, the spine "
        "or the brand band",
        "semicolons, bullet characters or stray punctuation printed on the cover",
        "a price, a badge, a seal, a star rating or a call to action"
    ]
}


def a_png(ruta):
    """El CLI no sabe subir .jpg: muere con SignatureDoesNotMatch y sale con codigo 3."""
    if ruta.lower().endswith('.png'):
        return os.path.abspath(ruta)
    from PIL import Image
    cache = os.path.join(RAIZ, 'assets', '_png')
    os.makedirs(cache, exist_ok=True)
    dst = os.path.join(cache, os.path.splitext(os.path.basename(ruta))[0] + '.png')
    if not os.path.exists(dst):
        Image.open(ruta).convert('RGB').save(dst)
    return dst


def tira(nombre='VP_ebook_portada', espec=ESPEC):
    os.makedirs(DEST, exist_ok=True)
    # sin indent y en UNA linea: un salto crudo lo rompe al pasarlo por argv en Windows
    cuerpo = json.dumps(espec, ensure_ascii=False, separators=(', ', ': '))
    prompt = 'Follow this image specification exactly: ' + cuerpo
    salida = os.path.join(DEST, '%s.png' % nombre)
    cmd = [HF, 'generate', 'create', 'nano_banana_2', '--prompt', prompt,
           '--image', a_png(REF_AJO), '--image', a_png(BOTELLA),
           '--aspect_ratio', '2:3', '--resolution', '2k',
           '--wait', '--wait-timeout', '12m', '--json']
    print('  prompt %d caracteres, 2 referencias, 2K' % len(prompt))
    r = subprocess.run(cmd, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', timeout=900)
    u = None
    try:
        js = json.loads(r.stdout[r.stdout.index('['):r.stdout.rindex(']') + 1])
        u = (js[0] if isinstance(js, list) and js else js).get('result_url')
    except Exception:
        pass
    if not u:
        # respaldo: la ULTIMA url, porque las primeras son las de ENTRADA
        urls = re.findall(r'https://\S+?/hf_[\w-]+\.png', r.stdout)
        u = urls[-1] if urls else None
    if not u:
        return nombre, 'SIN IMAGEN: %s' % (r.stderr or r.stdout)[-200:]
    urllib.request.urlretrieve(u, salida)
    return nombre, 'ok %d KB' % (os.path.getsize(salida) // 1024)


if __name__ == '__main__':
    print('%-22s %s' % tira())

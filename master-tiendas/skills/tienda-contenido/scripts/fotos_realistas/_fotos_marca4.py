# -*- coding: utf-8 -*-
"""Set base de fotos documentales de Marca3 Marca4 — Chile.

METODO
  Es el de `D:\\apify\\marca1\\nativos\\METODO_FOTOS_REALISTAS.md`, sin inventar nada:
  la constante STYLE concatenada a TODOS los prompts, y cada prompt con las 4 capas
  (encuadre / los objetos uno por uno / EL DETALLE HUMANO / la luz). La capa 3 es la que
  decide: es el show-don't-tell de la foto. Sin STYLE sale foto de banco de imagenes.

ADAPTACION A CHILE
  El metodo dice que se cambia SOLO el bloque de detalles locales. Chile: enchufes de dos
  o tres patas redondas (tipo C/L, 220V), hervidor electrico y te, ventanas con
  protecciones metalicas, patio de baldosa, prensa chilena, pesos.

RESOLUCION, Y NO ES UN DETALLE
  «1K es mejor que 2K para realismo documental» vale para la FOTO. NO vale para la letra
  chica del envase: el pouch del ajo a 1K salio garabateado 9 de 15 veces. Asi que cada
  escena declara su `res` segun cuanto se lea la etiqueta: **2K cuando el frasco es
  protagonista**, 1K cuando esta lejos y la foto manda.

EL ENVASE
  Va SIEMPRE por referencia (`assets/mockup/MOCKUP.png`) mas la regla de oro mas los
  deletreos exactos. La regla sola falla una de cada dos piezas, y siempre por UN caracter.
"""
import json
import os
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

HF = os.path.expanduser('~/AppData/Roaming/npm/higgsfield.cmd')
if not os.path.exists(HF):
    HF = 'higgsfield'

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOCKUP = os.path.join(RAIZ, 'assets', 'mockup', 'MOCKUP.png')
DEST = os.path.join(RAIZ, 'assets', 'fotos')

STYLE = (
    " Candid documentary photograph, shot on a consumer phone camera. "
    "Available natural light only, no studio lighting, no flash. "
    "Slightly imperfect framing, mild handheld tilt, ordinary depth of field. "
    "A real lived-in Chilean home, authentic Chilean details (round two-pin 220V sockets, "
    "an electric kettle, a window with metal security bars, tiled floors, a mug of tea). "
    "Chilean Latin American people. Muted realistic colour, no colour grading, no filter. "
    "Absolutely no text, no captions, no watermarks, no logos, no graphic overlays "
    "anywhere in the image except the product label itself. "
    "Must not look like an advertisement or stock photography."
)

# La regla de oro del envase + los deletreos exactos. Los dos, siempre: la regla sola falla.
ENVASE = (
    " The small glass spray bottle in the scene is the product from the reference image. "
    "Reproduce its label EXACTLY as in the reference, do not rewrite or re-letter the label "
    "text. The label is dark teal and reads, from top to bottom: Marca3 (capital B, "
    "capital Z, one word), then Marca4 (capital V, capital P, one word, no accent), then "
    "a close-up of a woman's green eyes, then SPRAY OCULAR DE LUTEINA with an acute accent "
    "on the I of LUTEÍNA. Never write any English on the label. Never change the label "
    "colour to cream, beige or green. Never replace the brand name with a letter, a leaf or "
    "a symbol. The bottle is small: 10 mL clear glass with a white pump head."
)

# nombre: (aspect, resolucion, capa1 encuadre + capa2 objetos + capa3 DETALLE HUMANO + capa4 luz)
ESCENAS = {
    # El frasco protagonista en la mano: el arquetipo «el cuerpo» del banco de la casa.
    'VP01_palma': ('3:4', '2k',
        "Close view of the open palm of a 66-year-old Chilean woman holding the small glass "
        "spray bottle, standing in her own kitchen. "
        "Her hand, the bottle lying flat across her fingers, a worn wooden countertop behind "
        "with an electric kettle and a half-drunk mug of tea. "
        "Her skin is lined and her nails are short and unpainted; there is a thin gold ring "
        "worn smooth; the sleeve of a knitted cardigan is pushed up her forearm. "
        "Flat overcast morning light coming in from a window on the left."),

    # La mesita de noche: el momento de la lectura, que es el deseo real del avatar.
    'VP02_mesita': ('1:1', '2k',
        "Top-down view of a bedside table in a Chilean home at night. "
        "The small glass spray bottle standing upright, a pair of reading glasses folded "
        "beside it, a paperback book left open and face down, a glass of water, a strip of "
        "paper used as a bookmark. "
        "The book's spine is cracked from being held open; there is a faint ring of "
        "condensation on the wood from the glass; one arm of the glasses is slightly bent. "
        "Warm yellow light from a bedside lamp just out of frame."),

    # La aplicacion: ensena el uso real, que es la objecion de formato numero uno.
    'VP03_aplicacion': ('3:4', '2k',
        "A 70-year-old Chilean man standing at his bathroom mirror with both eyes closed, "
        "holding the small glass spray bottle up at arm's length in front of his face, mid "
        "application. "
        "His closed eyelids, his raised hand and the bottle, a toothbrush in a cup and a "
        "folded towel on the rail behind him. "
        "His eyebrows are raised the way people raise them when they close their eyes on "
        "purpose; he is still wearing a pyjama top; there is shaving foam residue on the sink. "
        "Cool daylight through a frosted bathroom window."),

    # Manejar de noche: el dolor mas nombrado del nicho, contado sin decirlo.
    'VP04_auto': ('1:1', '1k',
        "View from the driver's seat of an ordinary older car parked at dusk, looking at the "
        "centre console. "
        "The small glass spray bottle standing in the cup holder, a set of keys, a parking "
        "receipt curled at the edge, the steering wheel at the top of the frame. "
        "The receipt is creased from being shoved in; there is dust in the seam of the "
        "console; a pair of glasses sits folded on the passenger seat behind. "
        "Fading blue evening light through the windscreen with street lights coming on, "
        "slightly out of focus."),

    # La lectura imposible: el comportamiento del avatar, que es lo que hay que VER.
    'VP05_letra_chica': ('3:2', '1k',
        "A 68-year-old Chilean woman at her kitchen table holding a medicine box out at "
        "arm's length, squinting to read the small print on the back. "
        "The box held away from her, her other hand flat on the table, the small glass spray "
        "bottle standing near her elbow, a folded newspaper and a pen. "
        "Her chin is lifted and her eyes are narrowed to slits; her reading glasses are "
        "pushed up on top of her head, forgotten; the newspaper is folded to a half-finished "
        "crossword. "
        "Hard midday light from the window making the small print harder, not easier."),

    # El origen del ingrediente: la calendula, que en el nicho no la usa nadie.
    'VP06_calendula': ('1:1', '2k',
        "Close overhead view of a worn wooden kitchen table with fresh orange marigold "
        "(calendula) flowers lying on it. "
        "Six or seven marigold heads with their stems and leaves, a few loose orange petals, "
        "the small glass spray bottle standing among them. "
        "One flower head is bruised and browning at the edge; there are grains of soil still "
        "on a stem; a petal has fallen onto the neck of the bottle. "
        "Soft diffused daylight from a window, gentle shadows."),

    # Cabe en la cartera: la ventaja de formato frente a los frascos de capsulas.
    'VP07_cartera': ('3:4', '2k',
        "Close view of an open handbag on a hallway table in a Chilean home, photographed "
        "from above at a slight angle. "
        "The small glass spray bottle tucked in beside a set of house keys, a worn leather "
        "purse, a folded shopping list and a phone. "
        "The lining of the bag is frayed at one corner; the shopping list is written by hand "
        "in biro and folded twice; the phone screen is smudged with fingerprints. "
        "Late afternoon light from a doorway falling across half the bag."),
}


def tira(nombre):
    aspect, res, cuerpo = ESCENAS[nombre]
    os.makedirs(DEST, exist_ok=True)
    salida = os.path.join(DEST, '%s.png' % nombre)
    prompt = cuerpo + ENVASE + STYLE
    cmd = [HF, 'generate', 'create', 'nano_banana_2', '--prompt', prompt,
           '--image', os.path.abspath(MOCKUP),
           '--aspect_ratio', aspect, '--resolution', res,
           '--wait', '--wait-timeout', '12m', '--json']
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=900)
        if '{' not in r.stdout:
            return nombre, 'SIN JSON: %s' % (r.stderr or r.stdout)[-200:]
        js = json.loads(r.stdout[r.stdout.index('{'):r.stdout.rindex('}') + 1])
    except Exception as e:
        return nombre, 'FALLO %s' % str(e)[:80]
    if isinstance(js, list):
        js = js[0] if js else {}
    u = js.get('result_url')
    if not u:
        return nombre, 'SIN IMAGEN (%s)' % js.get('status')
    urllib.request.urlretrieve(u, salida)
    tam = os.path.getsize(salida)
    # Guarda del metodo: si pesa igual que la referencia, bajamos la imagen de ENTRADA.
    if tam == os.path.getsize(MOCKUP):
        return nombre, 'OJO: bajo la referencia, no el resultado'
    return nombre, 'ok %d KB (%s %s)' % (tam // 1024, aspect, res)


if __name__ == '__main__':
    pedidas = [a for a in sys.argv[1:] if not a.startswith('-')] or list(ESCENAS)
    with ThreadPoolExecutor(max_workers=4) as ex:
        for n, msg in ex.map(tira, pedidas):
            print('%-18s %s' % (n, msg))

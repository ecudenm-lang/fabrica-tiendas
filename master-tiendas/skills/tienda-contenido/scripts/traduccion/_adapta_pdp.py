# -*- coding: utf-8 -*-
"""Adapta al espanol las infografias de la PDP original, con NUESTRO envase.

NO ES TRADUCIR, Y ESA ES LA PARTE QUE IMPORTA
  La PDP inglesa sostiene cosas que en espanol no podemos sostener. Cada pieza de aqui
  lleva anotado que se cambio y por que. Lo que quedo fuera del lote, y por que, esta al
  final del fichero en FUERA.

COMO
  Dos referencias por pieza: el ORIGINAL (de ahi salen la composicion, la retícula y el
  ritmo, que ya estan probados) y NUESTRO PACKSHOT (de ahi sale el envase, que ya esta
  congelado y no se vuelve a tirar a los dados). Es la misma tecnica de la caja.

  2K siempre: todas llevan texto.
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
REF = os.path.join(RAIZ, 'assets', 'ref_original')
DEST = os.path.join(RAIZ, 'assets', 'pdp_es')
PACK = os.path.join(RAIZ, 'assets', 'mockup', 'VP_PACK_duo_3q.png')
BOTELLA = os.path.join(RAIZ, 'assets', 'mockup', 'MOCKUP.png')

COMUN = (
    " Rebuild the layout of the FIRST image — same grid, same proportions, same rhythm — "
    "but with the text below, in Spanish. The product shown must be the one in the SECOND "
    "image, reproduced exactly: dark teal label reading Marca3, Marca4, SPRAY OCULAR "
    "DE LUTEÍNA, with the woman's green eyes. "
    "MAKE IT BETTER THAN THE ORIGINAL: cleaner, more generous white space, larger and "
    "heavier type — the reader is over sixty and reads this on a phone — strong contrast, "
    "one idea per block, nothing crowded, no drop shadows on text, no gradients behind "
    "type. Flat modern editorial design in the same teal and off-white palette. "
    "SPELLING IS CRITICAL: reproduce every word letter by letter with these exact accents. "
    "Every occurrence of Luteína and LUTEÍNA carries an acute accent on the i — on the "
    "bottle label, on the box, in headings and in body text alike. "
    "Write ONLY the Spanish text listed, and end each line of a list with NO punctuation — "
    "no semicolons, no full stops at the end of list items. "
    "NO English anywhere in the image. Do not invent extra words, figures, percentages, "
    "seals, certification badges, logos or small print. "
    "NOTHING may overlap text: the bottle, the box and every illustration must sit clear "
    "of every word, so that no letter of any sentence is covered or cut off."
)

PIEZAS = {
    # ORIGINAL: packshot + «Sharper Vision / Reduce Glasses Dependency / Slow the
    # Progression of AMD & Cataracts».
    # CAMBIADO: los tres. «Reduce glasses dependency» insinua que reemplaza los lentes y
    # «slow the progression of AMD & cataracts» es frenar una enfermedad — las dos estan
    # prohibidas. Se sustituyen por lenguaje de APOYO, que es lo que un suplemento puede
    # decir. La garantia de 90 dias se conserva porque es la del vendedor en vivo.
    'A1_beneficios': ('1_754ee987-e0fe-4229-bbd4-a20c2b70785e.png', PACK, '1:1',
        "Left half: the product photograph from the second image on a soft off-white "
        "ground, with a round gold-and-black seal in the top left corner reading, on three "
        "lines, GARANTÍA / 90 DÍAS / DEVOLUCIÓN. "
        "Right half: three stacked pale-mint panels, each with a simple line-drawn teal "
        "icon above centred dark teal text. "
        "Panel one, an eye icon: Apoya la nitidez visual. "
        "Panel two, a pair of glasses icon: Pensado para la vista cansada. "
        "Panel three, a shield icon: Antioxidantes para la mácula."),

    # ORIGINAL: «2 sprays every morning — Start your day with clarity».
    # CAMBIADO: «claridad» prometia el resultado. Lo que si es verdad y ademas se siente en
    # el momento es el FRESCOR, que viene del mentol de la formula.
    'A2_modo_uso': ('3.jpg', BOTELLA, '1:1',
        "A woman in her sixties with her eyes closed, holding the small glass spray bottle "
        "up in front of her face, mid application, in her own home. Over the top left, a "
        "rounded white card containing: a large teal numeral 2, and beside it, on two "
        "lines, in dark teal — sprays cada mañana. "
        "Under the card, smaller dark grey text on two lines: Cierra los ojos y aplica a 10 "
        "cm. Sientes el frescor al instante."),

    # ORIGINAL: «90-DAY MONEY BACK GUARANTEE» + Ingredient Facts + los 3 pasos, y el tercer
    # paso decia «Enjoy Clear Vision All Day».
    # CAMBIADO: el tercer paso. Prometia vision clara todo el dia; ahora dice lo unico
    # comprobable, que es cuanto tarda. La tabla va con las cifras REALES de la etiqueta.
    'A3_ficha': ('8.jpg', BOTELLA, '1:1',
        "A solid dark teal panel, white type. At the top, centred in capitals: GARANTÍA DE "
        "90 DÍAS. Below it a white rounded table, dark teal type, headed INFORMACIÓN DEL "
        "PRODUCTO and under that, smaller, Contenido: 10 mL. The table has two columns "
        "headed INGREDIENTE and CANTIDAD, and these four rows: "
        "Luteína (de flor de caléndula) — 10 mcg; "
        "Extracto de flor de caléndula — 5 mg; "
        "Vitamina E (tocoferol) — 2 mg; "
        "Mentol — 0,5 mg. "
        "Under the table, small dark teal text: Otros ingredientes: agua purificada, "
        "glicerina, cloruro de sodio. "
        "The small glass spray bottle stands in the open teal space BELOW the white card, entirely clear of it — it must not overlap or touch the card or any of its text. "
        "Across the bottom third, three numbered steps side by side, each a large white "
        "numeral above a simple white line icon above white text: "
        "1, a bottle icon — Aplica 2 veces sobre los párpados cerrados. "
        "2, a closed-eye icon — Parpadea 5 veces. "
        "3, a clock icon — Listo, en 10 segundos."),

    # ORIGINAL: tabla Marca4 contra «Other Eye Capsules», con ticks y cruces y frases
    # como «faster acting» y «unverified — no independent testing».
    # CAMBIADO: fuera todo juicio sobre el producto ajeno y fuera «mas rapido». Se comparan
    # solo hechos de FORMATO, que es la ventaja real y no necesita adorno.
    'A4_comparativa': ('4.jpg', BOTELLA, '1:1',
        "Two cards side by side on an off-white ground. "
        "The left card is teal-bordered and headed, on two lines: Marca4 / spray "
        "ocular, with the small glass spray bottle above the heading; its four rows each "
        "start with a teal check mark: "
        "Se aplica sobre el párpado cerrado; Diez segundos al día; Cabe en la cartera; "
        "Apto con lentes de contacto. "
        "The right card is plain grey and headed, on two lines: Cápsulas / de luteína, with "
        "a plain grey capsule bottle above the heading; its four rows each start with a "
        "grey dot: "
        "Hay que tragarla; Se toma con las comidas; Frasco de 60 o 90 cápsulas; "
        "Puede costar tragarla."),

    # ORIGINAL: «ALL-IN-ONE MARCA4 EYE SPRAY» con cinco beneficios, entre ellos
    # «combats age-related vision decline» y «protects lens clarity».
    # CAMBIADO: los cinco pasan a ser lo que el frasco LLEVA y como se usa. Es la lista mas
    # aburrida y la unica que no hay que defender.
    'A5_todo_en_uno': ('6.jpg', BOTELLA, '1:1',
        "A pale mint panel. At the top left, in large dark teal type on three lines: "
        "Todo en un / solo frasco. Fine orange marigold flowers illustrated in the top "
        "right corner. Down the left, five rows, each a small teal line icon beside dark "
        "teal text: "
        "row one — Luteína de flor de caléndula. row two — Vitamina E antioxidante. row three "
        "— Frescor inmediato de mentol. row four — Apto con lentes de contacto. row five "
        "— Un solo paso, en la mañana. Each row shows only its own words, with no "
        "punctuation at the end. "
        "On the right, the small glass spray bottle standing, taking the full height."),
}

# --------------------------------------------------------------------------------
# FUERA DEL LOTE, Y NO POR PEREZA. Son las tres piezas de la PDP original que no se
# pueden adaptar sin afirmar algo que no es nuestro:
#
#   2.jpg  «SEE VISIBLE CHANGE IN JUST 4 WEEKS» + antes/despues de una senora
#          -> plazo con resultado prometido. Es el equivalente de los mmHg del ajo.
#   5.png  «JOIN THE MARCA4 FAMILY — 100,000+ SATISFIED CUSTOMERS», doce caras
#          -> no tenemos ni un cliente en Chile. Es prueba social inventada.
#   7.png  el testimonio de «Patricia, 73 — Verified Customer»
#          -> persona inventada con reseña verificada falsa.
#
# Las tres se pueden hacer el dia que haya con que respaldarlas. La estructura de las tres
# es buena; lo que falta es el hecho.
# --------------------------------------------------------------------------------


def a_png(ruta):
    """El CLI de Higgsfield NO sabe subir .jpg: la subida a S3 muere con
    `SignatureDoesNotMatch` y el comando sale con codigo 3 sin generar nada. Con PNG
    funciona. Asi que cualquier referencia .jpg se convierte antes, una sola vez."""
    if not ruta.lower().endswith(('.jpg', '.jpeg')):
        return ruta
    from PIL import Image
    cache = os.path.join(os.path.dirname(ruta), '_png')
    os.makedirs(cache, exist_ok=True)
    destino = os.path.join(cache, os.path.splitext(os.path.basename(ruta))[0] + '.png')
    if not os.path.exists(destino):
        Image.open(ruta).convert('RGB').save(destino)
    return destino


def tira(nombre):
    orig, segunda, aspect, cuerpo = PIEZAS[nombre]
    os.makedirs(DEST, exist_ok=True)
    salida = os.path.join(DEST, '%s.png' % nombre)
    cmd = [HF, 'generate', 'create', 'nano_banana_2', '--prompt', cuerpo + COMUN,
           '--image', a_png(os.path.join(REF, orig)),
           '--image', os.path.abspath(segunda),
           '--aspect_ratio', aspect, '--resolution', '2k',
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
        urls = re.findall(r'https://\S+?hf_\d+_[0-9a-f-]+\.png', r.stdout)
        u = urls[-1] if urls else None       # la ULTIMA: las primeras son las de entrada
    if not u:
        return nombre, 'SIN IMAGEN: %s' % (r.stderr or r.stdout)[-150:]
    urllib.request.urlretrieve(u, salida)
    return nombre, 'ok %d KB' % (os.path.getsize(salida) // 1024)


if __name__ == '__main__':
    # En serie: dos rutas locales en paralelo mezclan el progreso de subida con el JSON.
    for n in ([a for a in sys.argv[1:] if not a.startswith('-')] or list(PIEZAS)):
        print('%-16s %s' % tira(n))

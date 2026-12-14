# -*- coding: utf-8 -*-
"""TRADUCCION FIEL de la PDP de ejemplo.com al espanol, con NUESTRO envase.

QUE ES ESTO Y EN QUE SE DIFERENCIA DE `_adapta_pdp.py`
  `_adapta_pdp.py` reescribia los claims que en espanol no podemos sostener. Este NO:
  traduce el original **palabra por palabra**, claims incluidos. Es material EN BRUTO
  para que el equipo de compliance estudie el producto y edite despues. Decision del
  usuario, y por eso las dos versiones conviven: la adaptada sigue en `assets/pdp_es/`
  y esta va a `assets/pdp_es_fiel/`.

  Nadie debe publicar lo de `pdp_es_fiel/` sin que compliance pase por encima. Lo que
  contiene, y esta ahi a proposito: plazos con resultado prometido (4 semanas), cifras de
  clientes que no son nuestras, un testimonio con nombre y edad, y afirmaciones sobre
  enfermedad (DMAE, cataratas).

LO UNICO QUE NO SE TRADUCE, Y NO ES CRITERIO MIO
  El sello **FDA Registered Facility** de la pieza T6. Es el logotipo de un organismo real
  y extranjero: reproducirlo es la misma trampa que saco un logo del NHS en el ajo, y por
  eso la prohibicion de marcas de organizaciones reales vive en el VETO de la casa. Ademas
  en Chile no significa nada. El resto de esa pieza va integro.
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
DEST = os.path.join(RAIZ, 'assets', 'pdp_es_fiel')
PACK = os.path.join(RAIZ, 'assets', 'mockup', 'VP_PACK_duo_3q.png')
BOTELLA = os.path.join(RAIZ, 'assets', 'mockup', 'MOCKUP.png')

COMUN = (
    " Reproduce the FIRST image as faithfully as you can — the same layout, the same grid, "
    "the same colours, the same photographs, the same icons, the same proportions and the "
    "same visual style — changing ONLY two things: every piece of text becomes the Spanish "
    "given above, and any product shown becomes the product in the SECOND image, "
    "reproduced exactly (dark teal label reading Marca3, Marca4, SPRAY OCULAR DE "
    "LUTEÍNA, with the woman's green eyes). "
    "This is a straight translation: do not add, remove, reorder or reword anything else. "
    "SPELLING IS CRITICAL — reproduce every Spanish word letter by letter with its exact "
    "accents, including every acute accent on LUTEÍNA and Luteína, on the label, on the box "
    "and in the body text alike. Write ONLY the Spanish text given. NO English text anywhere "
    "in the image. Do not invent extra words, figures, seals, badges or logos. "
    "Nothing may cover or cut off any word: keep the bottle, the box and every illustration "
    "clear of the text."
)

PIEZAS = {
    # 1_754...png — packshot + tres beneficios + sello de garantia.
    'T1_beneficios': ('1_754ee987-e0fe-4229-bbd4-a20c2b70785e.png', PACK, '1:1',
        "The gold and black round seal reads, on three lines: DEVOLUCIÓN / 90 DÍAS / "
        "GARANTÍA. "
        "The three stacked panels on the right read, from top to bottom: "
        "Visión más nítida. / Reduce la dependencia de los lentes. / Frena el avance de la "
        "DMAE y las cataratas."),

    # 2.jpg — antes/despues a cuatro semanas.
    'T2_antes_despues': ('2.jpg', BOTELLA, '1:1',
        "The headline, on two lines, reads: VE UN CAMBIO VISIBLE / EN SOLO 4 SEMANAS. "
        "The label under the left photograph reads, in red capitals: ANTES. "
        "The label under the right photograph reads, in dark teal capitals: DESPUÉS. "
        "Keep both photographs exactly as they are — the left one black and white, the "
        "right one in warm colour."),

    # 3.jpg — la rutina de la mañana.
    'T3_rutina': ('3.jpg', BOTELLA, '1:1',
        "The card reads: a large numeral 2, then sprays cada mañana. "
        "Under it, in bold: Empieza tu día con claridad. "
        "Under that, in smaller text: Cierra los ojos, aplica desde 10 cm y siéntelo actuar "
        "al instante."),

    # 4.jpg — la tabla contra las capsulas.
    'T4_comparativa': ('4.jpg', BOTELLA, '1:1',
        "The small white pill above the left heading reads Marca4. "
        "The left heading reads, on two lines: Marca4 / Spray Ocular de Luteína. "
        "Its five green-tick rows read: "
        "Se absorbe directamente a través del párpado: actúa más rápido. / "
        "Fácil de llevar: cabe en tu bolsillo. / "
        "Garantía de devolución de 90 días: cero riesgo. / "
        "Fórmula con respaldo clínico. / "
        "Testeada y verificada por laboratorio externo. "
        "The right heading reads, on two lines: Otras cápsulas / para los ojos. "
        "Its five red-cross rows read: "
        "Deben digerirse primero: más lentas y menos efectivas. / "
        "Frascos voluminosos, incómodos de llevar a diario. / "
        "Pagas el precio completo sin ninguna protección. / "
        "Sin respaldo clínico en los ingredientes. / "
        "Sin verificar: sin pruebas independientes."),

    # 5_e677...png — la grilla de doce clientes.
    'T5_familia': ('5_e677905e-4ce4-480b-947f-d29642f4f528.png', BOTELLA, '1:1',
        "The headline band at the top reads, on two lines: ÚNETE A LA FAMILIA MARCA4 / "
        "MÁS DE 100.000 CLIENTES SATISFECHOS. "
        "Keep the grid of twelve photographs of older people holding the bottle exactly as "
        "it is, same people, same poses, same rooms."),

    # 6.jpg — todo en uno. Aqui es donde NO va el sello FDA.
    'T6_todo_en_uno': ('6.jpg', BOTELLA, '1:1',
        "The headline, on three lines, reads: SPRAY OCULAR / MARCA4 / TODO EN UNO. "
        "The five icon rows read: "
        "COMBATE EL DETERIORO VISUAL POR LA EDAD / "
        "APOYA LA SALUD MACULAR A LARGO PLAZO / "
        "PROTEGE LA CLARIDAD Y EL ENFOQUE DEL CRISTALINO / "
        "MEJORA LA NITIDEZ VISUAL / "
        "FÓRMULA COMPLETA PARA EL CUIDADO TOTAL DEL OJO. "
        "Keep the marigold, aloe and herb illustration in the top right. "
        "IMPORTANT: leave the bottom right corner empty — do NOT reproduce the FDA badge or "
        "any other regulator, certification or organisation logo."),

    # 7_4d48...png — el testimonio.
    'T7_testimonio': ('7_4d48a3d6-8000-4083-829d-8a6b95fa9865.png', BOTELLA, '1:1',
        "Keep the five stars and the photograph of the grey-haired woman holding the bottle "
        "exactly as they are. The quotation reads: "
        "«Mi vista se puso tan mala que no podía leer mi propia lista del supermercado ni "
        "manejar a la iglesia el domingo. Dependía de mi marido para todo. Era humillante. "
        "Cuatro semanas con Marca4: manejé sola hasta el supermercado. Leí las etiquetas "
        "sin lentes. Por fin volví a sentirme yo misma.» "
        "Under the quotation, in bold: Patricia, 73. "
        "Under that, beside a small blue verified tick: Cliente verificada."),

    # 8.jpg — la ficha tecnica y los tres pasos.
    'T8_ficha': ('8.jpg', BOTELLA, '1:1',
        "The top line reads, in capitals: GARANTÍA DE DEVOLUCIÓN DE 90 DÍAS. "
        "The white card is headed INFORMACIÓN DE INGREDIENTES and under it, smaller: "
        "Volumen por envase: 10 ml. "
        "Its two column headings read INGREDIENTES ACTIVOS and CANTIDAD POR DOSIS. "
        "Its four rows read: "
        "Luteína (de extracto de flor de caléndula) — 10 mcg; "
        "Extracto de flor de Calendula Officinalis — 5 mg; "
        "Vitamina E (tocoferol) — 2 mg; "
        "Mentol — 0,5 mg. "
        "Under the table, small: Valor diario no establecido. "
        "The three numbered steps read: "
        "1 — Aplica dos veces sobre los párpados cerrados. "
        "2 — Parpadea 5 veces. "
        "3 — Disfruta una visión clara todo el día. "
        "The small print across the bottom reads: Otros ingredientes: agua purificada, "
        "glicerina, cloruro de sodio. Libre de: esteroides, parabenos, conservantes "
        "artificiales. Mantener fuera del alcance de los niños. Conservar en un lugar "
        "fresco y seco."),
}


def a_png(ruta):
    """El CLI de Higgsfield NO sabe subir .jpg: la subida a S3 muere con
    `SignatureDoesNotMatch` y el comando sale con codigo 3 sin generar nada."""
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
    for n in ([a for a in sys.argv[1:] if not a.startswith('-')] or list(PIEZAS)):
        print('%-18s %s' % tira(n))

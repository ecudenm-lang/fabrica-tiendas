# -*- coding: utf-8 -*-
"""LA GALERIA DE PDP de Marca4 — el prompt va como JSON ESTRUCTURADO.

POR QUE JSON Y NO PROSA
  El generador anterior mandaba un parrafo de 4.000 caracteres y el modelo se comia
  instrucciones enteras: volvia el banner del e-book en ingles, repetia el texto dentro de
  un sello, dejaba una mano cortada en el borde. En prosa larga todo pesa lo mismo y no hay
  forma de decir «esto es una lista cerrada».

  En JSON cada cosa esta en su campo, las listas son listas y las prohibiciones son un
  array aparte. El modelo lo lee como una especificacion, no como una descripcion.

ESTRUCTURA, Y EL ORDEN IMPORTA
  canvas -> brand -> product -> layout -> typography -> finish -> forbidden
  Lo que MAS falla va en `forbidden`, que se lee al final y queda fresco.

EL ENVASE
  El de MEXICO (`assets/mockup_mx/`), porque es el que ensenan los 53 videos y esos no se
  pueden reetiquetar. La PDP se adapta al envase, nunca al reves.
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
AJO = os.path.join(RAIZ, 'assets', 'ref_ajo')
DEST = os.path.join(RAIZ, 'assets', 'galeria_vp')
BOTELLA = os.path.join(RAIZ, 'assets', 'mockup_mx', 'MX_frasco.png')
PACK = os.path.join(RAIZ, 'assets', 'mockup_mx', 'MX_duo.png')

# ── LO QUE COMPARTEN LAS OCHO ────────────────────────────────────────────────────
BASE = {
    "task": "Rebuild the FIRST reference image as a premium e-commerce product-gallery "
            "panel, keeping its layout and grid, replacing its product with ours and its "
            "text with the Spanish given below.",
    "canvas": {
        "aspect": "1:1",
        "background": "clean white with the faintest paper texture and a soft vignette",
        "rule": "the background is ONE continuous colour behind everything — never a "
                "coloured rectangle or panel sitting behind the product and cutting the "
                "picture in half",
    },
    "brand": {
        "name": "Marca4",
        "palette": {
            "primary": "deep emerald green, taken from the product label",
            "ground": "white",
            "accent": "calendula orange, used sparingly",
        },
        "note": "the brand name Marca3 does not exist here and must never appear",
    },
    "product": {
        "what": "a slim 10 mL clear glass pump-spray bottle with a white pump head and a "
                "brushed silver collar, plus its tall narrow carton",
        "label_bottle": ["Marca4", "the exact same photograph as in the reference: a womans face seen in three-quarter profile, lit from the side, one luminous green eye catching the light against the dark green ground — never a different face, never eyes seen straight on, never pale or blue eyes",
                         "SPRAY DE PROTECCION OCULAR"],
        "label_box": ["SPRAY DE PROTECCIÓN OCULAR", "ALIVIO RÁPIDO Y DURADERO",
                      "Refresca y Protege", "the same three-quarter profile face with the luminous green eye", "Marca4",
                      "Compatible con lentes de contacto", "10ml", "Contenido neto"],
        "fidelity": "copy both labels from the reference image exactly — same wording, same photograph, same deep emerald ground on the carton from top to bottom. The carton is solid dark green all over; never a white or pale upper section",
        "scale_in_packshots": "THE HERO — fills roughly 55 to 60 percent of the picture "
                              "height, everything else arranged around it",
        "scale_with_people": "true size — small enough to sit between a thumb and two "
                             "fingers, never bigger than the hand holding it, never bigger "
                             "than a person's head",
    },
    "finish": [
        "a soft mirror reflection of the pack on the surface below it, fading out",
        "real photographic calendula blooms and leaves in the extreme foreground, "
        "overlapping the base of the pack and breaking its outline — in front, not behind",
        "a soft grounded contact shadow under the pack",
        "benefit blocks floating on the white with hairline rules between them, not sitting "
        "in filled boxes",
        "round seals: a fine double-ring circle containing ONLY its icon, with its caption set "
        "in straight horizontal type UNDERNEATH the circle. No text of any kind runs around "
        "the ring itself",
        "large finely drawn line icons in the brand green, generously spaced",
        "heavy, tightly set type with clear jumps between levels",
        "studio product lighting: soft key light, a highlight down the glass, a faint "
        "reflection on the surface",
    ],
    "botanical": {
        "species": "Calendula officinalis — a flat open daisy-like bloom with slim orange "
                   "petals in one or two rows around a darker centre, on a thin stem with "
                   "slender leaves",
        "never": "the dense ball-shaped pompom of a Tagetes marigold",
        "amount": "one or two sprigs as a quiet accent, never a scatter across the picture",
    },
    "typography": {
        "language": "Chilean Spanish only",
        "rule": "reproduce every word letter by letter with its exact accents; write only "
                "the text listed; invent no extra wording",
    },
    "forbidden": [
        "any English text anywhere in the image",
        "the free-ebook banner, the book cover or any element carried over from the garlic "
        "template",
        "any fact belonging to the garlic product: ageing in months, milligrams of extract, "
        "softgels, a 60-day guarantee",
        "icons carried over from the garlic template: the GMO mark, the LDL cholesterol "
        "drop, the heart-rate line, the capsule, the immunity shield",
        "curving any text around a seal ring, and above all writing the same caption twice in one seal",
        "two different seals sharing the same icon",
        "a laboratory flask on a seal that states a volume",
        "a cropped hand, arm or object floating at the edge with nothing attached to it",
        "a flower cropped against the edge of the frame",
        "anything overlapping or cutting off a word",
        "anyone bringing the product to their mouth — it is sprayed on the closed eyelid",
        "invented figures, percentages, seals or logos of real organisations",
    ],
}


def pieza(ref, segunda, layout):
    d = dict(BASE)
    d["layout"] = layout
    # SIN indent y en UNA linea: un salto de linea crudo dentro del prompt lo rompe al
    # pasarlo por argv en Windows — es lo que ya mato a los cuatro HERO del otro generador.
    # Y con un PREFIJO de texto delante: si el prompt empieza por la llave de apertura,
    # la API devuelve HTTP 500 sin mas. Aislado con control — el mismo JSON precedido de
    # una frase pasa a la primera, y el mismo JSON solo revienta siempre.
    return ref, segunda, ('Follow this image specification exactly: '
                          + json.dumps(d, ensure_ascii=False, separators=(', ', ': ')))


PIEZAS = {
    'G1_hero': pieza('ajo_01_bz_gal_uk_1_v2_e5ad6c10-a2aa.png', PACK, {
        "top_band": {"shape": "one rounded band in deep emerald green across most of the "
                              "width", "text": "Marca4 · Spray de protección ocular",
                     "note": "nothing else inside the band — no book, no second badge"},
        "top_right": {"shape": "round double-ring seal with a dotted inner ring",
                      "text": ["GARANTÍA", "90 DÍAS"]},
        "centre": {"content": "our bottle and our box together, standing large directly on "
                              "the white ground, with contact shadow and mirror reflection"},
        "left_column": {"style": "three large line icons, each above its caption, separated "
                                 "by hairline rules; every icon is different from the other two",
                        "items": [{"text": "SIN ESTEROIDES", "icon": "a crossed-out syringe"},
                                  {"text": "SIN PARABENOS", "icon": "a crossed-out flask"},
                                  {"text": "SIN CONSERVANTES", "icon": "a crossed-out droplet"}]},
        "right_column": {"style": "a panel outlined with a thin green rule, three line icons "
                                  "each above its caption",
                         "items": [{"text": "Visión más nítida", "icon": "an open eye with a small sparkle"},
                                   {"text": "Salud macular", "icon": "an eye inside a shield"},
                                   {"text": "Compatible con lentes de contacto", "icon": "a pair of spectacles"}]},
    }),

    'G2_beneficios': pieza('ajo_02_bz_gal_uk_2_432aa138-962b-44.png', BOTELLA, {
        "heading": {"shape": "rounded banner in deep emerald green", "text": "Beneficios clave"},
        "rows": {"style": "six rows, each a line icon beside its text",
                 "items": ["Combate el deterioro visual por la edad",
                           "Apoya la salud macular a largo plazo",
                           "Protege la claridad y el enfoque del cristalino",
                           "Mejora la nitidez visual",
                           "Reduce la dependencia de los lentes",
                           "Fórmula completa para el cuidado total del ojo"]},
        "right": {"content": "a Chilean man in his late sixties holding our bottle at its "
                             "true small size, smiling at the camera"},
    }),

    'G3_calidad': pieza('ajo_03_bz_gal_uk_3_4565074e-6c10-4f.png', BOTELLA, {
        "heading": {"text": ["Calidad de confianza", "Beneficios probados.",
                             "Querido por todos."]},
        "review_card": {"stars": 5,
                        "text": "«Cuatro semanas con Marca4 y volví a leer las etiquetas "
                                "sin lentes. Por fin me siento yo mismo otra vez.»"},
        "hero_photo": {"content": "a Chilean man of about seventy with a white beard at home, holding our small "
                                  "bottle in one hand at TRUE SIZE, smiling at the camera"},
        "photo_row": {"count": 3,
                      "people": ["a Chilean woman of about sixty-five with short grey hair, in a kitchen",
                                 "a Chilean woman of about seventy-five with white hair and earrings, in a conservatory",
                                 "a Chilean man of about sixty with dark hair and glasses, in a study"],
                      "content": "each in their own home, each simply holding our small bottle at true size",
                      "note": "three different people, and none of them is the man in the large photo above; nobody raises a hand to their face or mouth"},
        "no_extra_pack": "no separate carton or bottle stands beside the photographs — the product appears ONLY inside the photos, held by the people. Never put a persons face on the packaging: the label always carries the reference photograph and nothing else", "bottom_row": {"style": "exactly five large line icons separated by hairline rules, "
                                "each with one caption below",
                       "items": ["Salud ocular", "Protección diaria", "Fácil aplicación",
                                 "Sin gotas", "Compatible con lentes"],
                       "note": "exactly these five and no sixth"},
    }),

    'G4_uso': pieza('ajo_04_bz_garlic_4.png', BOTELLA, {
        "heading": {"text": ["Solo DOS", "sprays al día"]},
        "curved_text": {"text": "Fácil de aplicar", "placement": "arcing up the left side"},
        "centre": {"content": "a hand holding our small bottle between thumb and fingers, a "
                              "fine mist coming from the nozzle, clean empty space around it"},
        "bottom_strip": {"shape": "solid deep emerald green band across the full width",
                         "text": "Diez segundos cada mañana, sobre el párpado cerrado"},
        "note": "no column of extra icons down the side — the picture is the hand and the "
                "mist, nothing more",
    }),

    'G5_activo': pieza('ajo_05_bz_gal_uk_5_3414eb75-9e99-4c.png', BOTELLA, {
        "heading": {"text": ["LUTEÍNA de flor de caléndula", "Con vitamina E"]},
        "centre": {"content": "our bottle and box on a bare wooden board, one calendula "
                              "sprig laid to one side and nothing else"},
        "boxes": {"count": 4, "style": "floating on the white with a thin green outline",
                  "items": ["Luteína de flor de caléndula, 10 mcg",
                            "Extracto de caléndula y vitamina E",
                            "Se aplica sobre el párpado cerrado",
                            "Mentol, para un frescor inmediato"]},
        "seals": {"count": 4, "items": ["Sin parabenos", "Sin esteroides", "Uso tópico",
                                        "Compatible con lentes"],
                  "note": "exactly these four; never Sin Gluten, never Alta Potencia, never "
                          "OGM — those belong to the garlic supplement"},
        "volume": "the pack shows 10ml, never 30 ml or any other volume",
    }),

    'G6_formula': pieza('ajo_06_bz_gal_uk_6_04352010-b824-4d.png', BOTELLA, {
        "heading": {"text": ["Fórmula limpia", "en la que puedes confiar"]},
        "dotted_line": {"style": "four labelled seals hanging from a dotted line",
                        "items": ["SIN esteroides", "SIN parabenos",
                                  "SIN conservantes artificiales",
                                  "Fórmula con control de calidad"]},
        "handwritten": {"text": "Cuidado diario sin esfuerzo", "placement": "curved, top right"},
        "hand": {"content": "an open hand holding our small bottle at true size"},
        "note": "those four are the only seals — no extra row of badges along the bottom",
    }),

    'G7_ficha': pieza('ajo_07_bz_gal_uk_7_db806042-b49c-43.png', BOTELLA, {
        "heading": {"text": "Información del producto"},
        "table": {"title": "LUTEÍNA CON EXTRACTO DE CALÉNDULA",
                  "header_rows": [["Volumen por envase", "10 mL"],
                                  ["Aplicaciones por envase", "60"]],
                  "column_header": "Cantidad por dosis",
                  "rows": [["Luteína (de flor de caléndula)", "10 mcg"],
                           ["Extracto de flor de caléndula", "5 mg"],
                           ["Vitamina E (tocoferol)", "2 mg"],
                           ["Mentol", "0,5 mg"]],
                  "footnote": "*Valor diario no establecido.",
                  "alignment": "every value flush to the same right margin"},
        "use_icons": {"count": 3, "items": ["Aplica 2 sprays", "Sobre el párpado cerrado",
                                            "Una vez al día"]},
        "notes": [{"title": "Conservación:",
                   "text": "Mantener fuera del alcance de los niños. Conservar en un lugar "
                           "fresco y seco."},
                  {"title": "Otros ingredientes:",
                   "text": "Agua purificada, glicerina, cloruro de sodio."}],
        "seals": {"count": 5, "style": "fine double-ring stamps, each caption written ONCE "
                                       "curved along the top only",
                  "items": [{"text": "SIN PARABENOS", "icon": "a crossed-out flask"},
                            {"text": "SIN ESTEROIDES", "icon": "a crossed-out syringe"},
                            {"text": "COMPATIBLE CON LENTES", "icon": "a pair of glasses"},
                            {"text": "USO TÓPICO", "icon": "an eye"},
                            {"text": "10 mL", "icon": "a small spray bottle"}],
                  "note": "no caption appears twice inside its own seal, and no two seals "
                          "share an icon"},
        "right": {"content": "our box and bottle standing on a plain plinth on the white "
                             "ground, with one calendula sprig",
                  "note": "no blurred room behind them, and no cropped hand anywhere"},
    }),

    'G8_comparativa': pieza('ajo_08_bz_gal_uk_8_5a91ff05-b974-45.png', BOTELLA, {
        "left_card": {"colour": "deep emerald green", "pill": "Marca4",
                      "heading": ["Marca4", "Spray ocular de luteína"],
                      "product": "our bottle standing above the heading, breaking above the "
                                 "card's top edge",
                      "marks": "solid filled green circles with a white tick",
                      "rows": ["Se aplica sobre el párpado cerrado", "Sin tragar nada",
                               "Diez segundos al día", "Cabe en la cartera"]},
        "right_card": {"colour": "pale grey", "heading": ["Otros suplementos", "para la vista"],
                       "product": "a plain unbranded grey capsule bottle, never a pouch",
                       "marks": "solid filled red circles with a white cross",
                       "rows": ["Hay que tragarlas", "Se toman con las comidas",
                                "Frascos voluminosos", "Pueden costar de tragar"]},
    }),
}


def a_png(ruta):
    """El CLI de Higgsfield no sabe subir .jpg: muere con SignatureDoesNotMatch."""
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
    orig, segunda, prompt = PIEZAS[nombre]
    os.makedirs(DEST, exist_ok=True)
    salida = os.path.join(DEST, '%s.png' % nombre)
    cmd = [HF, 'generate', 'create', 'nano_banana_2', '--prompt', prompt,
           '--image', a_png(os.path.join(AJO, orig)),
           '--image', os.path.abspath(segunda),
           '--aspect_ratio', '1:1', '--resolution', '2k',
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
        # El nombre es hf_<fecha>_<hora>_<uuid>.png — dos grupos de digitos antes del uuid.
        urls = re.findall(r'https://\S+?/hf_[\w-]+\.png', r.stdout)
        u = urls[-1] if urls else None
    if not u:
        return nombre, 'SIN IMAGEN: %s' % (r.stderr or r.stdout)[-140:]
    urllib.request.urlretrieve(u, salida)
    return nombre, 'ok %d KB' % (os.path.getsize(salida) // 1024)


if __name__ == '__main__':
    for n in ([a for a in sys.argv[1:] if not a.startswith('-')] or list(PIEZAS)):
        print('%-16s %s' % tira(n))

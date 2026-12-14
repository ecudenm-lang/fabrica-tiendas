# -*- coding: utf-8 -*-
"""LA GALERIA DE PDP de Marca4, sobre el template de la PDP del AJO.

POR QUE ESTE TEMPLATE Y NO EL DE getmarca4
  El del original es pobre: paneles verde claro, iconos repetidos, jerarquia plana. El de
  la PDP del ajo —`marca3-aged-garlic-extract`, bajado a `assets/ref_ajo/`— es el de
  la casa y esta mucho mejor resuelto: tipografia con peso y contraste, un color de marca
  que manda, el envase siempre protagonista, y cada pieza con UN trabajo.

COMO
  Dos referencias por pieza: la pieza del AJO (de ahi salen retícula, jerarquia, densidad
  y estilo) y NUESTRO ENVASE ya congelado (de ahi sale el producto). Es la misma tecnica
  con la que se hizo la caja: la forma se copia, la identidad se impone.

LO QUE CAMBIA AL PORTAR EL MOLDE, Y ES TODO LO QUE CAMBIA
  · el **granate** `#7D282B` del ajo pasa a ser el **teal** del envase;
  · los **bulbos y dientes de ajo** pasan a ser **cabezas de calendula y petalos naranjas**;
  · el **pouch** pasa a ser **la botella de 10 mL**, y en la pieza hero tambien la caja;
  · las **capsulas ambar** pasan a ser el **spray**, porque el gesto del producto es otro.
  La estructura, el numero de bloques y el ritmo NO se tocan: es lo que hace bueno al molde.

EL MENSAJE
  Es el del vendedor original, traducido, igual que en `_traduce_pdp.py`: material en bruto
  para que compliance estudie el producto y edite. Decision del usuario.

  Lo unico que no se porta del ajo son sus VERDADES, que no son las nuestras: nada de
  «24 meses envejecido», «7500 mg», «una softgel al dia» ni la garantia de 60 dias. Aqui
  son 10 mL, dos sprays y 90 dias. Y el sello **FDA** del original no se reproduce nunca:
  es el logotipo de un organismo real.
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
# EL ENVASE MAESTRO es el de MEXICO, recortado de la pieza 1 de `fotos_mx`. Decision del
# usuario, y la razon es fuerte: los 53 VIDEOS ensenan ese frasco y no se pueden reetiquetar.
# Si el envase de la PDP no coincide con el de los videos, el comprador ve dos productos.
BOTELLA = os.path.join(RAIZ, 'assets', 'mockup_mx', 'MX_frasco.png')
PACK = os.path.join(RAIZ, 'assets', 'mockup_mx', 'MX_duo.png')

COMUN = (
    " Keep the LAYOUT, the grid, the proportions, the type hierarchy, the density and the "
    "graphic style of the FIRST image exactly — this is the template. Change only three "
    "things: (a) the product becomes the one in the SECOND image, reproduced exactly, "
    "(b) the deep maroon brand colour becomes the same DEEP EMERALD GREEN-TEAL as our label, on a clean "
    "WHITE ground, and (c) all text becomes the Spanish given above. "
    # DIRECCION DE ARTE, y es correccion del usuario sobre la primera tanda:
    #   «menos flores, mas cosas modernas... hay que ADAPTAR EL PRODUCTO A LAS FOTOS».
    # El ajo puede alfombrar la pieza de bulbos porque el ajo ES el ingrediente y todo el
    # mundo sabe que tamano tiene. La calendula no: puesta en cantidad se come la pieza y
    # la deja con aire de herboristeria. Va como ACENTO, no como fondo.
    "The garlic bulbs, cloves and amber capsules of the template are NOT replaced one for "
    "one by flowers. Use at most one or two small marigold sprigs as a quiet accent in a "
    "corner, or none at all — never a scatter of flower heads and petals across the "
    "picture, never flowers behind or around the product. What fills the space instead is "
    "clean empty white, calm geometry and generous margins. "
    # LA ESPECIE hay que nombrarla: sin esto la mitad de la primera tanda salio con
    # TAGETES (el pompon denso de cempasuchil), que no es la flor de la etiqueta.
    "When a flower does appear it is a true CALENDULA OFFICINALIS: a flat, open, "
    "daisy-like bloom with slim orange petals in one or two rows around a visible darker "
    "centre, on a thin stem with slender green leaves. NEVER the dense ball-shaped pompom "
    "of a Tagetes marigold. "
    # ACABADO PREMIUM, y es la segunda correccion del usuario: «sigue estando muy plano».
    # Lo que tienen los originales del ajo y a nosotros nos faltaba, mirado uno por uno:
    "PREMIUM FINISH — this must NOT look flat. Build depth the way the template does: "
    "(1) the white ground carries the faintest paper texture and a soft vignette, "
    "never a dead flat fill; "
    "(2) the coloured cards and panels have a faint texture of their own, softly rounded "
    "corners and a real drop shadow that lifts them off the background; "
    "(3) the product BREAKS OUT of its panel — it stands taller than the card behind it and "
    "overlaps its top edge, which is what gives the picture layers; "
    "(4) a couple of out-of-focus elements sit in the extreme foreground corners, blurred "
    "into bokeh, so the picture has real depth of field; "
    "(5) the product is lit like a studio product shot: soft directional key light, a gentle "
    "highlight down the glass, a contact shadow and a faint reflection on the surface; "
    "(6) benefit icons are LARGE, finely drawn line icons in the brand colour, generously "
    "spaced and separated by hairline horizontal rules — not small filled blobs. Only ticks "
    "and crosses inside comparison rows are solid filled circles; "
    "(7) type is heavy, tightly set and confident, with clear size jumps between levels. "
    "Rich, tactile, premium pharmacy advertising — the kind of finish a brand pays a studio "
    "for. Modern and uncluttered, but never flat. "
    # LA ESCALA, que es de donde venia el efecto raro: el frasco es diminuto y salia como
    # si fuera un bote de suplemento.
    "THE PRODUCT IS THE HERO. In the template the pack fills roughly 55 to 60 percent of "
    "the picture height and everything else is arranged around it. Ours must do the same: "
    "big, centred, commanding, sharply lit. Its proportions stay true — a slim 10 mL glass "
    "pump-spray bottle, never a fat tub and never a pouch — but it is photographed LARGE, "
    "the way a brand shoots its own hero shot. "
    # PERO la regla del heroe vale para el PACKSHOT, no para una foto con gente: en la
    # tanda anterior el frasco salio mas grande que la cabeza del hombre que lo sostiene.
    "THAT RULE APPLIES ONLY TO PACKSHOTS. Inside any photograph of a real person the "
    "bottle returns to its true size — a small 10 mL bottle held between a thumb and two "
    "fingers, never larger than the hand that holds it and never larger than their head. "
    # OJO: aqui ponia «The label must read EXACTLY: Marca3...» y el modelo IMPRIMIO la
    # palabra EXACTLY en la etiqueta y en la caja («EXACTLY: Marca3»). Una instruccion en
    # mayusculas seguida de dos puntos y del texto se lee como parte del texto. Se reformula
    # sin la palabra y sin los dos puntos.
    "Copy the label from the reference image without changing a letter. The bottle reads "
    "Marca4 as one word with a capital V and a capital P, then a close-up of a face "
    "with green eyes, then SPRAY DE PROTECCION OCULAR. The box reads SPRAY DE PROTECCIÓN "
    "OCULAR, then ALIVIO RÁPIDO Y DURADERO, then Refresca y Protege, then the same face, "
    "then Marca4, then Compatible con lentes de contacto, and along the bottom strip "
    "10ml and Contenido neto. No other word appears on the label or on the box, and the "
    "brand name Marca3 does NOT appear anywhere. "
    "SPELLING IS CRITICAL: every Spanish word letter by letter with its exact accents, "
    "every Luteína and LUTEÍNA accented in the surrounding design. NO English anywhere in the image. Write only the "
    "Spanish text listed — do not invent extra wording. Nothing may cover or crop any word. "
    # Coherencia de producto, no compliance: las verdades del ajo no son las nuestras y un
    # «24 meses» o un «7500 mg» colado aqui es sencillamente otro producto.
    "Do not carry over the garlic product's own facts: no ageing in months, no milligram "
    "figure of extract, no softgels, no 60-day guarantee. "
    # Lo que la referencia NO arregla hay que NOMBRARLO. La primera tanda salio con los
    # ICONOS del ajo intactos: un GMO junto a «SIN ESTEROIDES», un LDL de colesterol junto
    # a «Apoya la salud macular», y una senora llevandose una capsula a la boca. El molde
    # se copia, pero los simbolos del producto viejo hay que echarlos uno por uno.
    "AND THE ICONS: every icon must match the words beside it and must belong to EYE care, "
    "never to the garlic product. Do NOT reuse the GMO icon, the LDL cholesterol drop, the "
    "heart-rate icon, the capsule or the immunity icon from the template. Use "
    "large finely drawn line icons in the brand green that fit each line: an eye, an eye in a shield, a pair of glasses, "
    "a spray bottle, a closed eye, an eyedropper crossed out, a leaf, a microscope, a "
    "flask crossed out, a clock. Where the piece text names the icon for a line, use "
    "exactly that icon; a crossed-out symbol may only sit beside a line that begins with "
    "SIN — never a leaf or a plain flask on a SIN line. "
    # A escala real la etiqueta chica no siempre cabe: mejor girada que garabateada.
    "Wherever the bottle appears too small for its label lettering to render cleanly, "
    "angle the bottle so the label turns away and reads as plain teal — never scribble "
    "pretend half-letters. "
    "Nobody in the picture swallows, holds or brings anything to their mouth: this product "
    "is sprayed onto the closed eyelid, never taken by mouth. "
    # ── LO QUE HACE PREMIUM AL ORIGINAL, mirado elemento por elemento sobre `ajo_01` ──
    # Estas cinco cosas las tiene el molde del ajo y a nosotros nos faltaban todas.
    "FIVE THINGS THE TEMPLATE DOES THAT MAKE IT LOOK EXPENSIVE, and all five are required: "
    "(a) a soft MIRROR REFLECTION of the pack on the surface below it, fading out, with the "
    "lettering faintly legible upside down in it; "
    "(b) real photographic INGREDIENTS in the extreme foreground, overlapping the base of "
    "the pack and breaking its outline — a couple of calendula blooms and a sprig of leaves "
    "sitting in front of it, not behind it; "
    "(c) the pack casting a soft grounded shadow on a plain white ground — the ground is ONE "
    "continuous colour behind everything, never a coloured rectangle or panel sitting behind "
    "the product and cutting the picture in half; "
    "(d) side benefit blocks with generous space and hairline rules between them, floating "
    "on the white rather than sitting in filled boxes; "
    "(e) round seals drawn as fine double-ring stamps with a dotted inner ring. "
    # ── ERRORES CONCRETOS DE LA TANDA ANTERIOR, y hay que nombrarlos uno a uno ──
    "AVOID THESE EXACT MISTAKES, all of which happened last time: "
    "never repeat a caption twice inside the same round seal — each seal carries its words "
    "ONCE, curved along the top only; "
    "never give two different seals the same icon, and never put a laboratory flask on a "
    "seal that states a volume; "
    "never leave a cropped hand, arm or object floating at the edge of the picture with "
    "nothing attached to it; "
    "keep every table row aligned, with its value flush to the same right margin; "
    "never crop a flower against the edge of the frame — flowers sit whole, inside the "
    "picture; "
    "and behind the product keep the same white ground as the rest of the piece."
)

PIEZAS = {
    # ajo_01 — el hero de galeria: envase al centro, sellos a un lado, beneficios al otro.
    'G1_hero': ('ajo_01_bz_gal_uk_1_v2_e5ad6c10-a2aa.png', PACK, '1:1',
        "The round seal at the top right reads, on two lines: GARANTÍA / 90 DÍAS. "
        # PROHIBIR el banner del ajo no lo vacia: volvio el e-book EN INGLES con la
        # portada garabateada. Un hueco se rellena solo, asi que se le DICTA que va ahi.
        "Along the top, where the template has its free-ebook banner, put instead a "
        "single rounded band in deep emerald green running most of the width, with one "
        "line of white text centred in it reading: Marca4 · Spray de protección "
        "ocular. No book, no extra badge, no English, nothing else inside that band. "
        "In the centre, our bottle and our box together, standing LARGE inside their "
        "panel and breaking above its top edge, with a real drop shadow under the panel, "
        "a contact shadow and reflection under the products, and one calendula sprig "
        "blurred into bokeh in an extreme foreground corner. "
        "The three circled icons down the left read, under each icon: SIN ESTEROIDES "
        "with a crossed-out syringe / SIN PARABENOS with a crossed-out flask / SIN "
        "CONSERVANTES with a crossed-out droplet. "
        "The panel down the right lists three benefits, each under its own small icon: "
        "Visión más nítida with a sparkling eye / Salud macular with an eye in a shield / "
        "Compatible con lentes de contacto with a pair of glasses."),

    # ajo_02 — los beneficios clave sobre panel de color, con una persona al lado.
    'G2_beneficios': ('ajo_02_bz_gal_uk_2_432aa138-962b-44.png', BOTELLA, '1:1',
        "The heading in the deep green rounded banner reads: Beneficios clave. "
        "The six icon rows read, top to bottom: "
        "Combate el deterioro visual por la edad / "
        "Apoya la salud macular a largo plazo / "
        "Protege la claridad y el enfoque del cristalino / "
        "Mejora la nitidez visual / "
        "Reduce la dependencia de los lentes / "
        "Fórmula completa para el cuidado total del ojo. "
        "The person on the right is a Chilean man in his late sixties holding our bottle "
        "SMALL between thumb and two fingers at chest height — the bottle is tiny in his "
        "hand, like a perfume sample, and his fingers do not cover any word of the label."),

    # ajo_03 — prueba social: una resena grande y cuatro personas debajo.
    'G3_calidad': ('ajo_03_bz_gal_uk_3_4565074e-6c10-4f.png', BOTELLA, '1:1',
        "The headline reads, on three lines: Calidad de confianza / Beneficios probados. / "
        "Querido por todos. "
        # La cita concuerda con la FOTO grande, que es un hombre: la primera tanda salio
        # con «yo misma» al lado de un senor con barba.
        "The five-star review card reads: «Cuatro semanas con Marca4 y volví a leer las "
        "etiquetas sin lentes. Por fin me siento yo mismo otra vez.» "
        "The four people in the photographs are FOUR DIFFERENT Chilean people, plainly not "
        "the same face twice — a man of about seventy, a woman of about sixty-five, a man "
        "of about sixty and a woman of about seventy-five, with different hair, clothes and "
        "rooms. Each sits in their own home and simply HOLDS our small bottle up in one "
        "hand, smiling at the camera. Their other hand rests on the table or in their lap. "
        "Not one of them raises a hand towards their face or mouth: in the garlic template "
        "one of them is swallowing a capsule, and that gesture must not survive. The ONLY "
        "object in anyone's hand, in all five photographs, is our bottle — no capsule, no "
        "pill, no tablet, nothing else. "
        # PROHIBIR la fila del pie no funciono: se la pedi quitar y volvio con DIEZ sellos,
        # entre ellos «Fórmula probada» y «Resultados rápidos». Un hueco vacio se rellena
        # solo, y lo que el modelo inventa para rellenarlo son claims. Asi que en vez de
        # prohibir la fila, se le dicta — cinco sellos, con estas palabras y ninguna otra.
        "Across the bottom, a single row of exactly FIVE thin line icons, evenly spaced, "
        "each with one short teal caption under it, and these are the only five: "
        "Salud ocular / Protección diaria / Fácil aplicación / Sin gotas / Compatible con lentes. "
        "No sixth icon."),

    # ajo_04 — el gesto de uso. En el ajo era tragar una capsula; aqui es rociar.
    'G4_uso': ('ajo_04_bz_garlic_4.png', BOTELLA, '1:1',
        "The headline reads, on two lines: Solo DOS / sprays al día. "
        "The curved word arcing up the left side reads: Fácil de aplicar. "
        "Instead of a hand holding a capsule among floating softgels, show a hand holding "
        "our bottle, held small between thumb and fingers, with a fine mist coming from "
        "the nozzle. The space around it stays clean and empty — no floating petals. "
        "The teal strip across the bottom reads: Diez segundos cada mañana, sobre el "
        "párpado cerrado."),

    # ajo_05 — el argumento del activo, con el envase sobre una tabla.
    'G5_activo': ('ajo_05_bz_gal_uk_5_3414eb75-9e99-4c.png', BOTELLA, '1:1',
        "The headline reads, on two lines: LUTEÍNA de flor de caléndula / Con vitamina E. "
        "The four boxes around the product read: "
        "top left — Luteína de flor de caléndula, 10 mcg; "
        "lower left — Extracto de caléndula y vitamina E; "
        "top right — Se aplica sobre el párpado cerrado; "
        "lower right — Mentol, para un frescor inmediato. "
        "The bottle and box show 10ml, never 30 ml or any other volume. "
        "On the wooden board, keep it bare and modern: at most one small marigold sprig "
        "laid to one side, and nothing else. "
        "Across the bottom, exactly FOUR seals and no others, each a solid filled circle "
        "with a white icon and a short caption under it: Sin parabenos / Sin esteroides / "
        "Uso tópico / Compatible con lentes. Never Sin Gluten, never Alta Potencia, never "
        "OGM: those belong to the garlic supplement, not to an eye spray."),

    # ajo_06 — la formula limpia, con los sellos colgando de una linea punteada.
    'G6_formula': ('ajo_06_bz_gal_uk_6_04352010-b824-4d.png', BOTELLA, '1:1',
        "The headline reads, on two lines: Fórmula limpia / en la que puedes confiar. "
        "The four labelled seals along the dotted line read, top to bottom: "
        "SIN esteroides with a crossed-out syringe / SIN parabenos with a crossed-out "
        "flask / SIN conservantes artificiales with a crossed-out droplet / Fórmula con "
        "control de calidad with a microscope. "
        "The handwritten curved line at the top right reads: Cuidado diario sin esfuerzo. "
        "The open hand holds our bottle. "
        "Those four are the ONLY seals in the picture: do not add a row of extra badges "
        "along the bottom."),

    # ajo_07 — la ficha tecnica. Las cifras son las REALES de nuestra etiqueta.
    'G7_ficha': ('ajo_07_bz_gal_uk_7_db806042-b49c-43.png', BOTELLA, '1:1',
        "The headline reads: Información del producto. "
        "The white table reads: Volumen por envase — 10 mL; Aplicaciones por envase — 60. "
        "Then a header row Cantidad por dosis, and the rows: "
        "Luteína (de flor de caléndula) 10 mcg; Extracto de flor de caléndula 5 mg; "
        "Vitamina E (tocoferol) 2 mg; Mentol 0,5 mg. "
        "Under it, small: *Valor diario no establecido. "
        "The three small use icons read: Aplica 2 sprays / Sobre el párpado cerrado / Una "
        "vez al día. "
        "The two lower boxes read: Conservación: Mantener fuera del alcance de los niños. "
        "Conservar en un lugar fresco y seco. — and — Otros ingredientes: Agua purificada, "
        "glicerina, cloruro de sodio. "
        "The five round outlined seals across the bottom read, each with only its own "
        "words: SIN PARABENOS / SIN ESTEROIDES / COMPATIBLE CON LENTES / USO TÓPICO / 10 mL."),

    # ajo_08 — la comparativa. Enfrente van CAPSULAS, no un pouch gris.
    'G8_comparativa': ('ajo_08_bz_gal_uk_8_5a91ff05-b974-45.png', BOTELLA, '1:1',
        "On the green card, the small white pill reads Marca4 — never Marca3, that brand does not exist here — and the heading reads, on "
        "two lines: Marca4 / Spray ocular de luteína. Its four green-tick rows read: "
        "Se aplica sobre el párpado cerrado / Sin tragar nada / Diez segundos al día / "
        "Cabe en la cartera. "
        "On the pale card, the heading reads, on two lines: Otros suplementos / para la "
        "vista, and the object above it is a plain grey capsule bottle, not a pouch. Its "
        "four red-cross rows read: "
        "Hay que tragarlas / Se toman con las comidas / Frascos voluminosos / Pueden costar "
        "de tragar."),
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
    orig, segunda, aspect, cuerpo = PIEZAS[nombre]
    os.makedirs(DEST, exist_ok=True)
    salida = os.path.join(DEST, '%s.png' % nombre)
    ref = os.path.join(AJO, orig)
    if not os.path.exists(ref):
        cand = [f for f in os.listdir(AJO) if f.startswith(orig[:12])]
        ref = os.path.join(AJO, cand[0]) if cand else ref
    cmd = [HF, 'generate', 'create', 'nano_banana_2', '--prompt', cuerpo + COMUN,
           '--image', a_png(ref),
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
        return nombre, 'SIN IMAGEN: %s' % (r.stderr or r.stdout)[-160:]
    urllib.request.urlretrieve(u, salida)
    return nombre, 'ok %d KB' % (os.path.getsize(salida) // 1024)


if __name__ == '__main__':
    for n in ([a for a in sys.argv[1:] if not a.startswith('-')] or list(PIEZAS)):
        print('%-16s %s' % tira(n))

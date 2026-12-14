# -*- coding: utf-8 -*-
"""Arma los requests de Higgsfield gpt_image_2_5 para el spec BOFU Marca1.
Uso: python _prompts.py [id ...]  -> escribe _requests.json (y lo imprime)."""
import io, json, os, sys

R = os.path.dirname(os.path.abspath(__file__))
spec = json.load(io.open(os.path.join(os.path.dirname(R), '_SPEC_BOFU_VT.json'), encoding='utf-8'))
med = json.load(io.open(os.path.join(R, '_hf_media.json'), encoding='utf-8'))
EXTRA = {}
p = os.path.join(R, '_extra.json')
if os.path.exists(p): EXTRA = json.load(io.open(p, encoding='utf-8'))
SOLO_TEXTO = {'A1_extendemos_medianoche', 'A3_le_pedimos_perdon'}
PERSONAS = "Any person shown is Mexican, 55-65 years old, with visible grey hair and wrinkles, natural and realistic."


def textos(t):
    lit, ins = [], []
    for x in t:
        (ins if x.startswith('handwritten') or x.startswith('button:') else lit).append(x)
    s = ' / '.join('"%s"' % x for x in lit)
    if ins: s += '. Also: ' + ' ; '.join(ins)
    return s


def prompt(pz):
    i = pz['id']
    if i in SOLO_TEXTO:
        base = ("Create a new Meta ad image for Mexico. Image 1 is a winning ad: copy its layout, composition, hierarchy, typography style, "
                "colors and overall look. This piece has NO product, NO photo and NO pouch: only text on the background. ")
    else:
        base = ("Create a new Meta ad image for Mexico. Image 1 is a winning ad: copy its layout, composition, hierarchy, typography style, "
                "colors (unless the layout says otherwise) and overall look. Image 2 is the product reference sheet of the Marca1 pouch. "
                "Replace every product in image 1 with the Marca1 pouch of image 2: " + spec['bolsa'] + ". Reproduce the pouch label EXACTLY "
                "as in image 2, letter by letter; do not rewrite, translate or invent any label text. ")
    return (base + "Layout: " + pz['layout'] + " " + PERSONAS + " Write ONLY these texts, in Spanish, spelled exactly as given with all accents "
            "and punctuation, nothing else: " + textos(pz['textos']) + ". Do not add any other text, offer, badge, price, percentage, logo or "
            "watermark. Do not copy any text from image 1 (no 'Marca2', no 'Cyber', no 'Chile', no CLP prices, no 'Lymphatic Drainage'). "
            + EXTRA.get(i, '')).strip()


piezas = [pz for b in spec['batches'] for pz in b['piezas']]
ids = sys.argv[1:] or [pz['id'] for pz in piezas]
reqs = []
for n, pz in enumerate(piezas):
    if pz['id'] not in ids: continue
    medias = [{'value': med[pz['ref']], 'role': 'image_references'}]
    if pz['id'] not in SOLO_TEXTO: medias.append({'value': med['REF'], 'role': 'image_references'})
    reqs.append({'index': n, 'params': {'model': 'gpt_image_2_5', 'variant': 'flare', 'quality': 'high', 'resolution': '2k',
                 'aspect_ratio': '4:5', 'medias': medias, 'prompt': prompt(pz)}})
io.open(os.path.join(R, '_requests.json'), 'w', encoding='utf-8').write(json.dumps(reqs, ensure_ascii=False))
sys.stdout.reconfigure(encoding='utf-8')
print(json.dumps(reqs, ensure_ascii=False))

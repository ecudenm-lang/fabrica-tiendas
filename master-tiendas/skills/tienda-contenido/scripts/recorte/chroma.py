# -*- coding: utf-8 -*-
"""Recorte limpio por croma y montaje sobre la tarjeta con sombra.

Por que asi y no como antes:

  - Sobre NEGRO el contorno deja un halo: los pixeles del borde no son negros
    ni del producto, y ningun umbral los separa sin comerse parte del envase.
  - Sobre el GRANATE de la tarjeta no hay recorte que hacer, pero la mitad baja
    del pouch tambien es granate, asi que se funde con el fondo.

Con MAGENTA puro no pasa ninguna de las dos: no hay magenta en el envase ni en
las cajas, asi que el borde se separa limpio. Ademas se quita el tinte magenta
que se cuela en los pixeles del contorno (el "spill"), que es lo que delata un
recorte mal hecho.

Al final se monta sobre el granate con una sombra suave, para que el envase
despegue de la tarjeta en vez de fundirse con ella.

  python chroma.py submit
  python chroma.py poll
  python chroma.py montar
"""
import json, os, re, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out_chroma')
STATE = os.path.join(HERE, 'jobs_chroma.json')
HF = r'C:\Users\<usuario>\AppData\Roaming\npm\higgsfield.cmd'
REF_POUCH = os.path.join(HERE, 'out_pouch', 'POUCHa.png')
DEST = r'D:\apify\marca1\nativos\pdp_img'
os.makedirs(OUT, exist_ok=True)

CLAVE = (255, 0, 255)      # magenta puro
GRANATE = (159, 63, 63)    # el color de las dos tarjetas

FONDO = ("The background is a completely flat, uniform, solid pure magenta, hex #FF00FF, "
         "filling the whole frame edge to edge. No gradient, no vignette, no texture, no "
         "shadow cast onto the background, nothing else in frame. The product floats "
         "against that flat magenta. Centred, straight-on product photography, sharp "
         "focus, even soft lighting, no text outside the product packaging. ")

P = [
 ('CH_POUCH', '3:4',
  "Recreate the supplement pouch from the reference image EXACTLY: same shape, same white "
  "to deep burgundy gradient on the pouch, same garlic outline pattern, same Marca3 "
  "logo, same headline 'Odourless Aged Garlic Extract', same dark rounded badge reading "
  "'Aged 24 Months', same three curved arrows with their labels, same four round icons, "
  "and 'Food Supplement - 30 Softgels' along the bottom. Every word spelled exactly and "
  "perfectly legible. " + FONDO, REF_POUCH),
 ('CH_MEDS', '3:4',
  "A neat stack of three British pharmacy medicine cartons with a silver blister strip of "
  "white tablets leaning against them. Plain white card printed in black, each readable "
  "and spelled exactly: 'RAMIPRIL 5mg', 'AMLODIPINE 10mg', 'BISOPROLOL 2.5mg', each with "
  "a small white pharmacy dispensing label. " + FONDO, None),
]


def run(a):
    if a and a[0] == 'higgsfield':
        a = [HF] + a[1:]
    p = subprocess.run(a, capture_output=True, text=True, encoding='utf-8', errors='ignore')
    return (p.stdout or '') + (p.stderr or '')


def load():
    return json.load(open(STATE, encoding='utf-8')) if os.path.exists(STATE) else {}


def save(d):
    json.dump(d, open(STATE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def submit():
    st = load()
    for pid, ar, body, ref in P:
        if st.get(pid, {}).get('job'):
            print('%s ya lanzado' % pid)
            continue
        cmd = ['higgsfield', 'generate', 'create', 'gpt_image_2', '--prompt', body,
               '--aspect_ratio', ar, '--quality', 'high', '--resolution', '2k', '--json']
        if ref:
            cmd += ['--image', ref]
        out = run(cmd)
        m = re.search(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', out)
        if m:
            st[pid] = {'job': m.group(0)}
            print('%s -> %s' % (pid, m.group(0)[:13]))
        else:
            st[pid] = {'job': None, 'err': out[-200:]}
            print('%s -> FALLO %s' % (pid, out[-130:].replace('\n', ' ')))
        save(st)


def poll():
    st = load()
    pend = 0
    for k, v in sorted(st.items()):
        if os.path.exists(os.path.join(OUT, k + '.png')) or not v.get('job'):
            continue
        out = run(['higgsfield', 'generate', 'get', v['job'], '--json'])
        try:
            d = json.loads(out[out.index('{'):out.rindex('}') + 1])
        except Exception:
            pend += 1
            continue
        url = d.get('result_url') or d.get('resultUrl')
        if not url:
            for j in (d.get('results') or d.get('jobs') or []):
                if isinstance(j, dict):
                    url = j.get('result_url') or j.get('url') or url
        if str(d.get('status', '')).lower() in ('nsfw', 'failed', 'error'):
            print('%s FALLO' % k)
        elif url:
            urllib.request.urlretrieve(url, os.path.join(OUT, k + '.png'))
            print('%s BAJADA' % k)
        else:
            pend += 1
    print('pendientes: %d' % pend)


def recorta(src):
    """Alfa por distancia al croma, con rampa en el borde y sin tinte magenta."""
    from PIL import Image
    im = Image.open(src).convert('RGB')
    w, h = im.size
    px = im.load()
    sal = Image.new('RGBA', (w, h))
    sp = sal.load()
    DENTRO, FUERA = 60.0, 150.0      # distancia al croma: opaco / transparente
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            d = ((r - CLAVE[0]) ** 2 + (g - CLAVE[1]) ** 2 + (b - CLAVE[2]) ** 2) ** .5
            if d <= DENTRO:
                sp[x, y] = (0, 0, 0, 0)
                continue
            a = 255 if d >= FUERA else int(255 * (d - DENTRO) / (FUERA - DENTRO))
            # spill: en el borde el magenta tiñe de rosa. Se baja el verde
            # solo cuando rojo y azul lo superan, que es la firma del magenta.
            if a < 255:
                m = (r + b) / 2.0
                if m > g:
                    r = int(r - (m - g) * .55)
                    b = int(b - (m - g) * .55)
            sp[x, y] = (max(0, r), g, max(0, b), a)
    return sal.crop(sal.getbbox())


def montar(rec, ancho=1400, alto=1866):
    """Pone el recorte sobre el granate con una sombra suave que lo despega."""
    from PIL import Image, ImageFilter
    margen = .10
    cw, ch = int(ancho * (1 - margen * 2)), int(alto * (1 - margen * 2))
    r = rec.copy()
    r.thumbnail((cw, ch), Image.LANCZOS)
    lienzo = Image.new('RGB', (ancho, alto), GRANATE)
    x, y = (ancho - r.width) // 2, (alto - r.height) // 2

    sombra = Image.new('RGBA', (ancho, alto), (0, 0, 0, 0))
    negro = Image.new('RGBA', r.size, (40, 8, 10, 150))
    sombra.paste(negro, (x + 8, y + 22), r)
    sombra = sombra.filter(ImageFilter.GaussianBlur(26))
    lienzo = Image.alpha_composite(lienzo.convert('RGBA'), sombra)
    lienzo.paste(r, (x, y), r)
    return lienzo.convert('RGB')


if __name__ == '__main__':
    if sys.argv[1] == 'montar':
        for k, f in [('CH_POUCH', 'cmp_pouch_final'), ('CH_MEDS', 'cmp_meds_final')]:
            p = os.path.join(OUT, k + '.png')
            if not os.path.exists(p):
                print('falta', k)
                continue
            rec = recorta(p)
            rec.save(os.path.join(DEST, '_%s_alpha.png' % k))
            montar(rec).save(os.path.join(DEST, '%s.png' % f))
            print('%s -> %s.png  (recorte %s)' % (k, f, rec.size))
    else:
        {'submit': submit, 'poll': poll}[sys.argv[1]]()

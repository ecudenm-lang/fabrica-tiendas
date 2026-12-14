# -*- coding: utf-8 -*-
"""Re-etiqueta a LIVORIA las imagenes ya aprobadas (edicion con Codex CLI, 0 creditos).

  python -u _reetiqueta_livoria.py <id> [<id> ...] [--forzar] [--extra "refuerzo en ingles"]
  python -u _reetiqueta_livoria.py --todas
  python -u _reetiqueta_livoria.py --componer <id> <t>      rehace el final desde el crudo tN pegando SOLO las cajas
  python -u _reetiqueta_livoria.py --restaurar <id>         devuelve el backup a su sitio y marca 'rehacer'

Dos referencias con -i: 1) la imagen a editar (acolchada al lienzo de Codex: 1:1, 2:3 o 3:2, para que NO cambie
el encuadre; luego se recorta la misma ventana y se vuelve al tamano EXACTO original), 2) producto/FRASCO_LIVORIA.png.
El PNG nuevo se detecta POR DIFERENCIA en ~/.codex/generated_images. En SERIE. Resumible (gen/_estado_livoria.json).
Crudos gen/_raw/<id>_livoria_tN.png, log gen/_logs/<id>_livoria_tN.txt. El origen SIEMPRE es el backup
(gen/_soporte_linfatico/ o producto_livoria/_src/), nunca un intento anterior.
"""
import io, json, os, shutil, subprocess, sys, time
from PIL import Image, ImageFilter, ImageDraw
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HOME = os.path.expanduser('~')
CODEX = os.path.join(HOME, 'AppData', 'Roaming', 'npm', 'codex.cmd')
GEN = os.path.join(HOME, '.codex', 'generated_images')
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(RAIZ, 'assets')
DEST = os.path.join(ASSETS, 'gen')
BACK = os.path.join(DEST, '_soporte_linfatico')
RAW = os.path.join(DEST, '_raw')
LOGS = os.path.join(DEST, '_logs')
TMP = os.path.join(DEST, '_raw', '_livoria_in')
GAL = os.path.join(ASSETS, 'producto_livoria')
GAL_SRC = os.path.join(GAL, '_src')
ESTADO = os.path.join(DEST, '_estado_livoria.json')
FRASCO = os.path.join(ASSETS, 'producto', 'FRASCO_LIVORIA.png')

# id -> (cuantos frascos, frase que describe la escena, que NO debe cambiar)
PIEZAS = {
    'adv_mujer_frasco': ('the one dropper bottle the woman holds', "the woman's face, hair, skin, hands, green t-shirt and the room"),
    'adv_ingredientes': ('the one open dropper bottle standing on the wooden table', 'the herbs, the bowl, the aloe, the loose dropper, the linen and the wood'),
    'adv_testimonios': ('each of the FOUR dropper bottles, one in each of the four selfie panels', 'the four women, their faces, hair, clothes, hands, the four backgrounds and the white grid lines'),
    'adv_pack3': ('each of the THREE dropper bottles', 'the green background, the parsley and the horsetail'),
    'pdp_pack_living': ('each of the THREE dropper bottles', 'the living room, the table and the green gradient at the bottom'),
    'pdp_pack_wide': ('each of the THREE small dropper bottles on the left', 'the table, the room and the dark green area on the right'),
    'pdp_selfie_stats': ('the one dropper bottle the woman holds', "the woman's face, hair, smile, hand, black sweater and the room with the Buenos Aires poster"),
    'pdp_garantia': ('the one open dropper bottle the woman holds', "the woman's face, hair, skin, both hands, the glass pipette and the plain background"),
    'raz_3': ('the one dropper bottle on the counter', 'the hand, the glass of water, the parsley, the aloe and the kitchen'),
    'raz_4': ('the one open dropper bottle on the counter', 'the hand with the dropper, the glass with the amber swirl, the plants and the kitchen'),
    '01-hero-lifestyle': ('each of the THREE dropper bottles (one in front fully visible, two behind partly hidden)', 'the garden background, the marble, and the three green cards with their white Spanish text and icons, which must stay identical letter for letter: MENOS HINCHAZÓN / Favorece la eliminación de líquidos, PIERNAS MÁS LIGERAS / Menos pesadez al final del día, CUERPO QUE DRENA / Apoya el drenaje natural del organismo'),
    '02-hero-beneficios': ('the one dropper bottle in the center', 'the white background, the six round icons and every Spanish word of the design, identical letter for letter: the headline La Fórmula Herbal para un Cuerpo que Drena Todos los Días, and the captions Menos Hinchazón, Piernas Más Ligeras, Ritual de 30 Segundos, Elimina Líquidos, Botánicos Suaves, Energía Estable'),
    '10-garantia': ('the one dropper bottle in the center', 'the white background and every Spanish word of the design, identical letter for letter: Probalo 45 días sin riesgo, Garantía de devolución 45 días (45 días in green), Conseguí resultados o te devolvemos tu dinero (italic)'),
}
GALERIA = ('01-hero-lifestyle', '02-hero-beneficios', '10-garantia')

# cajas (x0,y0,x1,y1 en pixeles del ORIGINAL) para --componer: solo eso se toma del crudo
CAJAS = {}
CAJAS_JSON = os.path.join(DEST, '_cajas_livoria.json')
if os.path.exists(CAJAS_JSON):
    CAJAS = json.load(io.open(CAJAS_JSON, encoding='utf-8'))

BASE = ('Use your image generation tool to edit the FIRST attached image. Keep everything exactly as it is, pixel for '
        'pixel where possible: same people, faces, hands, framing, camera angle, lighting, background, layout and any '
        'design text. Do not move, zoom, crop or re-frame anything. Change ONLY the label on %s so it matches the '
        'label of the SECOND attached image letter for letter: brown top band with the white word MARCA2 in plain sans '
        'capitals with a lowercase dotted i (Marca2) and a thin short underline under LY, no leaf logo and no circle '
        'icon next to it; cream body with the large black serif word Livoria on ONE line (capital L, then '
        'i-v-o-r-i-a, no accent marks); dark green band reading BIENESTAR CON RAÍCES in white capitals (RAÍCES with an '
        'acute accent on the I); small text below: Suplemento dietario a base de extracto vegetal de cola de caballo, '
        "perejil, aloe vera y vitamina B1, líquido; small round white NUEVA seal at the upper right of the cream area; "
        "'Industria Argentina' at the bottom; thin brown band at the very bottom of the label. The words 'Soporte "
        "Linfático' and 'LINFA HERBAL TRADICIONAL' must not appear anywhere. The bottle shape, amber glass, black "
        'dropper cap, size, tilt and position do not change. Everything else stays untouched: %s.%s')


def inventario():
    out = set()
    if os.path.isdir(GEN):
        for raiz, _, fs in os.walk(GEN):
            for f in fs:
                if f.lower().endswith('.png'):
                    out.add(os.path.join(raiz, f))
    return out


def rutas(pid):
    if pid in GALERIA:
        return os.path.join(GAL_SRC, pid + '.png'), os.path.join(GAL, pid + '.png')
    return os.path.join(BACK, pid + '.png'), os.path.join(DEST, pid + '.png')


def lienzo(w, h):
    r = w / h
    if r > 1.2:
        return 1536, 1024
    if r < 0.85:
        return 1024, 1536
    return 1024, 1024


def acolcha(src, dst):
    """Mete el original en el lienzo de Codex sin deformarlo. Devuelve (cw,ch,x,y,nw,nh)."""
    im = Image.open(src).convert('RGB')
    w, h = im.size
    cw, ch = lienzo(w, h)
    esc = min(cw / w, ch / h)
    nw, nh = int(round(w * esc)), int(round(h * esc))
    x, y = (cw - nw) // 2, (ch - nh) // 2
    fondo = im.resize((cw, ch), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    fondo.paste(im.resize((nw, nh), Image.LANCZOS), (x, y))
    fondo.save(dst)
    return cw, ch, x, y, nw, nh


def desacolcha(raw, dst, geo, tam):
    cw, ch, x, y, nw, nh = geo
    im = Image.open(raw).convert('RGB')
    if abs(im.size[0] / im.size[1] - cw / ch) > 0.02:
        return None
    im = im.resize((cw, ch), Image.LANCZOS).crop((x, y, x + nw, y + nh)).resize(tam, Image.LANCZOS)
    im.save(dst)
    return im


def compone(pid, n):
    """Final = backup + SOLO las cajas del crudo tN, con borde difuminado."""
    src, dst = rutas(pid)
    orig = Image.open(src).convert('RGB')
    tmp = os.path.join(TMP, pid + '_pad.png')
    geo = acolcha(src, tmp)
    ed = desacolcha(os.path.join(RAW, '%s_livoria_t%d.png' % (pid, n)), os.path.join(TMP, pid + '_ed.png'), geo, orig.size)
    if ed is None:
        return 'lienzo distinto, no compongo'
    mask = Image.new('L', orig.size, 0)
    d = ImageDraw.Draw(mask)
    for c in CAJAS.get(pid, []):
        d.rounded_rectangle(c, radius=12, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(6))
    Image.composite(ed, orig, mask).save(dst)
    e = estado(); e.setdefault(pid, {})['compuesto'] = n; guarda(e)
    return 'compuesto desde t%d con %d cajas' % (n, len(CAJAS.get(pid, [])))


def estado():
    return json.load(io.open(ESTADO, encoding='utf-8')) if os.path.exists(ESTADO) else {}


def guarda(e):
    io.open(ESTADO, 'w', encoding='utf-8').write(json.dumps(e, ensure_ascii=False, indent=1))


def tira(pid, extra=''):
    for d in (RAW, LOGS, TMP, GAL):
        os.makedirs(d, exist_ok=True)
    src, dst = rutas(pid)
    if not os.path.exists(src):
        return 'FALTA el backup %s' % src
    tam = Image.open(src).size
    entrada = os.path.join(TMP, pid + '_pad.png')
    geo = acolcha(src, entrada)
    cw, ch = geo[0], geo[1]
    donde, resto = PIEZAS[pid]
    margen = ''
    if (geo[4], geo[5]) != (cw, ch):
        margen = (' The first image has soft blurred margin strips at its edges: leave those strips and the position '
                  'of the picture inside them exactly as they are.')
    forma = {(1024, 1024): 'square 1024x1024', (1536, 1024): 'landscape 1536x1024', (1024, 1536): 'portrait 1024x1536'}[(cw, ch)]
    orden = (BASE % (donde, resto, margen) + (' ' + extra if extra else '') +
             ' Output format: %s, same framing as the first image. Highest quality, large label words razor sharp.'
             ' When done, reply with ONLY the absolute path of the PNG you created. '
             'Do NOT copy, move or rename the file. Do not run any shell command.' % forma)
    e = estado(); reg = e.setdefault(pid, {'intentos': 0, 'hist': []})
    n = reg['intentos'] + 1
    antes = inventario(); t0 = time.time()
    cmd = [CODEX, 'exec', '--skip-git-repo-check', '-i', entrada, '-i', FRASCO, '--', orden]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=900, encoding='utf-8', errors='replace')
        salida = r.stdout + '\n--- stderr ---\n' + r.stderr
    except subprocess.TimeoutExpired as ex:
        salida = 'TIMEOUT %s' % ex
    io.open(os.path.join(LOGS, '%s_livoria_t%d.txt' % (pid, n)), 'w', encoding='utf-8').write(orden + '\n=====\n' + salida)
    time.sleep(3)
    nuevos = sorted(inventario() - antes, key=os.path.getmtime)
    if not nuevos and 'usage_limit_reached' in salida:
        return 'CUPO'          # no cuenta como intento: Codex sin cupo, se corta el lote
    reg['intentos'] = n
    if not nuevos:
        reg['hist'].append({'t': n, 'res': 'sin imagen', 's': int(time.time() - t0)}); guarda(e)
        return 'SIN IMAGEN (%d s) - ver _logs/%s_livoria_t%d.txt' % (time.time() - t0, pid, n)
    raw = os.path.join(RAW, '%s_livoria_t%d.png' % (pid, n)); shutil.copy(nuevos[-1], raw)
    tam_raw = Image.open(raw).size
    fin = desacolcha(raw, dst, geo, tam)
    if fin is None:
        reg['hist'].append({'t': n, 'res': 'lienzo distinto', 'raw': list(tam_raw), 's': int(time.time() - t0)}); guarda(e)
        return 'LIENZO DISTINTO raw %sx%s (esperaba %sx%s), final NO escrito' % (tam_raw + (cw, ch))
    reg['hist'].append({'t': n, 'res': 'ok', 's': int(time.time() - t0), 'raw': list(tam_raw), 'final': list(tam), 'extra': extra})
    reg['hecho'] = True
    guarda(e)
    return 'ok t%d · raw %sx%s -> %sx%s · %d s' % (n, tam_raw[0], tam_raw[1], tam[0], tam[1], time.time() - t0)


if __name__ == '__main__':
    args = sys.argv[1:]
    if '--componer' in args:
        i = args.index('--componer'); print(compone(args[i + 1], int(args[i + 2]))); sys.exit()
    if '--restaurar' in args:
        pid = args[args.index('--restaurar') + 1]
        src, dst = rutas(pid)
        if pid in GALERIA:
            if os.path.exists(dst):
                os.remove(dst)
        else:
            shutil.copy(src, dst)
        e = estado(); e.setdefault(pid, {})['estado'] = 'rehacer'; e[pid]['hecho'] = False; guarda(e)
        print('%s restaurado' % pid); sys.exit()
    forzar = '--forzar' in args
    extra = ''
    if '--extra' in args:
        i = args.index('--extra'); extra = args[i + 1]; del args[i:i + 2]
    ids = [a for a in args if not a.startswith('--')]
    if '--todas' in args:
        ids = list(PIEZAS)
    for pid in ids:
        if pid not in PIEZAS:
            print('%-20s id desconocido' % pid, flush=True); continue
        if estado().get(pid, {}).get('hecho') and not forzar:
            print('%-20s ya hecha, salto' % pid, flush=True); continue
        res = tira(pid, extra)
        if res == 'CUPO':
            print('%-20s Codex sin cupo (usage_limit_reached): corto el lote, no cuenta como intento' % pid, flush=True)
            sys.exit(3)
        print('%-20s %s' % (pid, res), flush=True)

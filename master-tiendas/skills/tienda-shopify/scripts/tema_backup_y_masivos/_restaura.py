# -*- coding: utf-8 -*-
"""VOLVER A LA NORMALIDAD: devuelve los plazos de entrega (24/48 h…) que se sacaron el 12-nov por los retrasos.
Restaura: (0) saca el aviso del paro (_aviso_paro.py quita), (A) los 28 archivos del tema, (B) las 3 páginas, (C) las 3 fotos principales (llama a _fotos.py restaura).
El checkout (vt-confianza) se restaura aparte: copiar backup_20261112_155629\\vt-confianza_Checkout.tsx a
claude-ops\\extensions\\vt-confianza\\src\\Checkout.tsx y `shopify app deploy --allow-updates`.
Si un archivo NO cambió desde que lo publicamos, vuelve entero al original. Si el equipo lo tocó entretanto, se devuelve
solo campo por campo (cada texto que pusimos nosotros → el de antes) para no pisar lo nuevo del equipo.
Si el tema publicado ya no es el mismo, trabaja sobre el publicado (las mismas claves) campo por campo.
  python _restaura.py --seco   → muestra qué haría
  python _restaura.py          → restaura (y respalda el estado actual en restaura_<fecha>\\)
"""
import sys, io, os, re, json, time, subprocess
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\apify\marca2\chile\scripts'); import _cl
AQUI = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(AQUI, 'backup_20261112_155629')
SECO = '--seco' in sys.argv
man = json.load(io.open(os.path.join(B, 'MANIFIESTO.json'), encoding='utf-8'))
shop, tok = _cl.token()
main = next(t for t in _cl.rest(shop, tok, 'themes.json')['themes'] if t['role'] == 'main')
print('tema publicado ahora %s «%s» (el de los cambios fue %s)' % (main['id'], main['name'], man['tema_id']))
rb = os.path.join(AQUI, 'restaura_%s' % time.strftime('%Y%m%d_%H%M%S'))


def lee(f):
    return io.open(os.path.join(B, f), encoding='utf-8').read()


def cuerpo_json(v):
    m = re.match(r'\s*/\*.*?\*/\s*', v, re.S); c = m.group(0) if m else ''
    return c, json.loads(v[len(c):])


def pares(a, b, out):
    """textos que cambiamos: (publicado → original) recorriendo los dos árboles en paralelo"""
    if isinstance(a, dict) and isinstance(b, dict):
        for k in a:
            if k in b:
                pares(a[k], b[k], out)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for x, y in zip(a, b):
            pares(x, y, out)
    elif isinstance(a, str) and isinstance(b, str) and a != b:
        out[b] = a          # publicado → original


def aplica(x, mapa):
    if isinstance(x, dict):
        return {k: aplica(v, mapa) for k, v in x.items()}
    if isinstance(x, list):
        return [aplica(v, mapa) for v in x]
    if isinstance(x, str) and x in mapa:
        return mapa[x]
    return x


def restaura_texto(actual, original, publicado, es_json):
    if actual == publicado:
        return original, 'entero'
    if es_json:
        c, a = cuerpo_json(actual); _, o = cuerpo_json(original); _, p = cuerpo_json(publicado)
        mapa = {}; pares(o, p, mapa)
        return c + json.dumps(aplica(a, mapa), ensure_ascii=False, indent=2), 'campo a campo (%d textos)' % len(mapa)
    import difflib
    n = actual
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, original, publicado, autojunk=False).get_opcodes():
        if tag != 'equal' and publicado[j1:j2] and n.count(publicado[j1:j2]) == 1:
            n = n.replace(publicado[j1:j2], original[i1:i2])
    return n, 'por trozos'


if not SECO:
    # primero se saca el aviso del paro (FAQ + política) para que las respuestas vuelvan a calzar con lo publicado
    subprocess.run([sys.executable, os.path.join(AQUI, '_aviso_paro.py'), 'quita'], check=True)
    os.makedirs(rb, exist_ok=True)
for k in man['archivos']:
    f = k.replace('/', '__')
    try:
        actual = _cl.asset(shop, tok, k, tema=main['id'])
    except SystemExit:
        print('  (no existe en el tema publicado)', k); continue
    nuevo, como = restaura_texto(actual, lee(f), lee(f + '.publicado'), k.endswith('.json'))
    print('  %-55s %s' % (k, como if nuevo != actual else 'sin cambios'))
    if not SECO and nuevo != actual:
        io.open(os.path.join(rb, f), 'w', encoding='utf-8').write(actual)
        _cl.asset(shop, tok, k, nuevo, tema=main['id']); time.sleep(0.6)
for pid, f in man['paginas'].items():
    actual = _cl.rest(shop, tok, 'pages/%s.json' % pid)['page']['body_html']
    nuevo, como = restaura_texto(actual, lee(f), lee(f + '.publicado'), False)
    print('  página %-48s %s' % (pid, como if nuevo != actual else 'sin cambios'))
    if not SECO and nuevo != actual:
        io.open(os.path.join(rb, f), 'w', encoding='utf-8').write(actual)
        _cl.rest(shop, tok, 'pages/%s.json' % pid, {'page': {'id': int(pid), 'body_html': nuevo}}, 'PUT')
if SECO:
    raise SystemExit('[seco] nada tocado · fotos: python _fotos.py restaura')
subprocess.run([sys.executable, os.path.join(AQUI, '_fotos.py'), 'restaura'], check=True)
print('LISTO · estado previo respaldado en', rb, '· falta el checkout (ver arriba)')

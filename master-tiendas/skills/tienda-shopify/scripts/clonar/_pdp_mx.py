# -*- coding: utf-8 -*-
"""PDP MÉXICO (15-sep-2026): producto nuevo + plantilla nueva clonada de la de Chile.

La plantilla de Chile (product.marca4.json) se copia a product.marca4-mx.json con
las sustituciones de país. La de Chile NO se toca. Lo que cambia:
  pabellón -> quirófano · control (médico) -> revisión · marido -> esposo · letra chica ->
  letra chiquita · Chile -> México · ciudades de las reseñas -> mexicanas · sin «50% OFF».

USO
  python _pdp_mx.py            -> ensayo: escribe backup_tema/_pdp_mx_preview.json y lista sobras
  python _pdp_mx.py --publicar -> sube la plantilla al tema (asserta que no queda Chile)
"""
import io, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _pdp_v2 import token, asset

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIGEN = os.path.join(RAIZ, 'backup_tema', '_pdp_cl_2026-09-15.json')
PREVIEW = os.path.join(RAIZ, 'backup_tema', '_pdp_mx_preview.json')
DESTINO = 'templates/product.marca4-mx.json'

# (regex, reemplazo). Orden importa: primero las frases largas.
SUBS = [
    # país
    (r"'50% OFF \+ ENVÍO GRATIS A TODO CHILE'", "'ENVÍO GRATIS A TODO MÉXICO'"),
    (r'ENVÍO GRATIS A TODO CHILE', 'ENVÍO GRATIS A TODO MÉXICO'),
    (r'Enviamos a todo Chile', 'Enviamos a todo México'),
    (r'a todo Chile', 'a todo México'),
    (r'\bChile\b', 'México'),
    (r'\bchilen(o|a|os|as)\b', lambda m: 'mexican' + m.group(1)),
    # quirófano
    (r'PABELLÓN', 'QUIRÓFANO'),
    (r'\bpabellón\b', 'quirófano'),
    (r'\bpabellones\b', 'quirófanos'),
    # el control médico -> la revisión
    (r'\bel control previo\b', 'la revisión previa'),
    (r'\bEl control previo\b', 'La revisión previa'),
    (r'\bcontrol previo\b', 'revisión previa'),
    (r'\bel control\b', 'la revisión'),
    (r'\bEl control\b', 'La revisión'),
    (r'\bal control\b', 'a la revisión'),
    (r'\bdel control\b', 'de la revisión'),
    (r'\bun control\b', 'una revisión'),
    (r'\btu propio control\b', 'tu propia revisión'),
    (r'\bese control\b', 'esa revisión'),
    (r'\beste control\b', 'esta revisión'),
    (r'\bcada control\b', 'cada revisión'),
    (r'\bcontroles\b', 'revisiones'),
    # léxico
    (r'\bMi marido\b', 'Mi esposo'),
    (r'\bmi marido\b', 'mi esposo'),
    (r'\bel marido\b', 'el esposo'),
    (r'\bmarido\b', 'esposo'),
    (r'letra chica', 'letra chiquita'),
    (r'\bpolera\b', 'playera'),
    # reseñas: ciudades
    (r'Ñuñoa', 'Coyoacán'),
    (r'Viña del Mar', 'Guadalajara'),
    (r'Concepción', 'Monterrey'),
    (r'Valparaíso', 'Puebla'),
    (r'Santiago', 'Ciudad de México'),
    (r'Temuco', 'Querétaro'),
    (r'Antofagasta', 'Mérida'),
    (r'La Serena', 'León'),
    (r'Rancagua', 'Toluca'),
    (r'Puerto Montt', 'Tijuana'),
]
SOBRAS = re.compile(r'(Chile|chilen|pabell|\bcontrol\b|marido|letra chica|Ñuñoa|Viña|Concepci|Santiago|Isapre|Fonasa|50% OFF|\bpo\b|cachai|al tiro)', re.I)


def sustituye(s):
    for pat, rep in SUBS:
        s = re.sub(pat, rep, s)
    return s


def walk(o):
    if isinstance(o, dict):
        return {k: walk(v) for k, v in o.items()}
    if isinstance(o, list):
        return [walk(v) for v in o]
    if isinstance(o, str):
        return sustituye(o)
    return o


def sobras(o, path, out):
    if isinstance(o, dict):
        for k, v in o.items(): sobras(v, path + '.' + k, out)
    elif isinstance(o, list):
        for i, v in enumerate(o): sobras(v, path + '[%d]' % i, out)
    elif isinstance(o, str):
        for m in SOBRAS.finditer(o):
            out.append((path, o[max(0, m.start() - 50):m.end() + 50].replace('\n', ' ')))


def main():
    src = json.load(io.open(ORIGEN, encoding='utf-8'))
    dst = walk(src)
    io.open(PREVIEW, 'w', encoding='utf-8').write(json.dumps(dst, ensure_ascii=False, indent=2))
    out = []
    sobras(dst, '', out)
    print('sobras (%d):' % len(out))
    for p, ctx in out:
        print('  %-75s | %s' % (p[:75], ctx))
    if '--publicar' not in sys.argv:
        print('\nensayo. preview en', PREVIEW)
        return
    graves = [x for x in out if re.search(r'Chile|chilen|pabell|Ñuñoa|Viña|Concepci|50% OFF', x[1], re.I)]
    assert not graves, 'quedan referencias a Chile: %r' % graves[:3]
    shop, tok = token()
    asset(shop, tok, DESTINO, json.dumps(dst, ensure_ascii=False, indent=2))
    # releer dos veces (cache)
    back = json.loads(asset(shop, tok, DESTINO + '?cb=1'))
    assert 'MÉXICO' in json.dumps(back, ensure_ascii=False), 'la plantilla no entró'
    print('publicada', DESTINO, 'secciones:', len(back['sections']))


if __name__ == '__main__':
    main()

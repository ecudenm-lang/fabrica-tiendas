"""Arma _PLAN.json de los nativos de Estratega: cada batch lee su copy (hooks + cuerpo + headlines) de su fichero.
   python _arma_plan.py        → (re)escribe _PLAN.json con todos los batches
Batch nuevo: su copy en copy_ADNN.md (secciones ### Headlines / ### Hooks / ### Body), sus imágenes en una
carpeta, y una entrada en BATCHES. Los batches ya lanzados no se tocan (sus ids viven en _LANZAMIENTO_IDS.json)."""
import io, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
RAIZ = os.path.dirname(os.path.abspath(__file__))


def seccion(texto, titulo):
    m = re.search(r'### %s\n(.*?)(?=\n### |\n## |\Z)' % re.escape(titulo), texto, re.S)
    return m.group(1).strip()


def numerados(txt):
    return [re.sub(r'^\d+\.\s*', '', l).strip() for l in txt.splitlines() if re.match(r'^\d+\.', l)]


def copy(fichero, cuerpo):
    """hooks + cuerpo + headlines de un fichero; Meta no interpreta markdown, los ** se imprimirían tal cual"""
    t = io.open(os.path.join(RAIZ, fichero), encoding='utf-8').read()
    hooks = numerados(seccion(t, 'Hooks')); heads = numerados(seccion(t, 'Headlines'))
    assert len(hooks) == 4 and len(heads) == 3, (fichero, len(hooks), len(heads))
    lfc = seccion(t, cuerpo).replace('**', '')
    return [h + '\n\n' + lfc for h in hooks], heads


def batch(clave, concepto, fichero, cuerpo, carpeta, start, fecha, n=10, firma='ESTRATEGA'):
    """firma = cómo viene escrito el archivo en Drive (el AD17 llegó como «MARIAN»); el nombre del anuncio la respeta"""
    bodies, titles = copy(fichero, cuerpo)
    return {'clave': clave, 'concepto': concepto, 'start': start, 'fecha': fecha, 'bodies': bodies, 'titles': titles,
            'ads': [{'archivo': '%s - %s V%d.jpg' % (clave, firma, i), 'ruta': '%s/%s - %s V%d.jpg' % (carpeta, clave, firma, i),
                     'slug': '%s-%s-V%d' % (clave, firma, i)} for i in range(1, n + 1)]}


FECHA = '281026'  # día-mes-año, convención de Estratega (confirmada por el usuario 27-oct)
BATCHES = [
    batch('AD11', '7-METODOS', 'copy_AD11.md', 'Body', 'zip8', '2026-10-28T06:00:00-0300', FECHA, n=7),
    batch('AD12', 'EFECTO-TRANQUE', 'FICHAS.md', 'LFC (cuerpo compartido)', 'zip', '2026-10-28T06:00:00-0300', FECHA),
    batch('AD13', '3-VERDADES', 'copy_AD13.md', 'Body', 'zip2', '2026-10-28T06:00:00-0300', FECHA),
    batch('AD14', 'MARCADOR-GUATA', 'copy_AD14.md', 'LFC', 'zip3', '2026-10-28T06:00:00-0300', FECHA, n=6),
    batch('AD16', '5-METODOS', 'copy_AD16.md', 'LFC', 'zip4', '2026-10-28T06:00:00-0300', FECHA, n=7),
    batch('AD17', 'CAJON-24-PRODUCTOS', 'copy_AD17.md', 'Body', 'zip5', '2026-10-28T06:00:00-0300', FECHA, n=8, firma='MARIAN'),
    # AD18 = mismo copy que el AD17 (Ximena), imágenes de la hoja «LEE ESTO» del hook 3 (usuario 27-oct)
    batch('AD18', 'HOJA-LEE-ESTO', 'copy_AD17.md', 'Body', 'zip7', '2026-10-28T06:00:00-0300', FECHA, n=6, firma='MARIAN'),
    batch('AD19', 'DIA1-DIA30', 'copy_AD19.md', 'Body', 'zip6', '2026-10-28T06:00:00-0300', FECHA, n=6, firma='MARIAN'),
]
plan = {
    '_nota': 'Nativos de Estratega. Convención de nombres de Estratega (FICHAS.md). Página Nosotras y La Hinchazón.',
    'campana': {
        'nombre': 'MARCA2__SALES__PUR__7DC1DV__NATIVOS-NOSOTRAS__' + FECHA,
        'daily_budget_usd': 240,  # ~8 adsets × $30 (usuario 27-oct)
    },
    'pagina': {'page_id': '1234567890123456', 'ig': '12345678901234567'},  # IG = page-backed (creado 27-oct)
    'landing': 'https://ejemplo.com',  # «el advertorial del CORE» (51 de 70 activos)
    'cta': 'LEARN_MORE',
    'batches': BATCHES,
}
io.open(os.path.join(RAIZ, '_PLAN.json'), 'w', encoding='utf-8').write(json.dumps(plan, ensure_ascii=False, indent=1))
for b in plan['batches']:
    print(b['clave'], len(b['ads']), 'anuncios ·', len(b['bodies']), 'textos ×', len(b['titles']), 'títulos ·',
          [len(t) for t in b['bodies']], 'caracteres')

# -*- coding: utf-8 -*-
"""Mide el tamano real de las capas del ajo UK sobre TODO el corpus disponible.

Se escribe para poder correrlo dos veces: ahora, con el volcado a medias, y otra
vez cuando termine, sin cambiar nada. Por eso lee las tres fuentes que existen y
las reporta por separado ANTES de juntarlas -- si una fuente esta sesgada, se ve.

  1. voc_arctic.json      volcado de subreddits por Arctic Shift (sin sesgo de
                          consulta: se baja la comunidad y se clasifica en local)
  2. voc_enfermedad.json  el barrido viejo por frases via PullPush. Se incluye
                          pero se marca: buscar por frase mide MI hipotesis, asi
                          que sus proporciones no son comparables con las del
                          volcado. Sirve para lenguaje, no para dimensionar.
  3. _corpus.json         el corpus canonico de 5.565 (amazon, youtube, tiktok,
                          trustpilot, reddit). Mayoria resenas de producto = eje
                          de COMPARACION, no de enfermedad.

Un texto = un registro. Deduplicado por los primeros 160 caracteres, que es lo
que costo la ultima vez: el extractor viejo recorria estructuras anidadas y
contaba cada campo, 23.235 donde habia 5.565.

  python analiza_capas.py            -> resumen en pantalla + reports/capas.md
  python analiza_capas.py --otro     -> ademas destripa el cajon 'otro'
"""
import collections
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
# permite analizar una COPIA mientras el volcado escribe el original
FUENTE_CLI = next((a for a in sys.argv[1:] if a.endswith('.json')), None)
RAW = r'D:\apify\marca1\raw'  # MARCA: ruta de datos de la marca -> tiendas/<slug>/research/raw
REPORTS = r'D:\apify\marca1\reports'  # MARCA: tiendas/<slug>/research/reports

UK = re.compile(r'\b(gp\b|nhs|surgery|chemist|boots|paracetamol|mmol|stone\b|'  # MARCA: marcador de pais (propuesta research.marcador_pais; depende de marca.pais)
                r'consultant|a&e|prescription charge|holland ?& ?barrett|'
                r'gp surgery|practice nurse)\b', re.I)

# Las mismas capas del volcado, para que las dos corridas sean comparables.
CAPAS = [  # MARCA: capas / sub-avatares del FRENTE (se reescriben por producto y pais)
 ('F_para_otro', re.compile(
   r'\b(my (husband|wife|dad|father|mum|mother|partner|other half)\b.{0,120}'
   r'(blood pressure|bp\b|tablet|statin|pill|medication)'
   r'|(blood pressure|bp\b|statin).{0,120}\bmy (husband|wife|dad|father|mum|mother|partner)\b'
   r"|(he|she) (refuses|will not|won't|wont) (take|go|see))", re.I)),
 ('E_colesterol', re.compile(
   r'\b(statin|atorvastatin|simvastatin|rosuvastatin|cholesterol|ldl)\b', re.I)),
 ('A_escalar', re.compile(
   r'\b(second (tablet|medication|drug)|third (tablet|medication|drug)|another (tablet|medication)'
   r'|added? (a|another) (tablet|med|drug)|upped my|increased my dose|dose (was )?increased'
   r'|higher dose|two tablets a day|three tablets|maxed out|max dose'
   r'|do not want (more|another) (tablet|pill)|dont want (more|another) (tablet|pill))\b', re.I)),
 ('C_ansiedad', re.compile(
   r'\b(anxiet|anxious|panic|scared|terrified|frightened|health anxiety|obsess'
   r'|white coat|afraid|worried sick|catastrophi|stroke risk|scared of (a )?stroke)\b', re.I)),
 ('nucleo', re.compile(
   r'\b(just diagnosed|newly diagnosed|diagnosis|gp wants|doctor wants|start(ing)? (on )?medication'
   r'|avoid medication|naturally|lifestyle|without tablets|still high)\b', re.I)),
]


def clasifica(t):
    for nombre, pat in CAPAS:
        if pat.search(t):
            return nombre
    return 'otro'


def carga():
    """Devuelve [(fuente, texto)] de todo lo que haya, sin duplicados."""
    fuentes, vistos = [], set()

    def add(fuente, textos):
        n = 0
        for t in textos:
            t = (t or '').strip()
            if len(t) < 60:
                continue
            k = t[:160]
            if k in vistos:
                continue
            vistos.add(k)
            fuentes.append((fuente, t))
            n += 1
        return n

    p = FUENTE_CLI or os.path.join(RAW, 'voc_arctic.json')
    if os.path.exists(p):
        d = json.load(io.open(p, encoding='utf-8'))
        print('  arctic     %6d registros -> %6d utiles'
              % (len(d), add('arctic', (x['texto'] for x in d))))
    p = os.path.join(RAW, 'voc_enfermedad.json')
    if os.path.exists(p):
        d = json.load(io.open(p, encoding='utf-8'))
        print('  pullpush   %6d registros -> %6d utiles (sesgado por consulta)'
              % (len(d), add('pullpush', (x['texto'] for x in d))))
    p = os.path.join(RAW, '_corpus.json')
    if os.path.exists(p):
        d = json.load(io.open(p, encoding='utf-8'))
        campo = 'texto' if d and 'texto' in d[0] else 'text'
        print('  canonico   %6d registros -> %6d utiles (mayoria resenas)'
              % (len(d), add('canonico', (x.get(campo) for x in d))))
    return fuentes


def tabla(titulo, textos, sal):
    c = collections.Counter(clasifica(t) for t in textos)
    tot = max(1, sum(c.values()))
    sal.append('\n### %s (%d textos)\n' % (titulo, tot))
    sal.append('| capa | textos | %% |')
    sal.append('|---|---|---|')
    for k, v in c.most_common():
        sal.append('| %s | %d | %.1f%% |' % (k, v, 100.0 * v / tot))
    return c, tot


def main():
    print('Cargando fuentes:')
    datos = carga()
    print('  TOTAL unico: %d textos' % len(datos))

    sal = ['# Tamano de las capas — ajo UK', '',
           'Un texto = un registro, deduplicado por los primeros 160 caracteres.']
    porf = collections.defaultdict(list)
    for f, t in datos:
        porf[f].append(t)

    resumen = {}
    for f in ('arctic', 'pullpush', 'canonico'):
        if porf[f]:
            c, tot = tabla('Fuente: %s' % f, porf[f], sal)
            resumen[f] = (c, tot)

    # El volcado es la unica fuente sin sesgo de consulta: es la que manda para
    # dimensionar. Y dentro de ella, las dos columnas.
    if porf['arctic']:
        uk = [t for t in porf['arctic'] if UK.search(t)]
        c_uk, tot_uk = tabla('Arctic — SOLO con marcador britanico', uk, sal)
        sal.append('\n> %d de %d textos del volcado llevan marcador UK (%.1f%%). '
                   'Con esa muestra se puede leer LENGUAJE y OBJECIONES, no '
                   'dimensionar cuanto pesa cada capa en UK.'
                   % (len(uk), len(porf['arctic']),
                      100.0 * len(uk) / max(1, len(porf['arctic']))))

    io.open(os.path.join(REPORTS, 'capas.md'), 'w', encoding='utf-8').write('\n'.join(sal))

    # ---- pantalla: solo lo que decide
    print('\n%-14s %-22s %s' % ('capa', 'volcado (sin sesgo)', 'solo UK'))
    if porf['arctic']:
        c, tot = resumen['arctic']
        for k, v in c.most_common():
            u = c_uk.get(k, 0)
            print('  %-12s %6d  %5.1f%%        %5d  %5.1f%%'
                  % (k, v, 100.0 * v / tot, u, 100.0 * u / max(1, tot_uk)))
    print('\ninforme completo en reports\\capas.md')

    if '--otro' in sys.argv and porf['arctic']:
        otro = [t for t in porf['arctic'] if clasifica(t) == 'otro']
        print('\n=== el cajon OTRO: %d textos. Terminos mas frecuentes:' % len(otro))
        PARA = set('''the a an and or but if of to in on for with is are was were be been
        it its this that these those i you he she they we my your his her their our me him
        them not no do does did have has had can could would should will just about like
        get got so than then there here when what which who how why all any some more most
        much many very really too also as at by from up down out off over under again only
        even still because while into after before same other new good bad know think feel
        going go went make made take took see saw say said want need try tried also am does'''.split())
        pal = collections.Counter()
        for t in otro:
            for w in re.findall(r"[a-z']{4,}", t.lower()):
                if w not in PARA:
                    pal[w] += 1
        for w, n in pal.most_common(45):
            print('   %-18s %d' % (w, n))


if __name__ == '__main__':
    main()

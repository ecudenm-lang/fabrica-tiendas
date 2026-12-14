# -*- coding: utf-8 -*-
"""Extractor CANONICO del corpus del ajo UK: un texto por registro, sin duplicar.

Por que existe: el primer conteo recorria cada JSON en profundidad y sumaba TODOS
los campos de texto de cada registro. Una resena de Amazon tiene reviewTitle,
reviewDescription, y ademas los detalles del producto anidados -> la misma resena
contaba muchas veces. Resultado: 17.842 "voces" de Amazon cuando el archivo tiene
376 resenas. Todos los porcentajes calculados sobre ese denominador estaban mal.

Aqui cada fuente declara SUS campos y se emite UN texto por registro. Y se separan
tres corpus que no se deben mezclar nunca:

  DESEO      lo que dice alguien que todavia no ha comprado (foros, comentarios)
  OBJECION   lo que dice quien ya compro (resenas) -> va al FAQ, no al hook
  MERCADO    lo que dicen los anunciantes (Meta Ad Library) -> no es voz de cliente

  python corpus_canonico.py            -> escribe raw/_corpus.json y resume
"""
import io
import json
import os
import re
import sys
from collections import Counter

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
RAW = r'D:\apify\marca1\raw'  # MARCA: ruta de datos de la marca -> tiendas/<slug>/research/raw
SALIDA = os.path.join(RAW, '_corpus.json')

UK = re.compile(r'\b(gp\b|nhs|surgery|chemist|boots\b|mmol|a&e|consultant|'  # MARCA: marcador de pais (propuesta research.marcador_pais; depende de marca.pais)
                r'holland ?& ?barrett|paracetamol|prescription charge|'
                r'\bstone\b|gbp|£)', re.I)


def carga(f):
    try:
        return json.load(io.open(os.path.join(RAW, f), encoding='utf-8'))
    except Exception as e:
        print('  !! %s: %s' % (f, str(e)[:60]))
        return []


def limpio(*partes):
    t = ' '.join(p for p in partes if isinstance(p, str) and p.strip())
    return re.sub(r'\s+', ' ', t).strip()


def paginas_a_bloques(d, minimo=80):
    """Trustpilot y HealthUnlocked vienen como PAGINAS crawleadas: el campo text
    trae la pagina entera. Se parte en bloques por saltos de linea para no contar
    una pagina como una sola voz ni como mil."""
    out = []
    for p in d if isinstance(d, list) else []:
        t = p.get('text') or p.get('markdown') or ''
        for b in re.split(r'\n{2,}', t):
            b = re.sub(r'\s+', ' ', b).strip()
            if len(b) >= minimo:
                out.append(b)
    return out


def main():
    C = []   # cada entrada: dict(corpus, fuente, texto, meta...)

    # ---------------------------------------------------- OBJECION (post-compra)
    for r in carga('amazon_reviews_uk.json'):
        t = limpio(r.get('reviewTitle'), r.get('reviewDescription'))
        if len(t) > 40:
            C.append(dict(corpus='objecion', fuente='amazon', texto=t,
                          estrellas=r.get('ratingScore'), pais=r.get('country')))
    for t in paginas_a_bloques(carga('trustpilot_uk_garlic.json')):
        C.append(dict(corpus='objecion', fuente='trustpilot', texto=t))

    # ---------------------------------------------------- DESEO (pre-compra)
    for r in carga('voc_reddit.json'):
        t = limpio(r.get('title'), r.get('body'))
        if len(t) > 40:
            C.append(dict(corpus='deseo', fuente='reddit', texto=t,
                          sub=r.get('communityName'), tipo=r.get('dataType')))
    for r in carga('voc_youtube.json'):
        t = limpio(r.get('title'), r.get('body'))
        if len(t) > 40:
            C.append(dict(corpus='deseo', fuente='youtube', texto=t,
                          tipo=r.get('dataType')))
    for r in carga('tiktok_uk_garlic.json'):
        t = limpio(r.get('text'))
        if len(t) > 40:
            C.append(dict(corpus='deseo', fuente='tiktok', texto=t))
    for t in paginas_a_bloques(carga('forums_uk_garlic.json')):
        C.append(dict(corpus='deseo', fuente='healthunlocked', texto=t))
    for r in carga('voc_enfermedad.json'):
        t = limpio(r.get('texto'))
        if len(t) > 40:
            C.append(dict(corpus='deseo', fuente='reddit_enfermedad', texto=t,
                          capa=r.get('capa'), sub=r.get('sub'), tipo=r.get('tipo')))

    # ---------------------------------------------------- MERCADO (anunciantes)
    for a in carga('meta_ads_uk_garlic.json'):
        cuerpos = []
        snap = a.get('snapshot') or {}
        for k in ('body', 'caption', 'title', 'linkDescription', 'ctaText'):
            v = snap.get(k)
            if isinstance(v, dict):
                v = v.get('text') or v.get('markup', {}).get('__html')
            if isinstance(v, str):
                cuerpos.append(v)
        for c in (snap.get('cards') or []):
            for k in ('body', 'title', 'linkDescription'):
                if isinstance(c.get(k), str):
                    cuerpos.append(c[k])
        t = limpio(*cuerpos)
        t = re.sub(r'<[^>]+>', ' ', t)
        t = re.sub(r'\s+', ' ', t).strip()
        if len(t) > 40:
            C.append(dict(corpus='mercado', fuente='meta_ads', texto=t,
                          pagina=snap.get('pageName'), pais=snap.get('countryIsoCode'),
                          formato=snap.get('displayFormat'),
                          inicio=a.get('startDateFormatted')))

    # dedup exacto por texto
    vistos, D = set(), []
    for x in C:
        k = x['texto'][:220]
        if k in vistos:
            continue
        vistos.add(k)
        x['uk'] = bool(UK.search(x['texto']))
        x['largo'] = len(x['texto'])
        D.append(x)

    io.open(SALIDA, 'w', encoding='utf-8').write(json.dumps(D, ensure_ascii=False))

    print('CORPUS CANONICO — un texto por registro, deduplicado\n')
    print('%-11s %-20s %7s %8s %9s' % ('corpus', 'fuente', 'textos', 'con UK', 'largo med'))
    for corp in ('deseo', 'objecion', 'mercado'):
        sub = [x for x in D if x['corpus'] == corp]
        for f in sorted(set(x['fuente'] for x in sub)):
            g = [x for x in sub if x['fuente'] == f]
            print('%-11s %-20s %7d %8d %9d' % (corp, f, len(g),
                  sum(1 for x in g if x['uk']), sum(x['largo'] for x in g)//max(1, len(g))))
        print('%-11s %-20s %7d %8d' % (corp, '· subtotal ·', len(sub),
              sum(1 for x in sub if x['uk'])))
        print()
    print('TOTAL %d textos  (antes se contaban 23.235: el metodo viejo duplicaba)' % len(D))
    print('guardado en', SALIDA)


if __name__ == '__main__':
    main()

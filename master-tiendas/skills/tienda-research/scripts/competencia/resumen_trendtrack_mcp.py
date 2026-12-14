"""Junta todas las búsquedas de Trendtrack de esta sesión (tool-results/*Trendtrack-search_ads*) en una tabla por anunciante.
   python resumen.py [desde_ms]   → imprime por ángulo y el agregado por dominio, y guarda comp.json"""
import glob, io, json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
TR = r'C:\Users\<usuario>\.claude\projects\D--CarpetaAnterior\f6fd69d4-ca50-4d0a-8665-02babf102746\tool-results'  # MARCA: carpeta tool-results de la SESION actual de Claude Code (cambia en cada sesion)
DESDE = int(sys.argv[1]) if len(sys.argv) > 1 else 0
NUESTRO = ('marca1world', 'marca1')  # MARCA: marca.dominio / marca.nombre (para excluirnos)
NUESTRAS_PAG = {'123456789012345', '123456789012345'}  # MARCA: meta.pagina_pdp + meta.pagina_advertorial (ids de paginas propias)

dom = {}
for f in sorted(glob.glob(os.path.join(TR, '*Trendtrack-search_ads-*.txt'))):
    if int(f.rsplit('-', 1)[1][:-4]) < DESDE:
        continue
    try:
        j = json.load(io.open(f, encoding='utf-8'))
    except Exception:
        continue
    q = j.get('meta', {}).get('query'); tot = j.get('pagination', {}).get('total')
    print('\n=== %s · %s resultados · %s' % (q, tot, os.path.basename(f)))
    for a in j.get('data', []):
        adv = a.get('advertiser') or {}; m = a.get('metrics') or {}; c = a.get('content') or {}; au = a.get('audience') or {}
        d = (c.get('landingPageDomain') or '').lower()
        pid = str(adv.get('facebookPageId') or '')
        if any(n in d for n in NUESTRO) or pid in NUESTRAS_PAG:
            continue
        txt = (c.get('body') or c.get('text') or c.get('title') or '').replace('\n', ' ')[:110]
        print('  %-28s %-26s vivos %-4s días %-4s dup %-4s alc %-8s | %s' % (
            (adv.get('name') or '')[:28], d[:26], adv.get('liveAdsCount'), a.get('daysRunning'), m.get('duplicates'), m.get('reach'), txt))
        k = d or ('pag:' + (adv.get('name') or pid))
        e = dom.setdefault(k, {'paginas': {}, 'angulos': set(), 'max_dias': 0, 'max_dup': 0, 'ej': []})
        e['paginas'][adv.get('name') or pid] = adv.get('liveAdsCount') or 0
        e['angulos'].add(q)
        e['max_dias'] = max(e['max_dias'], a.get('daysRunning') or 0)
        e['max_dup'] = max(e['max_dup'], m.get('duplicates') or 0)
        if len(e['ej']) < 3:
            e['ej'].append({'texto': txt, 'media': (a.get('media') or {}).get('mediaUrl') or (a.get('media') or {}).get('thumbnailUrl'), 'tipo': (a.get('media') or {}).get('type'),
                            'paises': au.get('targetedCountries'), 'url': c.get('landingPageUrl')})

print('\n\n######## POR DOMINIO (orden: anuncios vivos sumando páginas)')
fil = sorted(dom.items(), key=lambda kv: -sum(kv[1]['paginas'].values()))
for k, e in fil:
    print('%-30s vivos %-5s días_max %-4s dup_max %-4s ángulos %s | páginas %s' % (
        k[:30], sum(e['paginas'].values()), e['max_dias'], e['max_dup'], len(e['angulos']), e['paginas']))
json.dump({k: dict(e, angulos=sorted(e['angulos'])) for k, e in fil}, io.open(os.path.join(os.path.dirname(__file__), 'comp.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

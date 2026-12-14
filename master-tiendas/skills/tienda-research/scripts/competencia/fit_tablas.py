import json, re, io, sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
V="marca3/v3.1"  # MARCA: carpeta de salida del research de la marca (se corre desde la raiz D:/apify)
rows=json.load(open(f"{V}/gethookd_fit_marca.json",encoding='utf-8'))
try:
    shares={s['id']:s.get('share_url') for s in json.load(open(f"{V}/gethookd_share_urls.json",encoding='utf-8'))}
except Exception:
    shares={}
# transcript (guión de audio) + body por id
full={x['id']:x for x in json.load(open(f"{V}/gethookd_transcripts_full.json",encoding='utf-8'))}

def clip(t,n): return re.sub(r'[ \t\n]+',' ',(t or '')).strip()[:n]
def pct(x): return f"{round(x)}%"

def resumen(r):
    s=[]
    s.append(f"Encaja **{pct(r['FIT'])}** con Marca3.")
    pf=r['producto']
    if pf.startswith('GEMELO'): s.append("Es tu producto exacto (canela de Ceilán + MCT) → clonable como producto.")
    elif pf.startswith('Canela'): s.append("Usa canela (tu ingrediente) pero sin el combo MCT/Ceilán explícito.")
    elif 'adyacente' in pf: s.append("Es otro suplemento de glucosa (berberina/ALA): sirve como molde de MENSAJE, no de producto.")
    elif 'Hígado' in pf: s.append("Es de hígado (adyacente a tu funnel).")
    elif 'no-oral' in pf or 'otro formato' in pf: s.append("Formato distinto (parche/gel/crema/monitor): NO clonable como producto.")
    else: s.append("Producto fuera de tu categoría.")
    s.append(f"Avatar: {', '.join(r['avatar']) if r['avatar'] else 'no apunta claro a tus avatares'}.")
    if r['deseos']: s.append(f"Toca tu(s) deseo(s): {', '.join(r['deseos'])}.")
    else: s.append("No toca tus deseos dominantes.")
    if r['mecanismo']: s.append(f"Usa tu mecanismo: {', '.join(r['mecanismo'])}.")
    else: s.append("No usa tu mecanismo (puerta de la célula).")
    s.append("Tono esperanza/reversión alineado." if r['FIT_TONO']>=70 else "Tono más frío/genérico que el tuyo.")
    s.append("En español = copia casi directa." if r['lang']=='ES' else "En inglés = molde para traducir (arbitraje).")
    if r['riesgos']: s.append(f"⚠️ Compliance: {', '.join(r['riesgos'])} — copiar la estructura, NO el claim (COFEPRIS/FDA).")
    s.append(f"**Veredicto: {r['accion']}.**")
    return " ".join(s)

L=["# FIT DE MARCA POR AD — 95 winners vs Marca3 (una tabla por ad)",
"> Cada ad puntuado por **% de encaje con la estrategia de Marca3** (100% = fit total · 0% = nada que ver). El % combina: Deseo/Mensaje 22% · Mecanismo 20% · Producto 20% · Avatar 15% · Tono 10% · Idioma 8% · Performance 5%. Todo derivado de la investigación (DOC 15/18/19/20).",
"> Cada ficha trae el **share link** de gethookd + un **resumen del análisis** del ad.",
""]
for i,r in enumerate(rows,1):
    sl=shares.get(r['id']) or r.get('adlib') or ''
    L.append(f"\n## #{i} · {r['brand']}  —  FIT {pct(r['FIT'])}")
    L.append("| Campo | Valor |")
    L.append("|---|---|")
    L.append(f"| **FIT con Marca3** | **{pct(r['FIT'])}** |")
    L.append(f"| Share link | {sl} |")
    L.append(f"| Producto | {r['producto']} |")
    L.append(f"| Idioma | {r['lang']} |")
    L.append(f"| Performance (gethookd) | {r['performance_title']} ({r.get('performance_score')}) · {r.get('days_active')}d |")
    L.append(f"| **Avatar que toca** | {', '.join(r['avatar']) or '—'} |")
    L.append(f"| **Deseo / mensaje** | {', '.join(r['deseos']) or '—'} |")
    L.append(f"| **Mecanismo** | {', '.join(r['mecanismo']) or '—'} |")
    L.append(f"| Tono | {r['FIT_TONO']}/100 |")
    L.append(f"| Compliance | {', '.join(r['riesgos']) if r['riesgos'] else 'limpio'} |")
    L.append(f"| Sub-scores | Deseo {r['FIT_DES']} · Mec {r['FIT_MEC']} · Prod {r['FIT_PROD']} · Avatar {r['FIT_AV']} · Tono {r['FIT_TONO']} · Idioma {r['FIT_IDI']} |")
    L.append(f"| **Acción** | {r['accion']} |")
    L.append(f"| Hook/Copy | {clip(r.get('body'),260)} |")
    tx=(full.get(r['id']) or {}).get('transcript') or ''
    L.append(f"| **GUIÓN (audio Whisper)** | {clip(tx,2600) if tx.strip() else '(sin locución / video mudo)'} |")
    L.append(f"| **Resumen del análisis** | {resumen(r)} |")
    L.append("")
open(f"{V}/FIT POR AD (tablas).md",'w',encoding='utf-8').write("\n".join(L))
print("tablas generadas:",len(rows),"| con share link:",sum(1 for r in rows if shares.get(r['id'])))

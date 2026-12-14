import json, re, io, sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
V="marca3/v3.1"  # MARCA: carpeta de salida del research de la marca (se corre desde la raiz D:/apify)
ads=json.load(open(f"{V}/gethookd_transcripts_full.json",encoding='utf-8'))

# ---------- rúbrica (marco de la investigación), ahora sobre body+transcript ----------
ANGLES={  # MARCA: angulos del spine
 'mecanismo/resistencia':[r'insulin resistance',r'resistencia a la insulina',r'glut4',r'root cause',r'causa r',r'\bcells?\b',r'c[eé]lulas?',r'puerta',r'grifo',r'desag[uü]e',r'\bdrain\b',r'high insulin',r'insulina alta',r'insulin.*elevated',r'sensibilidad a la insulina'],
 'ceilan-cassia/seguridad':[r'ceylon',r'ceil[aá]n',r'cassia',r'coumarin',r'cumarina',r'liver[- ]safe',r'true ceylon',r'cinnamomum'],
 'des-culpar':[r'not.*discipline',r'no es.*disciplina',r"not your fault",r'no es tu culpa',r'willpower',r'fuerza de voluntad',r'not lazy',r'not about effort',r'no.*esfuerzo',r'no es porque'],
 'sintomas':[r'cravings?',r'antojos',r'belly fat',r'grasa abdominal',r'tired after',r'after meals',r'sue[ñn]o',r'cansancio',r'dark neck',r'cuello',r'\bhambre\b',r'fatigue',r'energy crash',r'baj[oó]n',r'siesta',r'niebla mental',r'brain fog'],
 'reversion/control':[r'reverse',r'revertir',r'stabiliz',r'back in control',r'recuperar el control',r'normal readings?',r'prevent diabetes',r'\ba1c\b',r'controlar',r'rango normal',r'volver a'],
}
SPINE=[r'insulin resistance',r'resistencia a la insulina',r'not.*sugar',r'no es el az[uú]car',r'starts? (years )?before',r'empieza antes',r'high insulin',r'insulina alta']  # MARCA: frases de la espina del spine
def has(pats,t): return any(re.search(p,t,re.I) for p in pats)
def product_fit(t):
    if re.search(r'(ceylon|ceil[aá]n).*(cinnamon|canela)|(cinnamon|canela).*(ceylon|ceil[aá]n)|(cinnamon|canela).*mct|mct.*(cinnamon|canela)',t,re.I): return 100,'GEMELO (Ceilán+MCT)'
    if re.search(r'\bcinnamon\b|\bcanela\b',t,re.I): return 92,'Canela'
    if re.search(r'berberin|alpha[- ]?lipoic|\br-?ala\b|blood sugar (support|complex|supplement)|suplemento.*(glucosa|az[uú]car)|glucose support|na-rala',t,re.I): return 72,'Suplemento glucosa adyacente'
    if re.search(r'h[ií]gado graso|fatty liver|liver (detox|support|enzyme)',t,re.I): return 66,'Hígado (adyacente)'
    if re.search(r'glucos[ae]|az[uú]car|diabet|prediab|insulin',t,re.I): return 40,'Nicho glucosa (otro formato)'
    return 15,'Off-fit'
def modality(t): return bool(re.search(r'parche|patch|gel de glucosa|hipogel|sensor|cat[eé]ter|bomba de insulina|crema|dermatit|\bpiel\b|\bskin\b|monitor|glucometer|edulcorante|stevia|splenda|sweeten',t,re.I))
def risks(t):
    r=[]
    if re.search(r'stop taking metformin|deja(r)? (la )?metformina|metformin is bringing|metformin wrecked|dejar la metformina|off (your )?meds|sin (medicaci|f[aá]rmaco)',t,re.I): r.append('ataca/deja metformina')
    if re.search(r'\b\d{1,3}%\b|drops? blood sugar|\d+ ?mg/dl|de \d{3} a \d{2,3}|a1c.*\d\.\d',t,re.I): r.append('cifras')
    if re.search(r'reverse (your )?diabetes|revertir la diabetes|\bcure\b|curar la diabetes|ya no soy (pre)?diab',t,re.I): r.append('revertir/cura')
    return r
def perf(a):
    s=a.get('performance_score') or 0; return 100 if s>=91 else (80 if s>=81 else (60 if s>=61 else 45))
def lang(t): return 'ES' if re.search(r'[ñ¿¡]|az[uú]car|resistencia a la insulina|hígado|canela|glucosa',t,re.I) and not re.search(r'\byour\b|\bthe\b|blood sugar',t) else 'EN'

rows=[]
for a in ads:
    body=a.get('body') or ''; tx=a.get('transcript') or ''
    T=(body+' \n '+tx).strip()
    if not T: continue
    A=perf(a); matched=[k for k in ANGLES if has(ANGLES[k],T)]
    B=min(100,len(matched)*22+(18 if has(SPINE,T) else 0))
    C,pd=product_fit(T)
    if modality(T): C=min(C,35); pd+=' (no-oral)'
    lg=lang(tx or body); D=100 if lg=='ES' else 72
    rk=risks(T); E=max(40,100-30*len(rk))
    comp=round(0.25*A+0.30*B+0.25*C+0.10*D+0.10*E,1)
    if C>=90 and lg=='ES' and not rk: act='CLONAR DIRECTO ⭐'
    elif C>=90: act='CLONAR (adaptar)'
    elif B>=44 and C>=66: act='MOLDE DE ÁNGULO'
    elif C>=66: act='REFERENCIA'
    else: act='bajo fit'
    rows.append({**a,'lang':lg,'producto':pd,'angulos':matched,'riesgos':rk,'A':A,'B':B,'C':C,'D':D,'E':E,'IMIT':comp,'accion':act,
                 'has_tx':bool(tx.strip()),'page_type':a.get('page_type')})
rows.sort(key=lambda x:-x['IMIT'])
json.dump(rows,open(f"{V}/gethookd_scored_audio.json",'w',encoding='utf-8'),ensure_ascii=False,indent=1)

def clip(t,n): return re.sub(r'[ \t]+',' ',(t or '')).strip()[:n]
# ---------- DOC 1: SCORE (audio) ----------
L=["# SCORE DE IMITABILIDAD (con AUDIO) — 95 ads vs Marca3",
"> Re-scoreado usando **copy + transcripción del audio** (más preciso que solo el caption). Índice IMIT 0-100.",
"","## Rúbrica","| Dim | Peso | |","|---|---|---|",
"| A Performance real (gethookd) | 25% | winning100/optimized80/growing60 |",
"| B Fit de ángulo (nuestros 5 ángulos + espina) | 30% | |",
"| C Fit de producto (Ceilán+MCT=100…otro formato≤40) | 25% | |",
"| D Idioma (ES=100/EN=72) | 10% | |",
"| E Compliance (−30 por claim riesgoso) | 10% | |","",
"| # | IMIT | Perf | Idi | Producto | Marca | Ángulos | Acción |","|---|---|---|---|---|---|---|---|"]
for i,r in enumerate(rows,1):
    L.append(f"| {i} | {r['IMIT']} | {r['performance_title']} | {r['lang']} | {r['producto']} | {clip(r['brand'],20)} | {'/'.join(x.split('/')[0] for x in r['angulos'])} | {r['accion']} |")
open(f"{V}/SCORE ADS vs MARCA3 (audio).md",'w',encoding='utf-8').write("\n".join(L))

# ---------- DOC 2: GUIONES por tier ----------
G=["# GUIONES GANADORES (transcripción de audio) — ordenados por imitabilidad vs Marca3",
"> Guión completo (Whisper) + copy + hook + ángulo + link de cada ad ganador del board **canela winner**. Ordenados por Índice de Imitabilidad (IMIT).",
"**Leyenda:** ⭐ clonar directo · 🇪🇸 español · ⚠️ compliance a adaptar.",""]
tiers=[("🥇 CLONAR (gemelos de tu producto)",lambda r:r['accion'].startswith('CLONAR')),
       ("🥈 MOLDE DE ÁNGULO",lambda r:r['accion']=='MOLDE DE ÁNGULO'),
       ("🥉 REFERENCIA (winners del nicho)",lambda r:r['accion']=='REFERENCIA')]
for title,cond in tiers:
    sel=[r for r in rows if cond(r)]
    G.append(f"\n# {title}  ({len(sel)})\n")
    for r in sel:
        bd=('🇪🇸' if r['lang']=='ES' else '🇬🇧')+(' ⚠️' if r['riesgos'] else '')+(' 📄'+str(r['page_type']) if r.get('page_type') else '')
        G.append(f"## IMIT {r['IMIT']} · {r['brand']} {bd}")
        G.append(f"- **Producto:** {r['producto']} · **Perf:** {r['performance_title']} · **Ángulos:** {', '.join(r['angulos']) or '—'} · **{r['days_active']}d**")
        if r['riesgos']: G.append(f"- ⚠️ Compliance: {', '.join(r['riesgos'])} (copiar estructura, no el claim)")
        G.append(f"- Ad Library: {r['adlib']}  ·  Landing: {r.get('landing_page') or '—'}")
        if (r.get('body') or '').strip():
            G.append(f"- **COPY:** {clip(r['body'],700)}")
        if r['has_tx']:
            G.append(f"- **GUIÓN (audio):** {clip(r['transcript'],2500)}")
        else:
            G.append("- **Guión (audio):** _(sin locución / video mudo)_")
        G.append("")
open(f"{V}/GUIONES GANADORES vs MARCA3.md",'w',encoding='utf-8').write("\n".join(G))

from collections import Counter
print("scored:",len(rows))
print("acción:",dict(Counter(r['accion'] for r in rows)))
print("\nCLONABLES (gemelos):")
for r in [x for x in rows if x['accion'].startswith('CLONAR')]:
    print(f"  IMIT {r['IMIT']} · {r['lang']} · {r['brand']} · {r['producto']} · tx:{'sí' if r['has_tx'] else 'no'}")

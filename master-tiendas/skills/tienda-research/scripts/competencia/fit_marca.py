import json, re, io, sys
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
V="marca3/v3.1"  # MARCA: carpeta de salida del research de la marca (se corre desde la raiz D:/apify)
ads=json.load(open(f"{V}/gethookd_transcripts_full.json",encoding='utf-8'))

# ================= ADN de MARCA3 (de la investigación) =================
# --- AVATARES (DOC 15) ---
AVATARES={  # MARCA: avatares del spine de la marca (DOC 15)
 'Core "hace todo bien y el cuerpo le avisa"':[r'hago todo bien',r'como bien',r'comí bien',r'camino (después|todos)',r'hago ejercicio',r'a[uú]n as[ií]',r'aunque.*(dieta|camin|ejercicio)',r'sigo.*(subiendo|igual)',r'a pesar de',r'doing everything',r'eat(ing)? right',r'walking every day'],
 'Sub-A Preventivo por síntoma visible':[r'manchas.*cuello',r'cuello (oscuro|manchado)',r'acantosis',r'grasa abdominal',r'\bpanza\b',r'verrugas',r'skin tags?',r'dark neck',r'antojos',r'sue[ñn]o despu[eé]s de comer',r'siesta',r'cansancio despu[eé]s'],
 'Sub-B T2 en metformina (reducir dependencia)':[r'metformina',r'metformin',r'la pastilla',r'mi medicamento',r'no depender',r'dejar de tomar',r'reducir la dosis'],
 'Sub-C Buscador de reversión total':[r'revert',r'revers',r'\bketo\b',r'ayuno',r'low[- ]carb',r'dej[eé].*(az[uú]car|harina)',r'cambi[eé].*aliment'],
 'Sub-D SOP/PCOS (mujer)':[r'\bsop\b',r'ovario',r'\bpcos\b',r'hormonal',r'menstrua',r'testosterona',r'perimenopaus'],
}
# --- DESEOS / MENSAJE (DOC 18, ponderados por PI) ---
DESEOS={  # MARCA: deseos del spine (DOC 18)
 'D1 Revertir / recuperar el control':(1.00,[r'revert',r'revers',r'recuperar el control',r'volver a.*normal',r'rango normal',r'back in control',r'prevent diabetes',r'ya no soy (pre)?diab',r'normal again',r'controlar (mi|tu|el) (az[uú]car|glucosa)']),
 'D2 Resistencia a la insulina / atacar la causa':(0.90,[r'resistencia a la insulina',r'insulin resistance',r'la causa',r'root cause',r'\bpuerta\b',r'glut4',r'insulina alta',r'high insulin',r'no es el az[uú]car',r'not.*sugar',r'c[eé]lulas? no',r'grifo',r'desag[uü]e']),
 'D3 Natural, no más fármacos':(0.70,[r'natural',r'sin qu[ií]micos',r'sin f[aá]rmacos',r'hierbas',r'no (quiero )?pastillas',r'naturally',r'sin medicamento']),
 'D4 Canela (vehículo)':(0.50,[r'canela',r'cinnamon',r'ceylon',r'ceil[aá]n']),
 'D5 Dejar / no depender de metformina':(0.50,[r'dejar (la )?metformina',r'no depender',r'sin metformina',r'off (your )?meds',r'reducir.*medicamento',r'hoy no.*metformina',r"today.*metformin"]),
}
# --- MECANISMO (DOC 19: UMP/UMS/USP) ---
MECA={  # MARCA: mecanismo del spine (DOC 19)
 'UMP puerta trabada / des-culpar':[r'\bpuerta\b',r'\bdoor\b',r'grifo',r'desag[uü]e',r'\bdrain\b',r'glut4',r'c[eé]lulas? no (responden|reciben)',r'no es tu culpa',r'no es.*disciplina',r'not your fault',r'not.*discipline',r'willpower',r'es biolog[ií]a',r'not about effort'],
 'UMS Ceilán 12:1 + MCT + bajo-cumarina':[r'ceylon',r'ceil[aá]n',r'cassia',r'coumarin',r'cumarina',r'\bmct\b',r'12:1',r'absorci[oó]n',r'absorb',r'liver[- ]safe',r'suspend'],
 'USP ataca la causa que la pastilla ignora':[r'ataca la causa',r'root cause',r'la pastilla.*(ignora|no)',r'mitad del problema',r'only.*half',r'no soluciona la causa',r'half.*problem'],
}
# --- TONO (DOC 20): esperanza/reversión/des-culpar/familia > miedo/drama ---
TONO_POS=[r'esperanza',r'tranquil',r'alivio',r'feliz',r'familia',r'hijos',r'nietos',r'esposo',r'esposa',r'reversible',r'no es tu culpa',r'sigue haciéndolo',r'keep.*doing',r'recuper',r'volver a.*(comer|dormir|vivir)',r'stable',r'estable']
TONO_MIEDO=[r'amputaci',r'ceguera',r'di[aá]lisis',r'\bmuerte\b',r'\bdie\b',r'morir',r'sentencia de muerte',r'complicaciones graves']

def hits(pats,t): return [p for p in pats if re.search(p,t,re.I)]
def any_hit(pats,t): return any(re.search(p,t,re.I) for p in pats)
def product_fit(t):
    if re.search(r'(ceylon|ceil[aá]n).*(cinnamon|canela)|(cinnamon|canela).*(ceylon|ceil[aá]n)|(cinnamon|canela).*mct|mct.*(cinnamon|canela)',t,re.I): return 100,'GEMELO (Ceilán+MCT)'
    if re.search(r'\bcinnamon\b|\bcanela\b',t,re.I): return 90,'Canela'
    if re.search(r'berberin|alpha[- ]?lipoic|\br-?ala\b|na-rala|blood sugar (support|complex)|suplemento.*(glucosa|az[uú]car)',t,re.I): return 68,'Suplemento glucosa adyacente'
    if re.search(r'h[ií]gado graso|fatty liver|liver support',t,re.I): return 62,'Hígado'
    if re.search(r'glucos[ae]|az[uú]car|diabet|insulin',t,re.I): return 35,'Nicho glucosa (otro formato)'
    return 12,'Off'
def modality(t): return bool(re.search(r'parche|patch|gel de glucosa|hipogel|sensor|cat[eé]ter|crema|dermatit|\bskin\b|\bpiel\b|monitor|edulcorante|stevia|splenda',t,re.I))
def risks(t):
    r=[]
    if re.search(r'stop taking metformin|deja(r)? (la )?metformina|metformin is bringing|metformin wrecked|off (your )?meds',t,re.I): r.append('ataca/deja metformina')
    if re.search(r'\b\d{1,3}%\b|\d+ ?mg/dl|de \d{3} a \d{2,3}|a1c.*\d\.\d|drops? blood sugar',t,re.I): r.append('cifras')
    if re.search(r'reverse (your )?diabetes|revertir la diabetes|\bcure\b|curar la diabetes',t,re.I): r.append('revertir/cura')
    return r
def perf(a):
    s=a.get('performance_score') or 0; return 100 if s>=91 else (80 if s>=81 else (60 if s>=61 else 45))
def lang(t): return 'ES' if re.search(r'[ñ¿¡]|az[uú]car|resistencia a la insulina|hígado|canela|glucosa',t,re.I) and not re.search(r'\byour\b|\bthe\b|blood sugar',t) else 'EN'

rows=[]
for a in ads:
    body=a.get('body') or ''; tx=a.get('transcript') or ''
    T=(body+' \n '+tx).strip()
    if not T: continue
    # AVATAR
    av=[k for k,p in AVATARES.items() if any_hit(p,T)]
    FIT_AV=min(100,len(av)*45) if av else 0
    # DESEO (ponderado por PI)
    des=[(k,w) for k,(w,p) in DESEOS.items() if any_hit(p,T)]
    FIT_DES=min(100,round(sum(w for _,w in des)/2.0*100)) if des else 0   # 2.0 ≈ suma de pesos "saludable"
    # MECANISMO
    mec=[k for k,p in MECA.items() if any_hit(p,T)]
    FIT_MEC=min(100,len(mec)*40) if mec else 0
    # PRODUCTO
    C,pd=product_fit(T)
    if modality(T): C=min(C,30); pd+=' (no-oral)'
    # TONO
    pos=len(hits(TONO_POS,T)); mie=len(hits(TONO_MIEDO,T))
    FIT_TONO=min(100, 40+pos*15 - (15 if mie>pos else 0))
    # IDIOMA
    lg=lang(tx or body); FIT_IDI=100 if lg=='ES' else 70
    rk=risks(T)
    # COMPUESTO (pesos estratégicos)
    FIT=round(0.22*FIT_DES+0.20*FIT_MEC+0.15*FIT_AV+0.20*C+0.10*FIT_TONO+0.08*FIT_IDI+0.05*perf(a),1)
    # acción
    if C>=90 and lg=='ES' and not rk: act='CLONAR DIRECTO ⭐'
    elif C>=90 and FIT_MEC>0: act='CLONAR (adaptar idioma/compliance)'
    elif FIT_MEC>=40 and FIT_DES>=45: act='MOLDE DE MENSAJE/MECANISMO'
    elif C>=62 or FIT_DES>=45: act='REFERENCIA'
    else: act='bajo fit marca'
    rows.append({**a,'lang':lg,'producto':pd,'avatar':av,'deseos':[k for k,_ in des],'mecanismo':mec,
        'FIT_AV':FIT_AV,'FIT_DES':FIT_DES,'FIT_MEC':FIT_MEC,'FIT_PROD':C,'FIT_TONO':FIT_TONO,'FIT_IDI':FIT_IDI,
        'FIT':FIT,'riesgos':rk,'accion':act,'has_tx':bool(tx.strip())})
rows.sort(key=lambda x:-x['FIT'])
json.dump(rows,open(f"{V}/gethookd_fit_marca.json",'w',encoding='utf-8'),ensure_ascii=False,indent=1)

def clip(t,n): return re.sub(r'[ \t]+',' ',(t or '')).strip()[:n]
def short(lst): return ' + '.join(x.split(' ')[0] for x in lst) if lst else '—'
L=["# FIT DE MARCA POR AD — 95 winners vs ADN de Marca3",
"> No es un score genérico: cada ad se puntúa por **qué tan bien encaja con la estrategia de Marca3** — su **avatar**, su **mensaje/deseo**, su **mecanismo**, su **producto**, su **tono** e **idioma**. Todo derivado de la investigación (DOC 15 avatar · DOC 18 deseos · DOC 19 mecanismo · DOC 20 tono).",
"",
"## Ejes del FIT (y su peso)",
"| Eje | Peso | Contra qué de Marca3 |",
"|---|---|---|",
"| **Deseo / Mensaje** | 22% | Los 5 deseos top (Revertir PI100 · Resistencia insulina PI82 · Natural · Canela · Dejar metformina), ponderados por PI |",
"| **Mecanismo** | 20% | UMP puerta trabada/des-culpar · UMS Ceilán 12:1+MCT+cumarina · USP ataca la causa |",
"| **Producto** | 20% | Gemelo Ceilán+MCT=100 · canela=90 · adyacente=68 · otro formato≤30 |",
"| **Avatar** | 15% | Core + Sub-A síntoma · Sub-B metformina · Sub-C reversión · Sub-D SOP |",
"| **Tono** | 10% | Esperanza/reversión/des-culpar/familia > miedo-solo |",
"| **Idioma** | 8% | ES=100 · EN=70 |",
"| **Performance** | 5% | Score gethookd |",
"",
"**Acción:** ⭐ CLONAR DIRECTO · CLONAR (adaptar) · MOLDE DE MENSAJE/MECANISMO · REFERENCIA · bajo fit.",
"\n---\n",
"## Ranking por FIT de marca\n",
"| # | FIT | Idi | Producto | Avatar | Deseo | Mecanismo | Tono | Marca | Acción |",
"|---|---|---|---|---|---|---|---|---|---|"]
for i,r in enumerate(rows,1):
    L.append(f"| {i} | **{r['FIT']}** | {r['lang']} | {r['producto']} | {short(r['avatar'])} | {short(r['deseos'])} | {short(r['mecanismo'])} | {r['FIT_TONO']} | {clip(r['brand'],16)} | {r['accion']} |")
L.append("\n---\n## Fichas detalladas (top por FIT)\n")
for i,r in enumerate(rows,1):
    if r['accion']=='bajo fit marca' and i>40: continue
    bd=('🇪🇸' if r['lang']=='ES' else '🇬🇧')+(' ⚠️' if r['riesgos'] else '')
    L.append(f"### #{i} · FIT {r['FIT']} · {r['brand']} {bd}")
    L.append(f"- **Desglose:** Deseo {r['FIT_DES']} · Mecanismo {r['FIT_MEC']} · Producto {r['FIT_PROD']} · Avatar {r['FIT_AV']} · Tono {r['FIT_TONO']} · Idioma {r['FIT_IDI']}")
    L.append(f"- **Avatar que toca:** {', '.join(r['avatar']) or '— (ninguno de los nuestros)'}")
    L.append(f"- **Deseo/mensaje:** {', '.join(r['deseos']) or '—'}")
    L.append(f"- **Mecanismo:** {', '.join(r['mecanismo']) or '—'}")
    if r['riesgos']: L.append(f"- ⚠️ **Compliance:** {', '.join(r['riesgos'])}")
    L.append(f"- Ad Library: {r['adlib']} · Acción: **{r['accion']}**")
    L.append(f"- Copy: {clip(r.get('body'),160)}")
    L.append("")
open(f"{V}/FIT DE MARCA POR AD.md",'w',encoding='utf-8').write("\n".join(L))
from collections import Counter
print("scored:",len(rows),"| acción:",dict(Counter(r['accion'] for r in rows)))
print("\nTOP 12 por FIT de marca:")
for r in rows[:12]:
    print(f"  FIT {r['FIT']:>5} · {r['lang']} · {clip(r['brand'],22):<22} · av:{short(r['avatar'])[:22]:<22} des:{short(r['deseos'])[:20]:<20} mec:{short(r['mecanismo'])[:16]}")

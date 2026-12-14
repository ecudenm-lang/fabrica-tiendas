import json, sys
# Motor v3.1 — DOCS (genera DATA QUALITY REPORT, CLUSTER_REPORT, DOC 14 desde la fundación)
# Uso: python v31_docs.py <V31_dir>
V31 = sys.argv[1]
st = json.load(open(f"{V31}/_stats.json", encoding='utf-8'))
pi = json.load(open(f"{V31}/_pi.json", encoding='utf-8'))
bank = json.load(open(f"{V31}/_bank.json", encoding='utf-8'))
pv, pii = pi['venta'], pi['intel']
NCLEAN = st['clean']

# etiquetas legibles del nicho SALUD VISUAL
LAB = {
'vista_cansada':'Vista cansada / fatiga visual','vision_borrosa':'Visión borrosa','vision_nocturna':'Visión nocturna / deslumbramiento',
'presbicia_leer':'Presbicia / no leer de cerca','moscas_volantes':'Moscas volantes (floaters)','ojo_seco':'Ojo seco / irritación',
'sensibilidad_luz':'Sensibilidad a la luz','fatiga_pantallas':'Fatiga por pantallas / luz azul','ojos_llorosos':'Ojos llorosos / lagrimeo',
'dolor_cabeza_ocular':'Dolor de cabeza / ojos pesados','cataratas':'Cataratas','macular_dmae':'Degeneración macular (DMAE)',
'glaucoma':'Glaucoma','retinopatia':'Retinopatía / retina','miedo_ceguera':'Miedo a la ceguera','vista_empeora':'La vista empeora cada año',
'fatalismo_edad':'Fatalismo "es la edad"','luteina':'Luteína / zeaxantina','proteger_macula':'Proteger la mácula / pigmento macular',
'luz_azul_dano':'Daño por luz azul / UV','antioxidante_radicales':'Antioxidantes / radicales libres','absorcion_directa':'Absorción directa al ojo (spray)',
'ejercicios_ojos':'Ejercicios para los ojos','lentes_graduados':'Lentes / graduación','cirugia_laser':'Cirugía / láser / LASIK',
'gotas_ojos':'Gotas / colirio','suplemento_ocular':'Suplemento ocular (Ocuvite/AREDS)','remedio_natural':'Remedios naturales',
'obj_funciona':'Objeción: ¿funciona?','obj_estafa':'Objeción: estafa/milagro','obj_precio':'Objeción: precio',
'obj_spray_raro':'Objeción: aplicarse spray en el ojo','obj_natural_vs_farma':'Natural vs. fármaco/cirugía','obj_ya_probe_todo':'Ya probé todo',
'deseo_ver_claro':'Deseo: ver claro de nuevo','deseo_dejar_lentes':'Deseo: dejar los lentes','deseo_manejar':'Deseo: volver a manejar',
'deseo_leer':'Deseo: volver a leer','deseo_independencia':'Deseo: independencia','identidad_envejecer':'Identidad: envejecer',
'identidad_dependiente':'Identidad: ser una carga',
}
def lab(t): return LAB.get(t,t)

bt=st['by_source_type']; real=bt.get('RAW_CONFESSION',0)+bt.get('REVIEW',0)
pct=lambda n: f"{round(100*n/NCLEAN,1)}%" if NCLEAN else "0%"
topplat = max(st['by_platform'].items(), key=lambda x:x[1])[0] if st['by_platform'] else '—'
mk=st['by_market']

# ---------- DATA QUALITY REPORT ----------
d=["# DATA QUALITY REPORT — Corpus Salud Visual (Marca4) MX-ES / US","*Motor de Research v3.1 · generado ANTES de interpretar (gate bloqueante)*\n",
"## 1. Volumen",
f"- Filas crudas obtenidas: **{st['raw_total']:,}**",
f"- Eliminadas (vacías/cortas <4 palabras): **{st['short']:,}**",
f"- Eliminadas (duplicado/near-dup intra-plataforma): **{st['dup']:,}**",
f"- **Confesiones limpias finales: {NCLEAN:,}**\n",
"## 2. Distribución por plataforma",
"| Plataforma | Filas | % |","|---|---|---|"]
for p,n in sorted(st['by_platform'].items(),key=lambda x:-x[1]): d.append(f"| {p} | {n:,} | {pct(n)} |")
d+=["\n## 3. Distribución por MERCADO (pool)","| Pool | Filas | Uso |","|---|---|---|",
f"| {st['pools']['venta']} (español) | {mk.get(st['pools']['venta'],0):,} | Lanzamiento — ÚNICO que va a copy |",
f"| {st['pools']['intel']} (inglés) | {mk.get(st['pools']['intel'],0):,} | Inteligencia — mecanismo/arbitraje, NO copy directo |",
f"| {st['pools']['comp']} (competidor) | {mk.get(st['pools']['comp'],0):,} | Mapa de competidores + vacíos, peso 0 en PI de deseo |",
"\n## 4. Distribución por TIPO DE FUENTE (jerarquía v3.1)","| Tipo | Filas | % | Peso en PI de deseo |","|---|---|---|---|",
f"| RAW_CONFESSION (cliente real) | {bt.get('RAW_CONFESSION',0):,} | {pct(bt.get('RAW_CONFESSION',0))} | 1.0 |",
f"| REVIEW (reseña de producto) | {bt.get('REVIEW',0):,} | {pct(bt.get('REVIEW',0))} | 1.0 |",
f"| CREATOR_CONTENT (oftalmólogo/influencer) | {bt.get('CREATOR_CONTENT',0):,} | {pct(bt.get('CREATOR_CONTENT',0))} | 0.25 (down-weight) |",
f"| COMPETITOR_CLAIM (marca/ad) | {bt.get('COMPETITOR_CLAIM',0):,} | {pct(bt.get('COMPETITOR_CLAIM',0))} | 0.0 (excluido del deseo) |",
f"\n**Voz real de cliente (RAW+REVIEW) = {real:,} ({pct(real)})** → base para deseos/dolores.",
"\n## 5. Distribución por idioma (detectado)","| Idioma | Filas |","|---|---|"]
for l,n in sorted(st['by_lang'].items(),key=lambda x:-x[1])[:8]: d.append(f"| {l} | {n:,} |")
# alertas automáticas (§6 del Spec)
alerts=[]
if st['by_platform'] and max(st['by_platform'].values())/max(1,NCLEAN) > 0.6:
    alerts.append(f"- ⚠️ **Sesgo de plataforma:** `{topplat}` aporta >60% del corpus.")
venta_n=mk.get(st['pools']['venta'],0)
if venta_n and real/max(1,NCLEAN) < 0.4:
    alerts.append("- ⚠️ **Corpus débil en evidencia peso-1.0:** RAW+REVIEW < 40%.")
if NCLEAN and bt.get('CREATOR_CONTENT',0)/NCLEAN > 0.3:
    alerts.append("- ⚠️ **CREATOR_CONTENT > 30%:** riesgo de leer marketing como voz de mercado (ya down-weighted en PI).")
if not alerts: alerts=["- Sin alertas automáticas de balance disparadas."]
d+=["\n## 6. Sesgos y alertas del corpus (automáticas)"]+alerts
d+=["\n## 7. Huecos declarados",
"- Reseñas de producto en **español-MX** (marketplace): reforzar MercadoLibre + Amazon MX/ES de suplementos de luteína/vista.",
"- **Pool competidor:** reseñas 1-3★ de listings de luteína top (Ocuvite/PreserVision/genéricos) + copy de ads DTC de vista (TrendTrack/Ad Library MX-ES).",
"- Voz del **avatar 45-70 (presbicia/cataratas/DMAE)**: audiencia vive más en YouTube/Facebook que en TikTok — confirmar cobertura.",
"- Escepticismo específico al **formato spray en el ojo** (objeción clave del producto): confirmar volumen.",
"\n## 8. Confiabilidad del research",
"| Dimensión | Nivel | Razón |","|---|---|---|",
f"| Deseos / dolores (venta) | **{'ALTA' if real>=1500 else 'MEDIA' if real>=400 else 'BAJA (parcial)'}** | {real:,} confesiones reales |",
"| Sofisticación / arbitraje | **MEDIA-ALTA** | doble pool; ES-MX inferido, confirmar con TrendTrack |",
"| Reseñas de producto MX | **por verificar** | depende del volumen MercadoLibre/Amazon MX |",
"| Competidores / oferta | **MEDIA** | claims + reseñas 1-3★; reforzar con Ad Library |",
"| Mecanismo causal (UMP) | **BAJA (hipótesis)** | la data prueba la queja, no la eficacia fisiológica de la luteína tópica |",
"\n**Veredicto del gate:** PASA / PASA-CON-RESERVAS / FALLA — decidir según volumen y alertas arriba antes de abrir Capa 3."]
open(f"{V31}/DATA QUALITY REPORT.md","w",encoding='utf-8').write("\n".join(d))

# ---------- CLUSTER_REPORT ----------
c=["# CLUSTER_REPORT — Scoring transparente por cluster","*Motor v3.1 · Marca4 (salud visual) · fuente: PI_SCORES.csv*",
f"*corpus: {NCLEAN:,} confesiones limpias*\n",
"## Fórmula PI","```","PI = (0.60·freq_norm + 0.40·reson_norm) · penalización_viral",
"freq_norm  = log1p(freq_ponderada)/log1p(max) ·100   (peso por fuente: RAW/REVIEW=1.0, CREATOR=0.25, COMPETITOR=0)",
"reson_norm = log1p(Σ engagement-percentil-por-plataforma)/log1p(max) ·100",
"penalización = 0.85 si un solo post aporta >60% de la resonancia del cluster (viral_share)","```\n",
"## Ranking VENTA (ES-MX) vs INTELIGENCIA (US) + delta","| Cluster | PI venta | PI intel | Δ (v-i) | freq real | viral | RAW | REVIEW | CREATOR |",
"|---|---|---|---|---|---|---|---|---|"]
for t,dd in sorted(pv.items(),key=lambda x:-x[1]['PI']):
    di=pii.get(t,{}); delta=round(dd['PI']-di.get('PI',0),1); bs=dd['by_source']
    flag='⚠️' if dd['viral_share']>0.6 else ''
    c.append(f"| {lab(t)} | {dd['PI']} | {di.get('PI','-')} | {delta:+} | {dd['freq_raw']} | {dd['viral_share']}{flag} | {bs.get('RAW_CONFESSION',0)} | {bs.get('REVIEW',0)} | {bs.get('CREATOR_CONTENT',0)} |")
c+=["\n## Lectura",
"- **Δ positivo alto** = tema más fuerte en ES-MX que en US → gancho de lanzamiento. **Δ negativo** = más fuerte en US → capa de prueba/inteligencia importable (arbitraje).",
"- **CREATOR alto vs RAW bajo** en un cluster = tema empujado por creadores más que sentido por clientes → tratar con cautela.",
"- Clusters con ⚠️ viral: el ranking depende de un post viral → el ítem se desvía al banco de hooks, no valida deseo de masa."]
if pv: c.append(f"- Cluster líder venta: **{lab(sorted(pv.items(),key=lambda x:-x[1]['PI'])[0][0])}**." + (f" Cluster líder intel: **{lab(sorted(pii.items(),key=lambda x:-x[1]['PI'])[0][0])}**." if pii else ""))
open(f"{V31}/CLUSTER_REPORT.md","w",encoding='utf-8').write("\n".join(c))

# ---------- DOC 14 ----------
e=["# DOC 14 — Banco de Evidencia Canónico","*Motor v3.1 · Marca4 (salud visual) · fuente única de verdad citable. Todo doc downstream cita IDs de aquí.*\n",
"## Cómo funciona",
f"- El banco completo vive en **`evidence_bank.csv`** ({NCLEAN:,} filas). Este .md documenta el esquema y lista las evidencias-ancla top por cluster.",
"- **Regla madre:** ningún documento afirma algo sin citar un ID de este banco (formato `EVxxxxxxxxxxxx`).",
"- **Regla de jerarquía:** `TEAM_SEED`/`INFERENCE` **NUNCA** son prueba. Solo `RAW_CONFESSION` y `REVIEW` prueban deseo/dolor; `CREATOR_CONTENT` es contexto (peso 0.25); `COMPETITOR_CLAIM` va al mapa de competidores.",
"\n## Esquema (columnas de evidence_bank.csv)",
"| Campo | Descripción |","|---|---|",
"| id | ID único `EV`+hash |","| platform | reddit/tiktok/youtube/instagram/amazon/mercadolibre/facebook/web |",
"| source_tag | corrida de origen (ej. tiktok-comments-ES) |","| source_type | RAW_CONFESSION / REVIEW / CREATOR_CONTENT / COMPETITOR_CLAIM |",
"| market | pool (venta_ESMX / intel_US / competidor) |","| lang | idioma detectado |","| engagement | likes/upvotes/helpful |","| res_pct | percentil de engagement en su plataforma |",
"| rating | estrellas (si es reseña) |","| is_competitor | voz de/sobre competidor |","| cluster / themes | tema(s) asignado(s) |","| url | referencia de origen |","| text | cita textual verbatim |",
"\n## Evidencias-ancla top por cluster (citar estos IDs)"]
for t,dd in sorted(pv.items(),key=lambda x:-x[1]['PI'])[:16]:
    e.append(f"\n### {lab(t)}  (`{t}`, PI-venta {dd['PI']})")
    for q in bank.get(t,[])[:5]:
        e.append(f"- `{q['id']}` [{q['type']}·{q['platform']}·{q['market']}·{q['eng']}]: \"{q['text']}\"")
open(f"{V31}/DOC 14 — Banco de Evidencia Canónico.md","w",encoding='utf-8').write("\n".join(e))
print("Generados: DATA QUALITY REPORT.md, CLUSTER_REPORT.md, DOC 14 — Banco de Evidencia Canónico.md")
print("+ (fundación) evidence_bank.csv, PI_SCORES.csv")

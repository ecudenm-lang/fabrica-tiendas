import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
# CONSOLIDADO ejecutivo Marca3 (7 pestañas, tier-lists). Lee _pi.json del motor.
# Uso: python build_xlsx.py <V31_dir>
V31 = sys.argv[1]
pi = json.load(open(f"{V31}/_pi.json", encoding='utf-8'))
st = json.load(open(f"{V31}/_stats.json", encoding='utf-8'))
pv, pii = pi['venta'], pi['intel']

def docpath(name): return f"{V31}\\{name}.docx"
DOCS = {
 '00':'DOC 00 — Master Spine (Veredicto Estratégico)','15':'DOC 15 — Retrato del Cliente (Avatar Core + Sub-avatares)',
 '16':'DOC 16 — Banco de Lenguaje, Hooks e Identidad Reclamada','17':'DOC 17 — Ranking, Sofisticación, Conciencia y Estrategia',
 '18':'DOC 18 — Mapa y Validación de Deseos de Masa','19':'DOC 19 — UMP-UMS-USP (Mecanismos Únicos)',
 '20':'DOC 20 — Mapa de Dolores + Buyer Psychology','10':'DOC 10 — Los 5 Ángulos + Briefs de Producción',
 'F0':'FASE 0 — Marca3 Diabetes MX-ES','CD':'COMPETITOR_DISCOVERY'}
LAB = {
'revertir_prediabetes':'Revertir / recuperar el control','ala_acido':'Ácido alfa lipoico','dieta_lowcarb':'Dieta/low-carb/ayuno',
'resistencia_insulina':'Resistencia a la insulina','obj_natural_vs_farma':'Natural vs. fármaco','canela':'Canela',
'metformina_exp':'Experiencia con metformina','miedo_complicaciones':'Miedo a complicaciones','grasa_abdominal':'Grasa abdominal/panza',
'acantosis_cuello':'Manchas oscuras cuello','picos_glucosa':'Picos de glucosa','puerta_celula':'Puerta de la célula',
'antojos_azucar':'Antojos de azúcar/pan','miedo_diagnostico':'Miedo/shock del diagnóstico','hormigueo_pies':'Hormigueo/neuropatía',
'fatiga_post_comida':'Sueño/cansancio tras comer','obj_precio':'Objeción: precio','deseo_dejar_meds':'Deseo: dejar meds',
'orina_sed':'Orina frecuente / sed','deseo_bajar_a1c':'Deseo: bajar A1c'}
def lab(t): return LAB.get(t,t)
def tier(p): return 'S' if p>=90 else 'A' if p>=80 else 'B' if p>=65 else 'C'
TIERFILL={'S':'F4B942','A':'A9D08E','B':'FFE699','C':'F4B183'}
NAVY='1F3864'; HDR=Font(bold=True,color='FFFFFF',size=11); HFILL=PatternFill('solid',fgColor=NAVY)
TITLE=Font(bold=True,size=16,color=NAVY); SUB=Font(bold=True,size=12,color=NAVY)
thin=Side(style='thin',color='BFBFBF'); BORD=Border(thin,thin,thin,thin)
WRAP=Alignment(wrap_text=True,vertical='top'); CTR=Alignment(horizontal='center',vertical='center')
wb=Workbook()
def style_header(ws,row,n):
    for c in range(1,n+1):
        cell=ws.cell(row=row,column=c); cell.font=HDR; cell.fill=HFILL; cell.alignment=Alignment(wrap_text=True,vertical='center'); cell.border=BORD
def borders(ws,r1,r2,n):
    for r in range(r1,r2+1):
        for c in range(1,n+1):
            cell=ws.cell(row=r,column=c); cell.border=BORD
            if not cell.alignment.wrap_text: cell.alignment=WRAP
def tiercell(ws,row,col,t):
    cell=ws.cell(row=row,column=col,value=t); cell.fill=PatternFill('solid',fgColor=TIERFILL.get(t,'D9D9D9')); cell.alignment=CTR; cell.font=Font(bold=True); cell.border=BORD
def link(ws,row,col,docid,text):
    cell=ws.cell(row=row,column=col,value=text); cell.hyperlink=docpath(DOCS[docid]); cell.font=Font(color='0563C1',underline='single'); cell.border=BORD

# TAB 1 RESUMEN
ws=wb.active; ws.title='Resumen'
ws['A1']='RESEARCH CONSOLIDADO — Marca3 (Canela Ceilán 12:1 + MCT) · Lanzamiento MX-ES'; ws['A1'].font=TITLE
ws['A2']=f"Corpus real: {st['clean']:,} confesiones limpias · {len(st['by_platform'])} plataformas × 2 idiomas · Motor de Research v3.1 (PUBLICABLE)"; ws['A2'].font=Font(italic=True,color='808080')
r=4; ws.cell(r,1,'PRODUCTO').font=SUB; r+=1
for k,v in [('Producto','Marca3 — Canela de Ceilán 12:1 + MCT, softgels'),
('Atributos','Extracto Ceilán concentrado 12:1 (bajo en cumarina) + aceite MCT (absorción)'),
('Formato','Softgels · azúcar en sangre / prediabetes / T2'),
('Mercado','Lanzamiento MX+ES (es) · Inteligencia EE.UU. (en) · Categoría: diabetes/resistencia a la insulina'),
('Precio / garantía','$39.95 entrada / 60 días (competidor Primal: $29.95 / 90 días → igualar)')]:
    ws.cell(r,1,k).font=Font(bold=True); ws.cell(r,2,v); r+=1
r+=1; ws.cell(r,1,'VEREDICTO EN UNA LÍNEA').font=SUB; r+=1
ws.cell(r,1,'El mercado ES-MX no quiere "controlar" la diabetes: quiere REVERTIRLA y ya cree que la causa es la resistencia a la insulina. Marca3 entra como el destrabador de la puerta de la célula (Ceilán 12:1 + MCT), montándose en un deseo ya masivo y nativo.')
ws.cell(r,1).alignment=WRAP; ws.merge_cells(start_row=r,start_column=1,end_row=r,end_column=6); ws.row_dimensions[r].height=45; r+=2
ws.cell(r,1,'RECOMENDACIÓN GO-TO-MARKET').font=SUB; r+=1
for k,v in [('1. Apuntar a','Adulto MX/ES pre/diabético que "hace todo bien" y aún así sube de peso/tiene síntomas'),
('2. Gancho','El síntoma vivido (sueño tras comer, antojos, grasa abdominal, manchas cuello)'),
('3. Gran idea','"No es el azúcar ni tu disciplina — es la puerta de tus células trabada"'),
('4. Producto','El destrabador: canela Ceilán 12:1 + MCT, bajo en cumarina'),
('5. Promesa','Atacar la causa de raíz / recuperar el control (NO "revertir la diabetes")'),
('6. Villano','La metformina que "solo empuja el azúcar" + comida (validado en ES)'),
('7. Prueba','Asociación canela-glucosa + diferenciador 12:1/cumarina + garantía'),
('8. Tono','Esperanza/reversión + des-culpabilización; cero "milagro" (compliance)')]:
    ws.cell(r,1,k).font=Font(bold=True); ws.cell(r,2,v); r+=1
r+=1; ws.cell(r,1,'ÍNDICE DE DOCUMENTOS (clic para abrir)').font=SUB; r+=1
for did,desc in [('00','Master Spine — veredicto consolidado'),('15','Avatar Core + Sub-avatares'),('16','Banco de Lenguaje y Hooks'),
('17','Conciencia / Sofisticación / Estrategia'),('18','Deseos de Masa (PI)'),('19','UMP/UMS/USP — Mecanismos'),
('20','Dolores + Buyer Psychology'),('10','Los 5 Ángulos + Briefs'),('F0','Fase 0 — Intake y competencia')]:
    link(ws,r,1,did,f'📄 DOC {did if did!="F0" else "FASE 0"} — {desc}'); r+=1
ws.column_dimensions['A'].width=34; ws.column_dimensions['B'].width=72
for c in 'CDEF': ws.column_dimensions[c].width=13

# TAB 2 COMPETENCIA
ws=wb.create_sheet('Competencia')
ws['A1']='COMPETENCIA (TrendTrack + landings)'; ws['A1'].font=TITLE
link(ws,2,1,'CD','📄 Fuente: COMPETITOR_DISCOVERY')
hdr=['Competidor','Dominio','Ángulo / Gran idea','Mercado','Debilidad / Hueco','Relevancia']; hr=4
for c,h in enumerate(hdr,1): ws.cell(hr,c,h)
style_header(ws,hr,len(hdr))
comp=[
('Primal Remedies','ejemplo.com','Gemelo Ceilán+MCT, "sin efectos de fármacos"','HK/US (en)','Te gana en oferta ($29.95/90d); en español no está','REF'),
('Virelia','ejemplo.com','Cassia vs Ceilán/cumarina + "pull sugar out of your cells"','US (en)','En inglés → hueco de arbitraje en español','A'),
('Fling — Sugar Guard','ejemplo.com','Gomitas Ceilán, "fasting glucose −29%"','US (en)','Formato gomita; sin español','A'),
('Valley Point','ejemplo.com','Gotas 2ml/día, "root cause of insulin resistance"','US (en)','Sin presencia ES','B'),
('Glucora / Glucoracy','ejemplo.com','Berberina','US/AR','Otro mecanismo (berberina, no canela)','B'),
('Nutrissa','ejemplo.com','Ácido alfa lipoico (ALA)','US','ALA, no canela; posicionamiento distinto','B'),
('Clínicas del Azúcar','(Facebook Ads MX)','Servicio de clínicas, 286K likes','MX (es)','Es servicio, no producto → hueco de autocuidado natural','A'),
]
r=hr+1
for row in comp:
    for c,v in enumerate(row[:5],1): ws.cell(r,c,v)
    t=row[5]
    if t=='REF':
        cell=ws.cell(r,6,'REF'); cell.alignment=CTR; cell.fill=PatternFill('solid',fgColor='D9D9D9'); cell.border=BORD
    else: tiercell(ws,r,6,t)
    r+=1
borders(ws,hr+1,r-1,6)
for c,w in enumerate([20,24,44,12,42,11],1): ws.column_dimensions[get_column_letter(c)].width=w
ws.freeze_panes='A5'

# TAB 3 AVATARES
ws=wb.create_sheet('Avatares (Tier)')
ws['A1']='AVATARES — Core + Sub-avatares'; ws['A1'].font=TITLE
link(ws,2,1,'15','📄 Fuente: DOC 15')
hdr=['Avatar','Tier','Tipo','Deseo eje','Dolor central','Emoción','Notas']; hr=4
for c,h in enumerate(hdr,1): ws.cell(hr,c,h)
style_header(ws,hr,len(hdr))
av=[
('Core: "hace todo bien y el cuerpo le avisa"','S','Core','Revertir / recuperar el control','Síntomas en silencio + miedo a complicaciones','Susto + esperanza','Núcleo. Prefiere natural, quiere no depender de metformina.'),
('Sub A: Preventivo por SÍNTOMA visible','S','Sub','Quitarse manchas/grasa/antojos','Acantosis, grasa abdominal, antojos','Vergüenza + confusión','GANCHO #1 (síntoma vivido). Lidera el frío.'),
('Sub B: T2 en metformina','A','Sub','Dejar / no depender de meds','Miedo a que la pastilla "dañe" (riñón)','Miedo + deseo autonomía','"No la dejes, súmale". Villano-metformina convierte.'),
('Sub C: Buscador de reversión total','A','Sub','Revertir con protocolo','Prediabetes/T2 reciente','Determinación','Cluster reversión PI 96 (parte en reddit EN).'),
]
r=hr+1
for row in av:
    ws.cell(r,1,row[0]); tiercell(ws,r,2,row[1])
    for c,v in enumerate(row[2:],3): ws.cell(r,c,v)
    r+=1
borders(ws,hr+1,r-1,7)
for c,w in enumerate([30,7,10,24,30,20,42],1): ws.column_dimensions[get_column_letter(c)].width=w
ws.freeze_panes='A5'

# TAB 4 DESEOS PI (data real)
ws=wb.create_sheet('Deseos (PI Tier)')
ws['A1']='DESEOS / DOLORES — Tier por Índice de Prioridad (data real)'; ws['A1'].font=TITLE
link(ws,2,1,'18','📄 Fuente: DOC 18 + PI_SCORES.csv')
ws.cell(3,1,'Tier: S≥90 · A 80-89 · B 65-79 · C <65 | PI = 0.6·frecuencia + 0.4·resonancia (ponderado por fuente). Pool ES=lanzamiento; EN=inteligencia.').font=Font(italic=True,color='808080')
hdr=['Deseo / Tema','Tier (ES)','PI ES','PI EN','Δ (ES-EN)','n (ES)','Lectura estratégica']; hr=5
for c,h in enumerate(hdr,1): ws.cell(hr,c,h)
style_header(ws,hr,len(hdr))
NOTE={'revertir_prediabetes':'★ Deseo #1. Canalizar el mensaje aquí.','resistencia_insulina':'Marco causal nativo. Δ máximo = arbitraje.',
'canela':'Vehículo pre-validado (vigilar viral).','metformina_exp':'Villano validado en ES (miedo riñón).',
'obj_natural_vs_farma':'Innegociable: "súmale, no reemplaces".','acantosis_cuello':'Síntoma visible = gancho de apertura.',
'grasa_abdominal':'Gancho de apertura (síntoma vivido).','ala_acido':'Competidor Nutrissa; el nicho ya lo conoce.'}
r=hr+1
for th,d in sorted(pv.items(), key=lambda x:-x[1]['PI'])[:16]:
    pen=pii.get(th,{}).get('PI','-'); delta = round(d['PI']-pii.get(th,{}).get('PI',0),1)
    ws.cell(r,1,lab(th)); tiercell(ws,r,2,tier(d['PI']))
    ws.cell(r,3,d['PI']).alignment=CTR; ws.cell(r,4,pen).alignment=CTR; ws.cell(r,5,delta).alignment=CTR; ws.cell(r,6,d['freq_raw']).alignment=CTR
    ws.cell(r,7,NOTE.get(th,'')); r+=1
borders(ws,hr+1,r-1,7)
for c,w in enumerate([28,10,8,8,9,8,46],1): ws.column_dimensions[get_column_letter(c)].width=w
ws.freeze_panes='A6'

# TAB 5 MECANISMOS
ws=wb.create_sheet('Mecanismos (UMP-UMS-USP)')
ws['A1']='MECANISMOS ÚNICOS — UMP / UMS / USP'; ws['A1'].font=TITLE
link(ws,2,1,'19','📄 Fuente: DOC 19')
hdr=['Capa','Nombre de venta','Núcleo en una línea','Sustanciación (gate)','Tier']; hr=4
for c,h in enumerate(hdr,1): ws.cell(hr,c,h)
style_header(ws,hr,len(hdr))
mec=[
('UMP (problema oculto)','"LA PUERTA DE LA CÉLULA TRABADA"','Tienes antojos, sueño y grasa que no baja no por falta de disciplina, sino porque tu insulina está alta y la puerta de tus células no abre','HIPÓTESIS PERSUASIVA (reencuadre creíble, no hecho clínico)','S'),
('UMS (mecanismo solución)','"CANELA DE CEILÁN 12:1 + MCT"','Concentrado 12:1 que apoya la sensibilidad a la insulina + MCT (absorción), bajo en cumarina (a diferencia de la Cassia barata)','Atributo=HECHO; efecto sobre la puerta=HIPÓTESIS','S'),
('USP (resultado que se vende)','"ATACA LA CAUSA QUE LA PASTILLA IGNORA"','Destraba la puerta de tus células y apoya tu azúcar de raíz, sin depender solo de la metformina','Deseo=HECHO; atribución causal=HIPÓTESIS','S'),
]
r=hr+1
for row in mec:
    for c,v in enumerate(row[:4],1): ws.cell(r,c,v)
    tiercell(ws,r,5,row[4]); ws.row_dimensions[r].height=52; r+=1
borders(ws,hr+1,r-1,5)
ws.cell(r+1,1,'Villano ES: la metformina que "solo empuja el azúcar" + comida. Compliance: "apoya/de raíz/recupera el control", NUNCA "revierte/cura la diabetes".').font=Font(italic=True,color='C00000')
for c,w in enumerate([24,34,48,38,7],1): ws.column_dimensions[get_column_letter(c)].width=w
ws.freeze_panes='A5'

# TAB 6 OPORTUNIDADES
ws=wb.create_sheet('Oportunidades y Mejoras')
ws['A1']='OPORTUNIDADES (vacíos de mercado + arbitraje)'; ws['A1'].font=TITLE
link(ws,2,1,'00','📄 Fuente: DOC 00 Master Spine')
hdr=['Oportunidad','Tipo','Por qué es ventaja','Prioridad']; hr=4
for c,h in enumerate(hdr,1): ws.cell(hr,c,h)
style_header(ws,hr,len(hdr))
opp=[
('"Resistencia a la insulina" en español','Ángulo libre','Δ+62 vs US y ~10× menos ads en ES. El mercado ya lo desea pero casi nadie le habla en español.','S'),
('Des-culpar ("no es tu disciplina, es la puerta")','Ángulo libre','Probado en EN, ausente en ES. Potente donde la culpa por el peso/comida es alta.','S'),
('Villano-metformina (miedo a complicaciones)','Ángulo','Validado en VoC ES (riñón/diálisis). "No la dejes, súmale".','S'),
('Cluster de síntomas como hook de apertura','Formato','Sueño tras comer / antojos / grasa abdominal / manchas cuello = reconocimiento instantáneo.','S'),
('Ceilán 12:1 + bajo cumarina vs Cassia','Producto','Diferenciador real vs berberina/ALA y vs canela barata. Virelia ya lo valida en EN.','A'),
('Igualar oferta de Primal (precio+garantía)','Oferta','Primal gana en $29.95/90d vs $39.95/60d. Cerrar la brecha o justificar el premium.','A'),
('Hueco vs Clínicas del Azúcar','Segmento','El gran player MX es servicio, no producto → autocuidado natural desatendido.','A'),
('Ronda 2 hecha: sesgo TikTok resuelto (77%→31%)','Mejora ✅','YouTube ES/EN añadido, saturación confirmada. Confiabilidad ALTA.','—'),
]
r=hr+1
for row in opp:
    for c,v in enumerate(row[:3],1): ws.cell(r,c,v)
    tiercell(ws,r,4,row[3]); r+=1
borders(ws,hr+1,r-1,4)
for c,w in enumerate([42,14,58,10],1): ws.column_dimensions[get_column_letter(c)].width=w
ws.freeze_panes='A5'

# TAB 7 DATOS / CALIDAD
ws=wb.create_sheet('Corpus y Calidad')
ws['A1']='CORPUS Y CALIDAD DEL DATO'; ws['A1'].font=TITLE
link(ws,2,1,'00','📄 Ver DATA QUALITY REPORT / VALIDATION REPORT (.docx en la carpeta)')
r=4
for k,v in [('Confesiones limpias',f"{st['clean']:,}"),('Voz real de cliente',f"{st['by_source_type'].get('RAW_CONFESSION',0)+st['by_source_type'].get('REVIEW',0):,}"),
('Pool venta (ES)',f"{st['by_market'].get('venta_ESMX',0):,}"),('Pool inteligencia (EN)',f"{st['by_market'].get('intel_US',0):,}"),
('Pool competidor',f"{st['by_market'].get('competidor',0):,}"),('Veredicto gate','PASA (sesgo plataforma resuelto en Ronda 2)'),
('Validación','137/137 citas EV-ID resuelven → PUBLICABLE'),('Saturación','Rankings PI estables Ronda 1→2 → confirmada')]:
    ws.cell(r,1,k).font=Font(bold=True); ws.cell(r,2,v); r+=1
ws.column_dimensions['A'].width=28; ws.column_dimensions['B'].width=60

out=f"{V31}\\CONSOLIDADO — Research Marca3 Diabetes.xlsx"
wb.save(out)
print("Guardado:",out)
print("Tabs:",wb.sheetnames)

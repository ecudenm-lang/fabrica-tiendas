# -*- coding: utf-8 -*-
# Cirugía XML: parte del master original y SOLO reemplaza filas de datos.
# No reescribe el libro con openpyxl -> los desplegables (dataValidation) quedan intactos.
import json, os, re, zipfile, shutil
import bz_knowledge as K

BASE=os.path.dirname(os.path.abspath(__file__))
SRC=r"C:/Users/<usuario>/Downloads/MARCA2 CHILE - Growth Guide '26.xlsx"
OUT=r"C:/Users/<usuario>/Downloads/MARCA3 - Growth Guide 26.xlsx"
WORK=os.path.join(BASE,'_xmlbuild')
def load(fn): return json.load(open(os.path.join(BASE,fn),encoding='utf-8'))
ES=load('_es_ads.json'); MX=load('_mx_ads.json')

def fmt(n,dec=2): return ('%.*f'%(dec,n)).replace('.',',')
def money(n): return '$'+fmt(n)
def esc(s):
    s=str(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
    return s.replace('\r\n','\n').replace('\n','&#10;')

# ---- generación de filas (misma lógica del roadmap) ----
def metrics_block(x, total):
    sp=K.Num(x.get('amount_spent')); p=K.purch(x); r=K.roas_of(x)
    clicks=K.Num(x.get('clicks')); impr=K.Num(x.get('impressions')); cpm=K.Num(x.get('cpm'))
    rev=(r*sp) if r is not None else 0.0; cpa=(sp/p) if p else 0.0; aov=(rev/p) if p else 0.0
    cvr=(100*p/clicks) if clicks else 0.0; pos=(100*sp/total) if total else 0.0
    p25v=x.get('video_p25_watched_actions'); thruv=x.get('video_thruplay_watched_actions')
    hv=(thruv not in (None,'Not available')) or (p25v not in (None,'Not available'))
    p25=K.Num(p25v) if p25v not in (None,'Not available') else 0.0
    thru=K.Num(thruv) if thruv not in (None,'Not available') else 0.0
    hook=(100*p25/impr) if (impr and hv) else 0.0; hold=(100*thru/impr) if (impr and hv) else 0.0
    hookline=('Hook (p25/impr): %s%%'%fmt(hook)) if hv else 'Hook: s/d (estático)'
    holdline=('Hold (ThruPlay/impr): %s%%'%fmt(hold)) if hv else 'Hold: s/d (estático)'
    L=['(Análisis 15 días 19/6–3/7)','Amount Spent: %s'%money(sp),'ROAS: %s'%(fmt(r) if r is not None else '0'),
       'CPM: %s'%money(cpm),'CPA: %s'%(money(cpa) if p else '$0'),'CVR: %s%%'%fmt(cvr),
       'AOV: %s'%(money(aov) if p else '$0'),'CPC: %s'%(money(K.Num(x.get('cpc'))) if x.get('cpc') not in (None,'Not available') else '$0'),
       'Frequency: %s'%fmt(K.Num(x.get('frequency'))),'CTR: %s%%'%fmt(K.Num(x.get('ctr'))),
       hookline,holdline,'Impresiones: %d'%int(impr),'Compras: %d'%p,'%% of spend: %s%%'%fmt(pos)]
    return '\n'.join(L)
AVATAR_FULL={'A1 Preventivo':'Avatar 1: PREVENTIVO — sano con diabetes en la familia, quiere prevenir',
 'A2 Prediabetico':'Avatar 2: PREDIABÉTICO — azúcar en el límite, ventana abierta para revertir',
 'A3 Recien Dx':'Avatar 3: RECIÉN DIAGNOSTICADO — shock y culpa, busca qué hacer',
 'A4 Diabetes T2':'Avatar 4: DIABÉTICO TIPO 2 — años con metformina, azúcar aún alta, harto de la pastilla'}
def desire_list(nm):
    if nm.startswith(('B7','B6','B8')): return 'Quiero una alternativa natural tipo Ozempic, sin agujas ni receta'
    if nm.startswith('B9'): return 'Quiero la canela correcta (Ceilán, no Cassia) que sí funcione'
    if nm.startswith(('B2','B18','hf_')): return 'Quiero evitar terminar en diálisis, amputación o ceguera'
    if nm.startswith('B3'): return 'No es mi culpa: quiero saber qué me falta para que baje'
    if nm.startswith(('V4','pr1','PR1','song','SONG')): return 'Quiero recuperar a mi ser querido de la diabetes'
    if nm.startswith('AV1'): return 'Quiero prevenir la diabetes que hay en mi familia'
    if nm.startswith('AV2'): return 'Quiero revertir mi prediabetes mientras estoy a tiempo'
    if nm.startswith('AV3'): return 'Me acaban de diagnosticar y no sé qué hacer'
    if nm[:2] in ('U1','U2','U3','U4','U5','U6'): return 'Quiero entender por qué mi azúcar no baja aunque me cuido'
    return 'Quiero controlar mi diabetes sin depender solo de la pastilla'
def advar(nm): return '🪝Hook' if K.ad_format(nm)=='🎬 Video' else '🖼️ Visual'
def variable(nm):
    m=re.search(r'\(([^)]+)\)',nm)
    if m: return 'Estilo visual: '+m.group(1)
    return 'Creativo base'
def rows_for(ads, land):
    total=sum(K.Num(a.get('amount_spent')) for a in ads)
    ads=sorted(ads, key=lambda a:-K.Num(a.get('amount_spent')))
    out=[]
    for x in ads:
        nm=x['name']; sp=K.Num(x.get('amount_spent')); p=K.purch(x); r=K.roas_of(x)
        msg,emo=K.resolve(nm); win=(p>0 and (r or 0)>=1.8)
        res='Winning Ad' if win else 'Losing Ad'; status='Working' if p>0 else 'Done'
        if r is None: learn='Sin ventas (%s gasto). Alimenta funnel.'%money(sp)
        elif r>=3: learn='ROAS %s · ESCALAR (%d compras).'%(fmt(r),p)
        elif r>=2: learn='ROAS %s · rentable (%d compras).'%(fmt(r),p)
        elif r>=1.5: learn='ROAS %s · break-even.'%fmt(r)
        else: learn='ROAS %s · bajo; revisar.'%fmt(r)
        out.append([status,K.batch(nm),'AI',msg.split('.')[0][:80],AVATAR_FULL[K.avatar(nm)],desire_list(nm),K.aware(nm),
            'Emoción núcleo: %s. Mismo mensaje raíz (hígado/llave) en formato %s.'%(emo,K.ad_format(nm)),
            K.ad_type(nm),K.ad_format(nm),land,'','AD '+x.get('id',''),res,metrics_block(x,total),learn,msg,advar(nm),res,''])
    return out

COLS=[chr(ord('A')+i) for i in range(20)]  # A..T
# ---- helpers XML ----
def read(p): return open(os.path.join(WORK,p),'rb').read().decode('utf-8')       # binario: no altera \r
def write(p,s): open(os.path.join(WORK,p),'wb').write(s.encode('utf-8'))          # binario: byte-exacto

def col_styles(sheetxml, row=3):
    m=re.search(r'<row r="%d"[^>]*?>(.*?)</row>'%row, sheetxml, re.S)
    st={}
    if m:
        for cm in re.finditer(r'<c r="([A-Z]+)%d"([^>]*?)(?:/>|>)'%row, m.group(1)):
            sm=re.search(r'\bs="(\d+)"',cm.group(2)); st[cm.group(1)]=sm.group(1) if sm else None
    return st

def row_xml(rn, values, styles):
    parts=[]
    for i,val in enumerate(values):
        col=COLS[i]; s=styles.get(col)
        sattr=(' s="%s"'%s) if s else ''
        if val is None or val=='':
            parts.append('<c r="%s%d"%s/>'%(col,rn,sattr))
        else:
            parts.append('<c r="%s%d"%s t="inlineStr"><is><t xml:space="preserve">%s</t></is></c>'%(col,rn,sattr,esc(val)))
    return '<row r="%d">%s</row>'%(rn,''.join(parts))

def drop_rows_gt(sheetxml, keep_upto):
    return re.sub(r'<row r="(\d+)"[^>]*?(?:/>|>.*?</row>)',
                  lambda m: m.group(0) if int(m.group(1))<=keep_upto else '', sheetxml, flags=re.S)

def replace_roadmap(fname, rows):
    xml=read(fname)
    styles=col_styles(xml,3)
    xml=drop_rows_gt(xml,2)          # conserva fila 1 (headers) y 2 (COUNTIFS)
    newrows=''.join(row_xml(3+i, r, styles) for i,r in enumerate(rows))
    xml=xml.replace('</sheetData>', newrows+'</sheetData>', 1)
    write(fname,xml)

def set_cell(fname, ref, value):
    xml=read(fname)
    pat=re.compile(r'<c r="%s"([^>]*?)(?:/>|>.*?</c>)'%re.escape(ref), re.S)
    m=pat.search(xml)
    sm=re.search(r'\bs="(\d+)"', m.group(1)) if m else None
    s=sm.group(1) if sm else None
    sattr=(' s="%s"'%s) if s else ''
    if value in (None,''):
        rep='<c r="%s"%s/>'%(ref,sattr)
    else:
        rep='<c r="%s"%s t="inlineStr"><is><t xml:space="preserve">%s</t></is></c>'%(ref,sattr,esc(value))
    if m: xml=xml[:m.start()]+rep+xml[m.end():]
    write(fname,xml)

def clear_below(fname, keep_upto):
    write(fname, drop_rows_gt(read(fname), keep_upto))

# ================= EJECUCIÓN =================
if os.path.isdir(WORK): shutil.rmtree(WORK)
os.makedirs(WORK)
with zipfile.ZipFile(SRC) as z: z.extractall(WORK)

# 1) roadmaps: VT1=sheet5 (ES), VT2=sheet6 (MX)
replace_roadmap('xl/worksheets/sheet5.xml', rows_for(ES,'https://ejemplo.com'))
replace_roadmap('xl/worksheets/sheet6.xml', rows_for(MX,'https://ejemplo.com'))

# 2) renombrar hojas en workbook.xml
wbx=read('xl/workbook.xml')
wbx=wbx.replace('name="VT1 - Linfatico"','name="MARCA3 ES - Canela"')
wbx=wbx.replace('name="VT2 CLOROFILA -  Creative Roadm"','name="MARCA3 MX - Canela"')
write('xl/workbook.xml',wbx)

# rezip preservando TODO el original byte a byte, sustituyendo solo los archivos editados
def rezip_verbatim(edited):
    edited=set(edited)
    if os.path.exists(OUT): os.remove(OUT)
    with zipfile.ZipFile(SRC) as zin, zipfile.ZipFile(OUT,'w',zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename in edited:
                data=open(os.path.join(WORK,item.filename),'rb').read()
            else:
                data=zin.read(item.filename)
            zout.writestr(item, data)

# ===== MODO MÍNIMO: solo roadmaps + rename, resto byte-idéntico al original =====
import sys
if os.environ.get('MINIMAL')=='1':
    rezip_verbatim(['xl/worksheets/sheet5.xml','xl/worksheets/sheet6.xml','xl/workbook.xml'])
    print('OK MÍNIMO (verbatim) ->',OUT); sys.exit(0)

# 3) Overview=sheet1
set_cell('xl/worksheets/sheet1.xml','H1','MARCA3 — Canela de Ceilán 12:1 + MCT')
for c in ['H12','H16','H20','H24']: set_cell('xl/worksheets/sheet1.xml',c,'—')

# 4) Avatars=sheet7 (B1..E1 = lista del desplegable)
set_cell('xl/worksheets/sheet7.xml','B1',AVATAR_FULL['A1 Preventivo'])
set_cell('xl/worksheets/sheet7.xml','C1',AVATAR_FULL['A2 Prediabetico'])
set_cell('xl/worksheets/sheet7.xml','D1',AVATAR_FULL['A3 Recien Dx'])
set_cell('xl/worksheets/sheet7.xml','E1',AVATAR_FULL['A4 Diabetes T2'])
set_cell('xl/worksheets/sheet7.xml','F1',None)

# 5) Mass Desires=sheet8 (A3.. = lista del desplegable)
desires=['Quiero controlar mi diabetes sin depender solo de la pastilla',
 'Quiero bajar mi azúcar de raíz, no solo el número del día',
 'Quiero dejar la metformina o al menos sus efectos secundarios (baño, náuseas)',
 'Quiero una alternativa natural tipo Ozempic, sin agujas ni receta',
 'Quiero entender por qué mi azúcar no baja aunque me cuido',
 'No es mi culpa: quiero saber qué me falta para que baje',
 'Quiero evitar terminar en diálisis, amputación o ceguera',
 'Quiero frenar el hormigueo/ardor en mis pies',
 'Quiero dormir sin levantarme 3-4 veces al baño',
 'Quiero dejar de sentir fatiga y sueño después de comer',
 'Quiero proteger mis riñones, mi vista y mis nervios',
 'Quiero revertir mi prediabetes mientras estoy a tiempo',
 'Quiero prevenir la diabetes que hay en mi familia',
 'Me acaban de diagnosticar y no sé qué hacer',
 'Quiero la canela correcta (Ceilán, no Cassia) que sí funcione',
 'Quiero recuperar a mi ser querido de la diabetes',
 'Quiero dejar de tener miedo a las complicaciones',
 'Quiero energía estable sin bajones de azúcar',
 'Quiero cuidar mi A1C sin sumar más pastillas',
 'Quiero una solución simple: una cápsula al día, sin dietas imposibles',
 'Quiero dejar de sentirme un cliente "tratado" y no sano',
 'Quiero controlar mis antojos de dulce',
 'Quiero comprar en un lugar seguro y con garantía',
 'Quiero resultados en semanas, no en años']
md='xl/worksheets/sheet8.xml'; mdx=read(md); mdst=col_styles(mdx,3)
mdx=drop_rows_gt(mdx,2)
mdrows=''.join(row_xml(3+i,[d],{'A':mdst.get('A')}) for i,d in enumerate(desires))
mdx=mdx.replace('</sheetData>', mdrows+'</sheetData>',1); write(md,mdx)

# 6) Awareness=sheet9 (fila3 producto+preguntas; limpiar ejemplo 4-7)
aw='xl/worksheets/sheet9.xml'
awvals=['Marca3 (Canela de Ceilán + MCT)',
 '¿Cuál es la mejor oferta de Marca3 y qué garantía tiene?',
 '¿Marca3 con MCT funciona de verdad? ¿Ceilán vs Cassia?',
 '¿Sirve la canela de Ceilán para bajar el azúcar? ¿Es mejor alternativa que la metformina/Ozempic?',
 'Me cuido y tomo mi pastilla pero mi A1C no baja, ¿qué me falta?',
 '¿Por qué amanezco con el azúcar alta si no comí nada? (el hígado la produce de noche)']
for i,v in enumerate(awvals): set_cell(aw, chr(ord('A')+i)+'3', v)
awx=read(aw); awx=re.sub(r'<row r="([4-7])"[^>]*?(?:/>|>.*?</row>)','',awx,flags=re.S); write(aw,awx)

# 7) Features to Benefits=sheet10 (filas 3-8)
fbf='xl/worksheets/sheet10.xml'; fbx=read(fbf); fbst=col_styles(fbx,3)
feats=[('Marca3','Canela de Ceilán 12:1 concentrada','apoyar el equilibrio del azúcar desde la raíz (el hígado)','Controlar mi diabetes sin más pastillas'),
 ('Marca3','Aceite MCT como vehículo','que el principio activo se absorba y llegue a donde se necesita','Que el suplemento de verdad funcione'),
 ('Marca3','Ceilán sin cumarina (no Cassia)','tomarla a diario de forma segura sin estresar el hígado','Cuidar mi hígado y mi salud'),
 ('Marca3','1 softgel al día','una rutina simple sin dietas imposibles','Una solución fácil de sostener'),
 ('Marca3','Pouch de 60 días','mes y medio de tratamiento continuo','Ver resultados en semanas'),
 ('Marca3','Complemento (no reemplaza medicación)','usarlo junto a tu médico, no en su lugar','Tranquilidad y respaldo')]
fbx=drop_rows_gt(fbx,2)
fbrows=''.join(row_xml(3+i,list(f)+['']*16,fbst) for i,f in enumerate(feats))
# row_xml usa 20 cols; recorto a 4 reales -> relleno vacío ok
fbx=fbx.replace('</sheetData>', fbrows+'</sheetData>',1); write(fbf,fbx)

# 8) vaciar registros Marca2: CRO=sheet2, CRO Roadmap=sheet3, Creators=sheet11 (mantener headers)
clear_below('xl/worksheets/sheet2.xml',2)
clear_below('xl/worksheets/sheet3.xml',2)
clear_below('xl/worksheets/sheet11.xml',3)

# ---- rezip verbatim: solo sustituye las hojas editadas, el resto byte-idéntico ----
rezip_verbatim([
 'xl/worksheets/sheet5.xml','xl/worksheets/sheet6.xml',   # roadmaps ES/MX
 'xl/workbook.xml',                                        # rename
 'xl/worksheets/sheet1.xml',                               # Overview
 'xl/worksheets/sheet7.xml','xl/worksheets/sheet8.xml',    # Avatars, Mass Desires
 'xl/worksheets/sheet9.xml','xl/worksheets/sheet10.xml',   # Awareness, Features
 'xl/worksheets/sheet2.xml','xl/worksheets/sheet3.xml','xl/worksheets/sheet11.xml',  # CRO, CRO Roadmap, Creators
])
print('OK ->',OUT)

import json, os, re, sys, hashlib, math, csv, bisect
from collections import defaultdict, Counter
try:
    from langdetect import detect, DetectorFactory; DetectorFactory.seed=0
    HAVE_LD=True
except Exception:
    HAVE_LD=False

# Motor de Research v3.1 — FUNDACIÓN (ingesta + dedup + jerarquía de fuentes + clustering + PI transparente)
# Producto: Marca4 (spray de luteína/caléndula + vit E) · nicho salud visual / vista cansada / cataratas / DMAE / presbicia
# Uso: python v31_foundation.py <SC_dir_con_raw> <V31_dir_salida>
SC = sys.argv[1]; V31 = sys.argv[2]
RAW = f"{SC}/raw"

# nombres de pool (parametrizados; venta = idioma de lanzamiento = único que va a copy)
P_VENTA='venta_ESMX'; P_INTEL='intel_US'; P_COMP='competidor'; P_CL='venta_CL'  # MARCA: pools -> marca.idioma / marca.pais (venta) + mercado de inteligencia

# ---------- jerarquía de fuentes: source_tag -> (source_type, pool, platform) ----------
# source_type ∈ RAW_CONFESSION | REVIEW | CREATOR_CONTENT | COMPETITOR_CLAIM (TEAM_SEED/INFERENCE no entran por aquí)
SRC = {  # MARCA: fuentes por pool = tags de config/sources.json (research.fuentes)
 # POOL VENTA (español ES/MX) — manda para copy
 'reddit-ES':          ('RAW_CONFESSION',  P_VENTA, 'reddit'),
 'tiktok-comments-ES': ('RAW_CONFESSION',  P_VENTA, 'tiktok'),
 'youtube-comments-ES':('RAW_CONFESSION',  P_VENTA, 'youtube'),
 'instagram-ES':       ('RAW_CONFESSION',  P_VENTA, 'instagram'),
 'amazon-ES':          ('REVIEW',          P_VENTA, 'amazon'),
 'mercadolibre-MX':    ('REVIEW',          P_VENTA, 'mercadolibre'),
 'tiktok-ES':          ('CREATOR_CONTENT', P_VENTA, 'tiktok'),      # captions -> creador (o competidor si es promo)
 'instagram-cap-ES':   ('CREATOR_CONTENT', P_VENTA, 'instagram'),
 # POOL CHILE (7-sep-2026): voces chilenas — youtube/tiktok de cuentas CL + resenas MercadoLibre CL
 'cl/youtube-comments-CL':      ('RAW_CONFESSION', P_CL, 'youtube'),
 'cl/tiktok-comments-CL':       ('RAW_CONFESSION', P_CL, 'tiktok'),
 'cl/ml-reviews-CL_solo_chile': ('REVIEW',         P_CL, 'mercadolibre'),
 'cl/ml-reviews-CL_resto':      ('REVIEW',         P_VENTA, 'mercadolibre'),  # MX/BR/AR del catalogo .cl -> refuerza el hueco de resenas del pool MX
 # POOL INTELIGENCIA (inglés US) — mecanismo/arbitraje, NUNCA copy directo
 'reddit-EN':          ('RAW_CONFESSION',  P_INTEL, 'reddit'),
 'amazon-US':          ('REVIEW',          P_INTEL, 'amazon'),
 'youtube-comments-EN':('RAW_CONFESSION',  P_INTEL, 'youtube'),
 'tiktok-comments-EN': ('RAW_CONFESSION',  P_INTEL, 'tiktok'),
 # POOL COMPETIDOR — claims + reseñas 1-3★ del rival; peso 0 en PI de deseo (defensivo/ofensivo)
 'facebook-ads-comp':  ('COMPETITOR_CLAIM',P_COMP,  'facebook'),
 'amazon-comp':        ('REVIEW',          P_COMP,  'amazon'),      # reseñas 1-3★ del competidor (WEAKNESS)
 'site-comp':          ('COMPETITOR_CLAIM',P_COMP,  'web'),
}

PROMO = ['link en bio','disponible en','cómpralo','compralo','pídelo','pidelo','descuento','envío gratis','envio gratis',
 'oferta','shop now','order now','% off','swipe up','dm para','escríbenos','patrocinado','#ad','sponsored','use code',
 'código','codigo','cupón','cupon','añade al carrito','agota','www.','.com','.mx','tienda','promoción','promocion',
 'compra el','adquiere','pedidos','whatsapp','envíos','envios','link in bio','buy now','get yours']

ENG_KEYS=['reviewLikes','diggCount','upVotes','score','voteCount','likes','likesCount','likeCount','numberOfHelpful','helpfulCount','helpfulVotes','repliesCount','replyCount','replyCommentTotal','numberOfComments','commentsCount']
URL_KEYS=['url','webVideoUrl','videoWebUrl','postUrl','permalink','link','submittedVideoUrl']

def pick(d,keys):
    for k in keys:
        v=d.get(k)
        if v not in (None,'',0): return v
    return None
def text_of(d):
    # caso Facebook Ads Library: el copy vive anidado en snapshot.body.text (+ title/link_description)
    snap=d.get('snapshot')
    if isinstance(snap,dict):
        body=snap.get('body'); body=body.get('text') if isinstance(body,dict) else body
        parts=[p for p in [snap.get('title'), body, snap.get('link_description')] if p and len(str(p))>3]
        if parts: return ' '.join(str(p) for p in parts)[:1500]
    t=pick(d,['text','body','comment','content','caption','selftext','reviewText','message'])
    title=d.get('title')
    if title and t and str(title).lower() not in str(t).lower(): return f"{title}. {t}"
    return t or title
def eng_of(d):
    tot=0
    for k in ENG_KEYS:
        v=d.get(k)
        if isinstance(v,(int,float)): tot+=v
    return int(tot)
def norm(t):
    t=re.sub(r'http\S+','',t.lower()); t=re.sub(r'[^\w\sáéíóúñ]',' ',t); return re.sub(r'\s+',' ',t).strip()
def lang_of(txt,pool):
    if HAVE_LD:
        try:
            return detect(txt[:200])
        except Exception: pass
    return 'es' if pool in (P_VENTA,) else 'en'

# ---------- taxonomía de clusters del nicho SALUD VISUAL (bilingüe ES/EN) ----------
THEMES={  # MARCA: taxonomia de clusters del NICHO (se reescribe por producto)
# --- SÍNTOMAS VIVIDOS (los mejores hooks de apertura) ---
'vista_cansada':['vista cansada','ojos cansados','fatiga visual','cansancio ocular','eye strain','tired eyes','vista fatigada','se me cansan los ojos'],
'vision_borrosa':['vision borrosa','veo borroso','borroso','blurry vision','blurred','se me nubla la vista','veo nublado','no enfoco','desenfocado'],
'vision_nocturna':['manejar de noche','conducir de noche','veo mal de noche','night driving','deslumbramiento','glare','halos','luces me molestan','no veo de noche'],
'presbicia_leer':['no puedo leer','letra chica','letra pequeña','necesito lentes para leer','presbicia','vista cansada de cerca','alejar el celular','estirar el brazo','reading glasses','need glasses to read'],
'moscas_volantes':['moscas volantes','floaters','puntitos','telarañas','manchitas flotantes','hilos en la vista','veo puntos','spots in vision'],
'ojo_seco':['ojo seco','ojos secos','dry eyes','resequedad','ardor en los ojos','irritacion','irritados','picazon','arenilla','sensacion de arena'],
'sensibilidad_luz':['sensibilidad a la luz','me molesta la luz','light sensitivity','fotofobia','me lastima el sol','molestia con la luz'],
'fatiga_pantallas':['pantalla','celular','computadora','screen','horas frente a la pantalla','luz azul','blue light','trabajo en compu','frente al monitor','despues de la compu'],
'ojos_llorosos':['ojos llorosos','lagrimeo','watery eyes','me lloran los ojos','ojos aguados'],
'dolor_cabeza_ocular':['dolor de cabeza','headache','me duele la cabeza','cansancio y dolor de ojos','presion en los ojos','ojos pesados'],
# --- ENFERMEDAD / MIEDO ---
'cataratas':['cataratas','cataract','me operaron de cataratas','nube en el ojo','opacidad','vista opaca','como neblina'],
'macular_dmae':['degeneracion macular','macular','dmae','amd','mancha en el centro','pierdo el centro','vista central','age related macular'],
'glaucoma':['glaucoma','presion en el ojo','presion ocular','presion intraocular','pierdo vision lateral','vision de tunel'],
'retinopatia':['retinopatia','retina','desprendimiento','diabetic retinopathy','daño en la retina'],
'miedo_ceguera':['quedarme ciego','perder la vista','ceguera','blindness','no ver a mis nietos','miedo a no ver','dejar de ver','me voy a quedar ciego'],
'vista_empeora':['cada vez veo peor','me va empeorando','va a peor','getting worse','pierdo vista','sube la graduacion','mi graduacion aumenta','worse every year'],
'fatalismo_edad':['es la edad','ya estoy viejo','a mi edad','es normal con los años','it is just aging','cosa de viejos','con los años se pierde'],
# --- MECANISMO / EDUCACIÓN (la espina de Marca4) ---
'luteina':['luteina','lutein','zeaxantina','zeaxanthin','carotenoides','caléndula','calendula','marigold'],
'proteger_macula':['proteger la macula','pigmento macular','macular pigment','filtro natural','protege la retina','densidad macular','protege la vista'],
'luz_azul_dano':['luz azul','blue light','radiacion','rayos uv','uv','proteger de las pantallas','filtro de luz','oxidacion por luz'],
'antioxidante_radicales':['antioxidante','radicales libres','free radicals','estres oxidativo','oxidative stress','nutre el ojo','vitamina e','vitamina a','vitamina c','omega'],
'absorcion_directa':['absorcion directa','directo al ojo','por el parpado','spray','no pastillas','sin tragar','llega al ojo','se absorbe mejor','biodisponibilidad','en gotas'],
'ejercicios_ojos':['ejercicios para los ojos','eye exercises','descansar la vista','regla 20 20 20','parpadear','entrenar la vista','gimnasia ocular'],
# --- CHILE: sistema de salud, quirofano, inyecciones, comprador familiar ---
'sistema_salud_cl':['fonasa','isapre','ges','bono pad','lista de espera','hora medica','hora con el','consultorio','cesfam','hospital publico','meses esperando','interconsulta','auge'],
'esperar_madure':['que madure','esperar a que madure','todavia no esta madura','no esta lista para operar','cuando este mas avanzada','hay que esperar'],
'inyecciones_ojo':['inyeccion','inyecciones','pinchazo en el ojo','antiangiogenico','avastin','lucentis','eylea','me pinchan','retinologo'],
'cirugia_fallida':['me operaron y','quede peor','despues de la operacion','quedo peor','sigo igual','no recupero','no volvio a ver','mala practica','mala praxis','demande'],
'comprador_familiar':['mi mama','mi papa','mi madre','mi padre','mi abuela','mi abuelo','mi esposo','mi esposa','mi marido','mi suegra','para mi mami','para mi viejita','para mi viejito','mi hermana','mi hijo'],
'resultado_notado':['note mejoria','he notado','noto mejoria','mejoro','veo mejor','mas nitido','ya no me','a la semana','a los dias','al mes'],
'sin_resultado':['no note','no vi cambio','ningun cambio','no me hizo nada','no sirvio','no sirve','no funciono','dinero mal gastado','placebo','sin resultado','no he visto resultado'],
'desconfianza_etiqueta':['no indica','no dice cuanto','sin registro','isp','no se lee','falsificacion','falso','gramaje','sin informacion'],
# --- SOLUCIONES PROBADAS / COMPETIDORES ---
'lentes_graduados':['lentes','anteojos','gafas','glasses','graduacion','me gradue','optometrista','oftalmologo','cambiar de lentes','lupa','bifocales','progresivos'],
'cirugia_laser':['cirugia','laser','lasik','operacion','operarme','surgery','me operaron','cirugia de cataratas','lente intraocular'],
'gotas_ojos':['gotas','colirio','eye drops','lagrimas artificiales','visine','gotas para los ojos','gotas lubricantes'],
'suplemento_ocular':['suplemento','ocuvite','preservision','macuvision','vitaminas para los ojos','pastillas para la vista','eye vitamins','areds','vitaminas para la vista'],
'remedio_natural':['zanahoria','remedios naturales','natural','casero','miel','manzanilla','remedio de la abuela','sin quimicos'],
# --- OBJECIONES ---
'obj_funciona':['de verdad funciona','si sirve','does it work','really work','sera cierto','funcionará','me funcionará','sirve de verdad'],
'obj_estafa':['estafa','scam','milagro','fraude','snake oil','waste of money','charlatan','no creo en','puro cuento','sacadinero','timo'],
'obj_precio':['muy caro','carisimo','precio','expensive','no me alcanza','no puedo pagar','vale la pena el precio'],
'obj_spray_raro':['ponerse algo en el ojo','directo al ojo suena','en el parpado','me da miedo el ojo','no me atrevo','raro echarse spray','como en el ojo'],
'obj_natural_vs_farma':['natural','sin quimicos','no quiero pastillas','prefiero natural','sin cirugia','sin operarme','sin medicamento'],
'obj_ya_probe_todo':['ya probe de todo','probe de todo','tried everything','nada funciona','nada me sirve','nothing works','ya nada me ayuda'],
# --- DESEOS ---
'deseo_ver_claro':['volver a ver bien','ver claro','ver nitido','see clearly','recuperar la vista','ver como antes','ver con nitidez','vista de aguila'],
'deseo_dejar_lentes':['sin lentes','quitarme los lentes','dejar los lentes','without glasses','no depender de lentes','no usar lupa','ya no necesito lentes'],
'deseo_manejar':['volver a manejar','manejar tranquilo','conducir sin miedo','drive at night again','volver a conducir'],
'deseo_leer':['volver a leer','leer sin lentes','read again','leer a mis nietos','leer el celular','leer un libro','leer las etiquetas'],
'deseo_independencia':['no depender de nadie','valerme solo','seguir trabajando','no ser una carga','independiente','poder solo'],
# --- IDENTIDAD ---
'identidad_envejecer':['me siento viejo','ya no soy el de antes','me hago viejo','the old me','me estoy acabando','ya no sirvo'],
'identidad_dependiente':['depender de otros','ser una carga','necesito ayuda','no poder solo','dar lastima'],
}

# ---------- ingesta ----------
rows=[]; raw_total=0; short=0; dup=0
seen=set()
for tag,(stype0,pool,plat) in SRC.items():
    path=f"{RAW}/{tag}.json"; tag=tag.split("/")[-1]
    try: items=json.load(open(path,encoding='utf-8'))
    except Exception as e: print('skip',tag,'-',e); continue
    for d in items:
        raw_total+=1
        txt=text_of(d)
        if not txt or len(str(txt).split())<4: short+=1; continue
        txt=str(txt).strip(); n=norm(txt)
        if len(n.split())<4: short+=1; continue
        key=(plat,hashlib.md5(n[:200].encode()).hexdigest())
        if key in seen: dup+=1; continue
        seen.add(key)
        stype=stype0
        promo=bool(d.get('isAd') or d.get('isSponsored'))
        if stype=='CREATOR_CONTENT':
            tl=txt.lower()
            if promo or sum(1 for p in PROMO if p in tl)>=2:
                stype='COMPETITOR_CLAIM'
        rid=hashlib.md5((tag+str(d.get('id') or d.get('reviewId') or d.get('cid') or d.get('commentId') or n[:60])).encode()).hexdigest()[:12]
        is_comp = (stype=='COMPETITOR_CLAIM') or (pool==P_COMP)
        rows.append({'id':'EV'+rid,'platform':plat,'source_tag':tag,'source_type':stype,'market':pool,
            'text':txt[:1500],'engagement':eng_of(d),'rating':d.get('rating') if d.get('rating') is not None else d.get('reviewRating'),
            'url':pick(d,URL_KEYS) or '','lang':lang_of(txt,pool),'is_competitor':is_comp})

# resonancia (percentil de engagement intra-plataforma) + temas
byplat=defaultdict(list)
for r in rows: byplat[r['platform']].append(r['engagement'])
sortedplat={p:sorted(v) for p,v in byplat.items()}
def pct(p,v):
    a=sortedplat[p]; i=bisect.bisect_left(a,v); return round(i/max(1,len(a)-1),4)
for r in rows:
    r['res_pct']=pct(r['platform'],r['engagement'])
    tl=r['text'].lower()
    r['themes']=[t for t,kw in THEMES.items() if any(k in tl for k in kw)]
    r['cluster']=r['themes'][0] if r['themes'] else 'unclustered'

# ---------- evidence_bank.csv (banco canónico citable) ----------
cols=['id','platform','source_tag','source_type','market','lang','engagement','res_pct','rating','is_competitor','cluster','themes','url','text']
with open(f"{V31}/evidence_bank.csv","w",encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(cols)
    for r in rows:
        w.writerow([r['id'],r['platform'],r['source_tag'],r['source_type'],r['market'],r['lang'],r['engagement'],
            r['res_pct'],r['rating'] if r['rating'] is not None else '',r['is_competitor'],r['cluster'],
            '|'.join(r['themes']),r['url'],r['text'].replace('\n',' ')])

# ---------- PI transparente, ponderado por fuente (solo pools venta e inteligencia) ----------
SW={'RAW_CONFESSION':1.0,'REVIEW':1.0,'CREATOR_CONTENT':0.25,'COMPETITOR_CLAIM':0.0}
def compute_pi(market):
    cs=[r for r in rows if r['market']==market]
    freq_raw=defaultdict(int); freq_w=defaultdict(float); reson=defaultdict(float)
    top_single=defaultdict(float); nsrc=defaultdict(lambda:Counter())
    for r in cs:
        w=SW[r['source_type']]
        for t in r['themes']:
            freq_raw[t]+=1; freq_w[t]+=w; reson[t]+=r['res_pct']*w
            top_single[t]=max(top_single[t], r['res_pct']*w)
            nsrc[t][r['source_type']]+=1
    if not freq_w: return {}
    fmax=math.log1p(max(freq_w.values())); rmax=math.log1p(max(reson.values()) or 1)
    out={}
    for t in freq_w:
        fn=math.log1p(freq_w[t])/fmax*100 if fmax else 0
        rn=math.log1p(reson[t])/rmax*100 if rmax else 0
        viral_share=round(top_single[t]/reson[t],3) if reson[t] else 0
        penalty=0.85 if viral_share>0.6 else 1.0
        pi=round((0.6*fn+0.4*rn)*penalty,1)
        out[t]={'freq_raw':freq_raw[t],'freq_w':round(freq_w[t],1),'resonance':round(reson[t],2),
            'freq_norm':round(fn,1),'reson_norm':round(rn,1),'viral_share':viral_share,
            'penalty':penalty,'PI':pi,'by_source':dict(nsrc[t])}
    return out
pi_v=compute_pi(P_VENTA); pi_i=compute_pi(P_INTEL); pi_c=compute_pi(P_CL)

with open(f"{V31}/PI_SCORES.csv","w",encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['pool','cluster','PI','freq_raw','freq_weighted','resonance','freq_norm','reson_norm','viral_share','penalty','n_raw_confession','n_review','n_creator'])
    for pool,pi in [(P_VENTA,pi_v),(P_INTEL,pi_i),(P_CL,pi_c)]:
        for t,d in sorted(pi.items(),key=lambda x:-x[1]['PI']):
            bs=d['by_source']
            w.writerow([pool,t,d['PI'],d['freq_raw'],d['freq_w'],d['resonance'],d['freq_norm'],d['reson_norm'],
                d['viral_share'],d['penalty'],bs.get('RAW_CONFESSION',0),bs.get('REVIEW',0),bs.get('CREATOR_CONTENT',0)])

# ---------- stats + respaldos para reportes ----------
stats={'raw_total':raw_total,'short':short,'dup':dup,'clean':len(rows),'pools':{'venta':P_VENTA,'intel':P_INTEL,'comp':P_COMP,'cl':P_CL},
 'by_platform':dict(Counter(r['platform'] for r in rows)),
 'by_market':dict(Counter(r['market'] for r in rows)),
 'by_source_type':dict(Counter(r['source_type'] for r in rows)),
 'by_lang':dict(Counter(r['lang'] for r in rows)),
 'competitor_rows':sum(1 for r in rows if r['is_competitor'])}
json.dump(stats,open(f"{V31}/_stats.json","w",encoding='utf-8'),ensure_ascii=False,indent=1)
json.dump({'venta':pi_v,'intel':pi_i,'cl':pi_c},open(f"{V31}/_pi.json","w",encoding='utf-8'),ensure_ascii=False,indent=1)
# evidencias-ancla top por cluster (solo RAW_CONFESSION+REVIEW, por resonancia) para DOC 14
bank=defaultdict(list)
for r in sorted(rows,key=lambda x:-x['res_pct']):
    if r['source_type'] in ('RAW_CONFESSION','REVIEW') and r['market']!=P_COMP:
        for t in r['themes']:
            if len(bank[t])<6: bank[t].append({'id':r['id'],'text':r['text'][:220],'platform':r['platform'],'market':r['market'],'eng':r['engagement'],'type':r['source_type']})
bank_cl=defaultdict(list)
for r in sorted(rows,key=lambda x:-(len(x['text'])>80)-x['res_pct']):
    if r['market']==P_CL and r['source_type'] in ('RAW_CONFESSION','REVIEW'):
        for t in r['themes']:
            if len(bank_cl[t])<12: bank_cl[t].append({'id':r['id'],'text':r['text'][:300],'platform':r['platform'],'eng':r['engagement'],'rating':r['rating'],'type':r['source_type']})
json.dump(bank_cl,open(f"{V31}/_bank_cl.json","w",encoding='utf-8'),ensure_ascii=False,indent=1)
json.dump(bank,open(f"{V31}/_bank.json","w",encoding='utf-8'),ensure_ascii=False,indent=1)

print("=== FUNDACIÓN v3.1 · Marca4 (salud visual) ===")
print("raw:",raw_total,"| clean:",len(rows),"| short:",short,"| dup:",dup)
print("por tipo de fuente:",stats['by_source_type'])
print("por mercado/pool:",stats['by_market'])
print("filas competidor:",stats['competitor_rows'])
print("\nTop PI VENTA (ES-MX, confesión+reseña ponderada):")
for t,d in sorted(pi_v.items(),key=lambda x:-x[1]['PI'])[:12]:
    print(f"  {d['PI']:5} {t:24} freq_raw={d['freq_raw']:4} freq_w={d['freq_w']:6} viral={d['viral_share']} src={d['by_source']}")

# -*- coding: utf-8 -*-
import re
def Num(x):
    if x is None: return 0.0
    s=re.sub(r'[^0-9,.\-]','',str(x))
    if s in('','-'): return 0.0
    if ',' in s:                       # europeo: ',' decimal, '.' miles
        s=s.replace('.','').replace(',','.')
    elif '.' in s:                     # solo '.', ambiguo
        last=s.split('.')[-1]
        if s.count('.')>1 or len(last)==3:   # miles: 1.368 / 27.132 / 1.234.567
            s=s.replace('.','')
        # si no, es decimal genuino (0.60, 830.58) -> dejar
    try: return float(s)
    except: return 0.0
def roas_of(x):
    r=x.get('purchase_roas')
    return None if r in (None,'Not available') else Num(r)
def purch(x):
    v=x.get('results')
    if not v: return 0
    m=re.search(r'(\d+)',str(v.get('value','')))
    return int(m.group(1)) if m else 0

B18={
 'B18.1':(['14b25859','02171eb4','dcb4ee79','6f7ddd30'],
   "Foto B18. “Controlar el azúcar no basta / azúcar controlada no es estar a salvo”: aunque el número esté bien, los picos diarios siguen dañando tus vasos finos. Ceilán 7.200mg+MCT.","Miedo a daño oculto"),
 'B18.2':(['44aa8d7b','0b30b44a','ffb0b1aa','6465d7d7'],
   "Foto B18. “Cuando los pies dejan de avisar”: la metformina no apaga la neuropatía/hormigueo; apoya tu circulación a tiempo. Ceilán 7.200mg+MCT.","Miedo a pie diabético"),
 'B18.3':(['b52e6b2f','96dae72d','9b41d831','3a8559f9'],
   "Foto B18. “La vista se nubla de a poco / no ignores la vista borrosa”: la visión borrosa avisa antes que el azúcar; tus vasos finos sufren antes de notarlo. Ceilán 7.200mg+MCT.","Miedo a ceguera/retinopatía"),
 'B18.4':(['9e948ef2','a91ad06e','a8d874ec','d6ffcec7'],
   "Foto B18. “La metformina no protege tus vasos”: el daño es microvascular — ojos, riñones, pies; la canela verdadera llega donde la pastilla no. Ceilán 7.200mg+MCT.","Miedo + mecanismo"),
 'B18.5':(['b7f0fc34','af6f1646','474707ab','bcc0c8b3','5919ee72','7c0421ab'],
   "Foto B18. “No quiero terminar como mi papá” (Don Roberto): él perdió la vista y un pie; yo empecé a tiempo — junto a tu médico, no en su lugar. Ceilán 7.200mg+MCT.","Miedo heredado/genético"),
}
uuid2msg={};uuid2emo={};uuid2sub={}
for sub,(u,msg,emo) in B18.items():
    for x in u: uuid2msg[x]=msg;uuid2emo[x]=emo;uuid2sub[x]=sub
BCODE={
 'B2':("Foto Nivel 1-2. “El azúcar alta no duele… hasta que es tarde”. Hormigueo, orina con espuma y cansancio que ignoras mientras riñones, vista y nervios pierden terreno años antes de los síntomas serios. Aún estás a tiempo: Ceilán+MCT estabiliza la glucosa y alivia la carga sobre esos órganos.","Miedo diferido a órganos"),
 'B3':("Foto Nivel 2. “Haces todo bien y tu A1C sigue subiendo — no es tu culpa”. Dejaste el pan, caminas, tomas la pastilla y no baja porque perdiste sensibilidad a la insulina, y eso la dieta sola no lo arregla. Ceilán 12:1+MCT ayuda a las células a responder mejor a la insulina.","Des-culpa / alivio"),
 'B6':("Foto Nivel 3 (adiós metformina). “Me controlaba el azúcar… pero vivía pegado al baño”: náuseas y diarrea como precio de estar ‘sano’. Ceilán+MCT como apoyo para cuidar el azúcar sin destruir el estómago.","Hartazgo de la pastilla"),
 'B7':("Foto Nivel 3 (Ozempic natural). “¿No puedes pagar Ozempic? No lo necesitas”. Tu azúcar no se dispara solo por comer sino por el hígado que la libera de más, y la metformina no llega a esa raíz. Ceilán+MCT = apoyo tipo GLP-1 sin agujas ni receta.","Aspiración + bolsillo"),
 'B8':("Foto Nivel 3. “‘Cambia tu estilo de vida o empezamos con pastillas.’ Elegí el cambio”. A los 52 no quería medicación de por vida; buscó algo natural. Ceilán 12:1+MCT, una cápsula con el desayuno, sin receta.","Decisión / control"),
 'B9':("Foto Nivel 3 (Cassia vs Ceilán). “Tu canela para el azúcar te está mintiendo”. La canela barata del súper es Cassia con cumarina que estresa el hígado; la buena es Ceilán sin cumarina. Marca3 usa Ceilán 12:1 de Sri Lanka + MCT.","Traición / desconfianza"),
}
VCODE={
 'V1.2':("VSL. “Te despiertas con el azúcar alta… sin haber comido”. Recorrido nocturno: a medianoche el hígado fabrica azúcar, a las 2am quema los nervios de los pies y daña riñones; amaneces en 250 aunque cuides la dieta. Ceilán+MCT “abre la puerta” celular. 2 cáps/día.","Mecanismo / intriga nocturna"),
 'V2':("VSL autoridad. “Diabetes medicada no es diabetes controlada” — Dra. Lucía, 15 años recetando metformina hasta que ella se vuelve diabética; el hígado produce azúcar toda la noche y la pastilla ignora el origen. Su azúcar bajó a 112 en 3 semanas con Ceilán+MCT.","Autoridad / confesión médica"),
 'V4':("VSL testimonio esposa (ganador histórico). Le pone canela junto a las pastillas sin avisar y cuenta los días: día 14 baja a 2 idas al baño, día 30 “dormí bien”, día 60 se miden juntos (105/130). “Recuperé a mi esposo.” Ceilán+MCT en 60 días.","Identificación / amor-cuidado"),
 'V5':("VSL “Soy tu hígado” (personificado). El hígado confiesa que fabrica azúcar de noche con tu grasa y proteína; en el diabético la señal de insulina falla y sigue soltándola, pegándose como sarro. Amaneces en 240 sin cenar. Ceilán+MCT lleva esa azúcar a las células.","Mecanismo personificado"),
 'V6':("VSL “Soy tu glucómetro” (acusador). El glucómetro del cajón te reclama: llegaste a 340; el hormigueo son tus nervios apagándose; el azúcar tapa tus riñones. Ceilán+MCT ayuda a que el azúcar entre a las células.","Mecanismo personificado / culpa"),
 'V7':("VSL miedo materno. “No me da miedo la diabetes… me da miedo no estar para ellos”. Su hija pregunta por las pastillas; despierta a las 3am al baño. Descubre Ceilán+MCT; hoy su glucómetro marca 103.","Miedo materno"),
 'V8':("VSL “El Doctor Canela” (mascota). Prediabetes: la resistencia a la insulina cierra tus células; la ventana para revertir está abierta. Ceilán de verdad reabre esas puertas vs la Cassia del súper.","Mascota / prediabetes"),
 'V9':("VSL “Soy la canela” (mascota heroína), nivel Producto.","Mascota / heroína"),
 'V10':("VSL “Las termitas / el sabotaje”: la causa no es la comida sino una inflamación silenciosa que apaga el páncreas como termitas; villano = la industria. Ceilán+MCT sobre la causa.","Causa oculta / villano-industria"),
 'v10':("VSL “Las termitas / el sabotaje”: inflamación que apaga el páncreas; villano = la industria. Ceilán+MCT sobre la causa.","Causa oculta / villano-industria"),
 'VZ1':("Variante corta de VSL (recorte/zoom) del mecanismo hígado→células.","Variante VSL"),
 'VZ2':("Variante corta de VSL (recorte/zoom) del mecanismo hígado→células.","Variante VSL"),
}
UCODE={
 'U1_42':("VSL “es tu hígado” (Dr. 20 años). Síntomas (sed, baño de madrugada, hormigueo, fatiga, heridas lentas) → es tu hígado que fabrica glucosa mientras duermes; la metformina solo ataca el azúcar que ya circula. “No te quieren sano, te quieren tratado.” Ceilán+MCT.","Curiosidad → revelación"),
 'U1_37':("VSL “3 señales de que tu diabetes te destruye por dentro”: baño de noche + boca seca (riñones), sueño tras comer (cerebro), herida de 3 semanas — nacen del hígado soltando glucosa de noche. Ceilán+MCT cierra la llave.","Alarma / síntomas"),
 'U1_21':("VSL “4 hábitos que acercan a perder una pierna”: ignorar el hormigueo, no revisarse los pies, confiarse con 200 constante, confiar en la metformina. Ceilán+MCT sí cierra la llave del hígado.","Miedo a amputación"),
 'U1_18':("VSL “4 niveles de daño en los pies”: hormigueo → ardor → dejas de sentir (nervio muerto) → herida infectada = amputación. La metformina nunca tocó el hígado; en nivel 1-2 aún se repara. Ceilán+MCT.","Miedo progresivo"),
 'U1_22':("VSL “los 4 niveles de la diabetes, ¿en cuál estás?”: prediabetes → diagnosticado en 200 → descontrolada → sin vuelta atrás. Común: el hígado produce azúcar sin control. Ceilán+MCT.","Auto-diagnóstico / miedo"),
 'U1_44':("VSL “es azúcar descontrolada”: hormigueo, cansancio tras comer, subir de peso, vista, heridas lentas, boca seca = azúcar descontrolada del hígado de noche. Ceilán+MCT antes de dormir.","Curiosidad / alarma"),
 'U2_28':("VSL villano nocturno: cada noche el hígado abre la llave; viaja a nervios, riñones y ojos. Despiertas en 263 aunque hiciste todo bien. Ceilán+MCT cierra la llave → amaneces en 103.","Mecanismo / esperanza"),
 'U2_19':("VSL “7 días antes de un coma diabético”: día 7 sed → día 5 orinar (400) → día 3 cetonas → día 1 confusión (550) → coma. Nadie cerró la llave del hígado. Ceilán+MCT.","Miedo extremo / urgencia"),
 'U2_40':("VSL “1 año de azúcar alta mes a mes”: 150 → 200 → 280 → 350 → 420 → mes 6 coma. Nadie cerró la llave; Ceilán+MCT frena la producción. 1 cáp/día.","Miedo escalado / timeline"),
 'U2_29':("VSL “Hugo”: 9 años con diabetes y metformina, azúcar aún alta. No es su culpa — nadie le explicó el hígado de noche. Descubre Ceilán+MCT y controla su azúcar.","Testimonio / des-culpa"),
 'U3_2':("VSL “Soy el azúcar en tu sangre” (villano 1ª persona): viaja a tus pies y quema los nervios; la fábrica es tu hígado día y noche; la metformina apenas atrapa un poco en los músculos. “Lo único que me da miedo es la canela de Ceilán, que cierra la llave.”","Villano personificado"),
 'U3_5':("VSL “resistencia a la insulina”: cuento de las células — la insulina es la llave, con demasiada comida las células se saturan y dejan de abrir; el azúcar se queda en sangre. Ceilán cierra la llave y MCT ayuda a que los músculos reabsorban el azúcar.","Educativo / puerta trabada"),
 'U3_6':("VSL “los órganos hablan”: páncreas (“un día dejaré de funcionar”), la vista borrosa, el riñón, y el hígado confiesa “no es tu culpa, produzco azúcar sin parar”. Ceilán+MCT cierra la llave.","Órganos personificados / miedo"),
 'U3_7':("VSL “Soy la insulina, tu doctor ya te amenazó conmigo” (365 inyecciones de por vida): evita que me necesites; tu hígado produce azúcar aunque no comas y la metformina no alcanza. Ciérrala antes de que el doctor me llame. Ceilán+MCT.","Miedo a la insulina / prevención"),
 'U3_15':("VSL testimonio “tomé metformina 8 años y mis nervios morían sin que nadie me dijera”: hormigueo → ardor a las 3am; su mamá controlada perdió la pierna. La metformina nunca tocó el hígado. Con Ceilán+MCT volvió a sentir el piso en 6 semanas.","Testimonio / arrepentimiento"),
 'U3_17':("VSL educativo del hormigueo: los nervios son cables al cerebro; el azúcar se incrusta como sarro y las señales llegan distorsionadas — “tu nervio grita” hasta el silencio. El hormigueo empieza en el hígado. Ceilán+MCT cierra la llave a tiempo.","Educativo / miedo a neuropatía"),
}
MSG_AV={
 'ad32':("Doctor HeyGen (A1 preventivo): tener diabetes en tu familia no es tu destino.","Preventivo / herencia"),
 'ad33':("Doctor HeyGen (A1 preventivo): la barriga que no se va como señal temprana.","Preventivo / señal"),
 'ad34':("Doctor HeyGen (A2 prediabético): la prediabetes es la mejor noticia — la ventana para revertir sigue abierta.","Prediabético / esperanza"),
 'ad35':("Doctor HeyGen (A2 prediabético): lo que nadie te explica antes de empezar la metformina.","Prediabético / advertencia"),
 'ad36':("Doctor HeyGen (A2 prediabético): el azúcar que sube sin avisar.","Prediabético / miedo silencioso"),
 'a3_v1':("Doctor HeyGen (A3 recién diagnosticado): no fue tu culpa.","Des-culpa"),
 'a3_v2':("Doctor HeyGen (A3 recién diagnosticado): la pastilla baja el número pero no arregla la causa.","Mecanismo / causa"),
 'a3_v3':("Doctor HeyGen (A3 recién diagnosticado): destrabar tu azúcar (puerta celular trabada).","Mecanismo puerta trabada"),
 'a4_v1':("Doctor HeyGen (A4 con metformina): la escalera de dosis — más metformina cada año.","Hartazgo / escalada"),
 'a4_v2':("Doctor HeyGen (A4 con metformina): lo que de verdad te cuesta la metformina.","Costo / hartazgo"),
 'a4_v3':("Doctor HeyGen (A4 con metformina): te van a subir la metformina.","Hartazgo / anticipación"),
}
MSG_PR={
 'pr1_ad34':("Testimonial Pixar. “Ignoré el azúcar alta… hoy perdí 4 dedos del pie”: me dijeron ‘come menos pan’, 3 años después una herida acabó en el hospital. La metformina baja el número, no la causa (hígado de noche). Ceilán+MCT.","Miedo / arrepentimiento"),
 'pr1_ad16':("Testimonial Pixar. “Mi abuela, mi madre y ahora yo: la misma diabetes”. Misma metformina que nunca tocó la causa. No es tu familia, es un mecanismo (hígado). Ceilán+MCT.","Miedo heredado"),
 'pr1_ad23':("Testimonial Pixar. “Vi a mi papá perder un pie, no voy a ver a mi esposo igual”. De noche el hígado fabrica azúcar y la metformina no lo toca. Ceilán+MCT.","Miedo cuidador"),
 'pr1_ad27':("Testimonial Pixar. “Mi hijo tiene 14 y diabetes tipo 1”: la insulina baja el azúcar pero el hígado la dispara de noche. Ceilán+MCT como complemento, sin reemplazar tratamiento.","Miedo materno / esperanza"),
 'pr1_ad14':("Testimonial Pixar. “Ocho años luchando… hasta que mi hija me abrazó llorando”: seguía en 250 y se rindió. No es falta de disciplina, es la causa oculta (hígado). Ceilán+MCT.","Rendición / esperanza"),
}
MSG_SONG={
 'song1':("Canción “Aquí mando yo”: un papá que pelea 8 años y no se rinde; el azúcar no baja por una causa oculta en el hígado y las pastillas bajan el número, no la causa.","Emocional / desafiante"),
 'song2':("Canción “Cierra la llave”: mientras duermes el hígado suelta azúcar y la pastilla nunca cierra esa llave; con MCT la canela por fin se absorbe.","Emocional / mecanismo"),
 'song3':("Canción “No me vas a cortar”: boca seca, hormigueo, herida que no sana; cuando su hija pregunta ‘¿te van a cortar?’ jura pelear. La causa es el hígado.","Emocional / desafío"),
}
MSG_PERSON={
 'ad47':("VSL personificado: “Soy tu insulina, llevo 50 años…” — la insulina explica por qué el azúcar no baja (el hígado la vuelve a disparar).","Insulina personificada"),
 'ad48':("VSL: “Tu azúcar no baja y no es tu culpa” — des-culpa + causa oculta (hígado).","Des-culpa"),
 'ad50':("VSL: “Va a tomar una pastilla…” — escena que cuestiona confiar solo en la pastilla.","Cuestiona la pastilla"),
 'adfarm':("VSL: el farmacéutico habla de la metformina (autoridad / farmacia).","Autoridad"),
 'admitos':("VSL mito alimentario: “el plátano tiene más azúcar de lo que crees”.","Mito / educación"),
}
def code_prefix(nm):
    m=re.match(r'^([A-Za-z]+\d+(?:\.\d+)?)',nm); return m.group(1) if m else nm
def hf_uuid(nm):
    p=nm.split('_'); return p[3].split(' ')[0].strip() if len(p)>=4 else ''
def ucode(nm):
    return nm.split(' - ')[0].split(' ')[0].strip()
def u34(nm):
    n=nm
    if n.startswith('U3'):
        b="VSL Unaware (villano/mecanismo): "
        if 'metformina' in n: return (b+"la metformina no llega al hígado, el origen del azúcar.","Villano / mecanismo")
        if 'resistencia' in n: return (b+"la resistencia a la insulina cierra tus células.","Villano / mecanismo")
        if 'organos' in n: return (b+"el azúcar descontrolada daña órganos y nervios.","Miedo a órganos")
        if 'insulina' in n: return (b+"lo que pasa antes de llegar a la insulina.","Miedo / etapa")
        if '8' in n: return (b+"8 años de azúcar alta y lo que provocó.","Timeline / miedo")
        if 'hormigueo' in n: return (b+"el hormigueo como aviso de daño en los nervios.","Miedo a neuropatía")
        return (b+"el villano detrás del azúcar.","Villano / mecanismo")
    if n.startswith('U4'):
        st='';m=re.search(r'\(([^)]+)\)',n)
        if m: st=' · estilo '+m.group(1)
        if 'celulas' in n: return ("VSL Unaware “células bloqueadas”: la resistencia a la insulina traba la puerta de tus células y el azúcar se queda en sangre; Ceilán+MCT la reabre."+st,"Mecanismo célula bloqueada")
        if 'urgencia' in n or 'causa' in n: return ("VSL Unaware “causa/urgencia”: ataca la causa (hígado/células) antes de que el daño avance."+st,"Causa / urgencia")
        if 'senales' in n: return ("VSL Unaware “señales”: las señales tempranas del azúcar descontrolada."+st,"Señales")
        return ("VSL Unaware (célula bloqueada / causa)."+st,"Mecanismo")
    return None
def resolve(nm):
    n=nm.strip()
    if n.startswith('hf_'):
        u=hf_uuid(n)
        if u in uuid2msg: return (uuid2sub[u]+' · '+uuid2msg[u], uuid2emo[u])
        return ('Foto B18 (miedo a complicaciones de la metformina).','Miedo a complicaciones')
    if n.startswith('pr1_ad'):
        k=n.split(' ')[0]
        if k in MSG_PR: return MSG_PR[k]
    if n.startswith('song'):
        k=n.split(' ')[0]
        if k in MSG_SONG: return MSG_SONG[k]
    if n.startswith('AV'):
        for tok in re.findall(r'a[34]_v\d|ad3\d', n):
            if tok in MSG_AV: return MSG_AV[tok]
    for k in MSG_PERSON:
        if n.startswith(k): return MSG_PERSON[k]
    cp=code_prefix(n)
    if cp in BCODE: return BCODE[cp]
    uc=ucode(n)
    if uc in UCODE: return UCODE[uc]
    if uc.startswith('U3') or uc.startswith('U4'):
        r=u34(n)
        if r: return r
    if n in VCODE: return VCODE[n]
    if cp in VCODE: return VCODE[cp]
    for sep in [' — ',' - ']:
        if sep in n:
            t=n.split(sep)[-1].strip()
            if t: return (t,'Unaware / variante')
    return (nm,'—')

def avatar(nm):
    n=nm
    if n.startswith('AV1'): return 'A1 Preventivo'
    if n.startswith('AV2'): return 'A2 Prediabetico'
    if n.startswith('AV3'): return 'A3 Recien Dx'
    if n.startswith('AV4'): return 'A4 Diabetes T2'
    if n.startswith('B3'):  return 'A3 Recien Dx'
    return 'A4 Diabetes T2'
def aware(nm):
    n=nm
    if n[:2] in ('U1','U2','U3','U4','U5','U6'): return 'Unaware'
    if n.startswith(('B6','B7','B8','B9','V2','V8')): return 'Solution Aware'
    if n.startswith(('V4','V9','PR1','pr1','SONG','song')): return 'Product Aware'
    if n.startswith(('B2','B3','B18','hf_')): return 'Problem Aware'
    if n.startswith('AV2') or n.startswith('AV4'): return 'Solution Aware'
    return 'Problem Aware'
def ad_type(nm):
    # recreaciones de board = Imitation; fotos originales B##/B18 = Ideation
    if nm.startswith(('U','V','AV','PR','pr','SONG','song','ad4','ad5','adfarm','admitos')): return '🎭 Imitation'
    return '💡 Ideation'
def ad_format(nm):
    if nm.startswith(('B','hf_')) and not nm.startswith(('B',)) : pass
    if nm.startswith('hf_'): return '🖼️ Static'
    if re.match(r'^B\d',nm): return '🖼️ Static'
    return '🎬 Video'
def batch(nm):
    if nm.startswith('hf_'):
        u=hf_uuid(nm); return uuid2sub.get(u,'B18')
    if nm.startswith('pr1'): return 'PR1'
    if nm.startswith('song'): return 'SONGS'
    for k in ('adfarm','admitos'):
        if nm.startswith(k): return 'U6'
    for k in ('ad47','ad48','ad50'):
        if nm.startswith(k): return 'U5'
    if nm.startswith('AV'):
        m=re.match(r'(AV\d)',nm); return m.group(1) if m else 'AV'
    uc=ucode(nm)
    if re.match(r'^U\d',uc): return uc.split('_')[0]  # U1/U2/U3/U4
    m=re.match(r'^([A-Za-z]+\d+(?:\.\d+)?)',nm)
    return m.group(1) if m else nm
def mass_desire(nm):
    if nm.startswith(('B7','B6','B8')): return "Quiero una alternativa natural a la metformina/Ozempic, sin efectos secundarios"
    if nm.startswith('B9'): return "Quiero la canela correcta (Ceilán, no Cassia) que de verdad funcione"
    if nm.startswith(('B2','B18','hf_')): return "Quiero evitar las complicaciones (pies, riñones, vista) de la diabetes"
    if nm.startswith('B3'): return "Hago todo bien y mi azúcar no baja; quiero entender por qué (no es mi culpa)"
    if nm.startswith(('V4','pr1','PR1','song','SONG')): return "Quiero recuperar mi vida y proteger a quien amo de la diabetes"
    if nm.startswith('AV1'): return "Quiero prevenir la diabetes que hay en mi familia"
    if nm.startswith('AV2'): return "Quiero revertir mi prediabetes mientras estoy a tiempo"
    if nm.startswith('AV3'): return "Me acaban de diagnosticar y no sé qué hacer"
    if nm[:2] in ('U1','U2','U3','U4','U5','U6'): return "Quiero entender por qué mi azúcar no baja y controlar mi diabetes de raíz"
    return "Quiero controlar mi diabetes / bajar mi azúcar sin depender solo de la pastilla"

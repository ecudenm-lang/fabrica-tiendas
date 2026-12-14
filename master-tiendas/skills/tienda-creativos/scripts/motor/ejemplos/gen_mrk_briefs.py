# -*- coding: utf-8 -*-
"""Genera los briefs de VIDEO (BATCH #6 Marksman Pixar villano->heroe) + bundle_mrk.json
para subir a ClickUp con clickup_upload.py, misma convencion que los estaticos B1-B5."""
import json, os

CASE = r"D:\CarpetaAnterior\motor-creativos-dtc\casos\marca3-ceylon-cinnamon-uk"
CFG = r"D:\videos\config"
BR = os.path.join(CASE, "briefs")
os.makedirs(BR, exist_ok=True)

# ---- estrategia por sub-avatar ----
AV = {
 "S3": dict(ad="mrk_metformina", name="El harto de la metformina",
   villain="La pastillita blanca (metformina personificada): 'te maneja, no te cura' — sabor metalico en el te, carreras al bano, bajon de las 3pm, refill de por vida.",
   hook1="METFORMIN MANAGES YOU.", hook2="IT DOESN'T FIX YOU.",
   cta="https://ejemplo.com",
   trigger="asco/frustracion por lo que la pastilla le hace al estomago + miedo a depender de por vida",
   final=r"D:\CarpetaAnterior\MRK_VIDEO\finals\mrk_metformina.mp4"),
 "S2": dict(ad="mrk_pinchazo", name="El que teme el pinchazo (GLP-1)",
   villain="El Pinchazo coronado (£200/mes): se vende como 'tu unica esperanza' — listas de espera, agujas, precio que se renueva; te fuerza desde afuera y en cuanto paras, vuelve.",
   hook1="£200 A MONTH FOR A JAB?", hook2="READ THIS FIRST.",
   cta="https://ejemplo.com",
   trigger="miedo al costo/aguja recurrente + esperanza de una via natural que no dependa del sistema",
   final=r"D:\CarpetaAnterior\MRK_VIDEO\finals\mrk_pinchazo.mp4"),
 "S5": dict(ad="mrk_miedo", name="El recien asustado (pre-diabetico)",
   villain="El Miedo/Diagnostico (humo con la palabra 'PRE-DIABETIC'): se alimenta de tu inaccion — espirales de las 3am, googleo sin fin, el susurro de que 'ya es tarde'.",
   hook1="TOLD YOU'RE PRE-DIABETIC?", hook2="DON'T JUST WAIT.",
   cta="https://ejemplo.com",
   trigger="miedo al diagnostico + alivio/esperanza de haberlo agarrado a tiempo",
   final=r"D:\CarpetaAnterior\MRK_VIDEO\finals\mrk_miedo.mp4"),
}
ORDER = ["S3", "S2", "S5"]  # metformina, pinchazo, miedo

SCENE = {
 "01": "Villano en escenario rojo dramatico, se presenta / confiesa a camara.",
 "02": "Villano se pavonea con los iconos de la miseria que causa.",
 "03": "El secreto avaro del villano; queda congelado a mitad de la jactancia cuando entra luz calida.",
 "04": "Ceylon (heroe canela Pixar) entra por la derecha con luz ambar: 'Hold on'.",
 "05": "Contraste: lo que hace el villano vs. lo que hace Ceylon (higado frenado / intestino que paga el precio).",
 "06": "Mecanismo: las puertas de la celula estan trabadas; Ceylon gira una llave ambar y se abren, el azucar entra.",
 "07": "Prueba: True Ceylon, valorada por siglos, naturalmente baja en cumarina.",
 "08": "Producto: Marca3 la embotella bien — extracto 12:1 en aceite MCT, un softgel antes del desayuno (pouch real).",
 "09": "CTA: toca abajo, lee lo que hicieron personas como tu, y decide.",
}

COMPLIANCE = """**Reglas de compliance (bajan del Spine, UK food supplement ASA/MHRA):**
- **Claims prohibidos:** cure / reverse / treat / prevent diabetes; quit/stop/replace metformin (o cualquier medicamento) como promesa; equivalencia con GLP-1/Ozempic/Mounjaro/'the jab'; cifras de glucosa/A1c inventadas en voz de marca; 'clinically proven'/resultados garantizados.
- **Afirmaciones fuertes SOLO en boca de testimonio:** lecturas que bajan, esperanza de que el GP revise/reduzca medicacion (meta del cliente, el GP decide), sentirse mas calmado / dias mas suaves.
- **Disclaimers/overlays:** 'Food supplement. Not a substitute for a varied diet or medical advice.' · 'Do not change your prescribed medication without consulting your GP.' · 'Individual results vary.'
- **Framing:** la canela NO tiene health claim GB autorizado -> mecanismo/beneficio como tradicion/creencia/testimonio, nunca claim clinico. El villano-medicamento se enmarca como complemento + 'tu GP decide', nunca 'dejalo'. Legal del cliente revisa cada pieza; marcar bordes con [REVISAR COMPLIANCE]."""

def load_tomas(ad):
    return json.load(open(os.path.join(CFG, ad + ".json"), encoding="utf-8"))["tomas"]

def brief_md(suf, d):
    tomas = load_tomas(d["ad"])
    rows = []
    for t in tomas:
        n = t["n"]
        speaker = "Villano" if t["voice"] == "villano" else "Ceylon (heroe)"
        vo = t.get("sub") or t["text"]
        rows.append(f"| {n} | {speaker} | {SCENE.get(n,'')} | {vo} |")
    tabla = "\n".join(rows)
    return f"""# BRIEF — BATCH #6 · Marksman Pixar (villano->heroe) — pieza B6_{suf} ({d['name']})

> **Clasificacion:** Original (personificacion Pixar) · **Formato:** Video 9:16 (~animacion Pixar, personajes MUDOS + VO + subtitulos karaoke) · **Plataforma:** Meta · **Vehiculo:** Marksman (mismo cuerpo Ceylon, distinto villano por sub-avatar)

## 1. Ficha estrategica
| Campo | Valor |
|---|---|
| **Producto** | Marca3 Ceylon Cinnamon 12:1 + MCT (blood sugar food supplement) |
| **Concepto (batch)** | Personificacion Pixar: un VILLANO por sub-avatar confiesa su juego -> Ceylon (heroe canela) lo interrumpe y explica el mecanismo real |
| **Angulo (sub-avatar)** | {d['name']} |
| **Villano de esta pieza** | {d['villain']} |
| **Heroe (compartido)** | Ceylon: canela de Ceilan Pixar, calida y confiable; abre 'las puertas trabadas' de la celula, gentle. |
| **Deseo masivo #1** | I want to stop my blood sugar creeping higher and keep my number under control — so I never end up diabetic or on insulin — without leaning on more medication. |
| **Emocion troncal** | Miedo (a progresar/depender) + frustracion -> esperanza (giro con Ceylon) |
| **Nivel de conciencia** | Marksman: villano = problema muy consciente del sub-avatar; el giro lleva a Solution aware |
| **Mecanismo (UMS)** | Ceylon 12:1 + MCT: la canela de super es Cassia (casi no absorbe + cumarina) — por eso 'la canela nunca hizo nada'. Marca3 usa extracto True Ceylon concentrado 12:1 en aceite MCT para que SI se absorba y apoye el azucar en sangre; un softgel al dia. |
| **Objecion raiz** | "Ya probe canela y no sirvio" (escepticismo de eficacia) + duda de seguridad junto a su medicacion. |
| **Trigger emocional** | {d['trigger']} |
| **Hipotesis** | El mismo cuerpo Ceylon corrido por 3 villanos (marksman) dira que gancho abre mejor; cada villano toca un hueco distinto sobre el mismo deseo core. |
| **CTA / destino** | {d['cta']} |

{COMPLIANCE}

## 2. Produccion
- **Estilo:** animacion 3D Pixar, luz calida; villano en escenario rojo dramatico, heroe en cocina/mecanismo ambar. Producto = plano FOTORREAL del pouch real (etiqueta EXACTA), no cartoon.
- **Regla dura MUDO:** ningun personaje mueve la boca; la palabra va por VO (ElevenLabs) + subtitulos karaoke. SIEMPRE hay animacion (nada de frames congelados).
- **Headline (gancho):** PNG rojo/blanco (linea 1 blanca + linea 2 roja, caja gris redondeada, Montserrat ExtraBold), SOLO en la toma 1.
- **Musica:** villano al inicio (hasta que entra Ceylon) -> heroe despues, al 12% bajo la voz.
- **Specs:** 9:16 720x1280, subtitulos karaoke (blanco + palabra activa amarilla), ingles britanico. 'MCT' y '12:1' en pantalla (no fonetico).
- **Video final:** {d['final']}

## 3. La pieza — B6_{suf}

| Meta | Valor |
|---|---|
| **Formato (ad_format)** | Video |
| **Hook (headline en pantalla)** | {d['hook1']} / {d['hook2']} |
| **Duracion** | ~85-90s |

#### Guion / storyboard (VO verbatim por toma; personajes mudos)
| Toma | Voz | Escena | VO (subtitulo verbatim) |
|---|---|---|---|
{tabla}

#### Arco emocional (throughline)
Villano domina y confiesa su juego (miedo/frustracion del sub-avatar) -> Ceylon interrumpe (giro/esperanza) -> mecanismo puerta-celula + prueba (12:1+MCT que SI absorbe) -> producto real -> dar el paso (CTA al listicle del sub-avatar).

---
*Brief de VIDEO generado por el Motor de Creativos DTC (Marksman Pixar). QA: VO verbatim del config ✓ · compliance como contenido ✓ · MUDO + subs ✓.*
"""

# ---- escribir briefs ----
for suf in ORDER:
    d = AV[suf]
    open(os.path.join(BR, f"brief_B6_{suf}.md"), "w", encoding="utf-8").write(brief_md(suf, d))
    print("brief_B6_" + suf + ".md")

# ---- bundle BATCH #6 ----
ads = []
for suf in ORDER:
    d = AV[suf]
    ads.append({
        "ad_format": "Video",
        "nombre_creativo": f"B6_{suf} — Marksman Pixar · {d['name']}",
        "concepto_corto": f"Pixar villano->heroe · {d['name']}",
        "trigger_emocional": d["trigger"],
    })
bundle = {
  "producto": "Marca3 Ceylon Cinnamon UK",
  "plataforma": "Meta",
  "slug": "marca3-ceylon-cinnamon-uk",
  "batches": [{
    "concept": "Marksman Pixar (villano->heroe)",
    "etiqueta_breve": "Marksman Pixar (Video · Meta)",
    "angle": "Personificacion Pixar: un villano por sub-avatar confiesa su juego y Ceylon (heroe canela) lo interrumpe y explica el mecanismo real (puerta-celula, 12:1+MCT).",
    "hypothesis": "El mismo cuerpo Ceylon corrido por 3 villanos (marksman del vehiculo) dira que gancho abre mejor; cada villano toca un hueco distinto sobre el mismo deseo core.",
    "avatar": "UK adult 50-65 whose fasting/blood-sugar readings have been creeping up (told 'borderline', 'pre-diabetic' or newly on metformin). Frustrated and quietly frightened: they do the 'right things' and the number still won't move, and they do NOT want to end up diabetic, on insulin, or piling on more medication.",
    "sub_avatar": "3 sub-avatares: S3 harto de la metformina · S2 teme el pinchazo/GLP-1 · S5 recien asustado (pre-diabetico)",
    "mass_desire": "I want to stop my blood sugar creeping higher and keep my number under control — so I never end up diabetic or on insulin — without leaning on more medication.",
    "valence": "Mixta",
    "emociones_83": ["miedo", "frustracion", "esperanza"],
    "awareness": "Marksman (vehiculo) — villano problem-aware -> giro solution-aware",
    "classification": "Original (personificacion Pixar)",
    "trigger_batch": "El miedo a que el azucar empeore / a depender de farmacos + la frustracion de que nada mueve el numero.",
    "assets": ["3 videos 9:16 finales (D:/CarpetaAnterior/MRK_VIDEO/finals)", "Pouch ingles Marca3", "Briefs por pieza (Drive)"],
    "ads": ads,
  }],
}
bp = os.path.join(CASE, "bundle_mrk.json")
json.dump(bundle, open(bp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("bundle ->", bp)

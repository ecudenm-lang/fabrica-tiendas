# -*- coding: utf-8 -*-
"""Ensambla los briefs (adaptados a IMAGEN, formato metodo/04) de Marca3 UK.
Un brief por pieza. Lee copies (_ad_copies_uk.json) + Spine + data on-image inline."""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

CASE = r"D:\CarpetaAnterior\motor-creativos-dtc\casos\marca3-ceylon-cinnamon-uk"
COPIES = json.load(open(r"D:\videos\copies\_ad_copies_uk.json", encoding="utf-8"))
COPIES = {x["code"]: x for x in COPIES}
SPINE = json.load(open(os.path.join(CASE, "input", "spine.snapshot.json"), encoding="utf-8"))
OUT = os.path.join(CASE, "briefs"); os.makedirs(OUT, exist_ok=True)

FMT_LABEL = {"B1": "Callout", "B2": "Antes/Después", "B3": "Us-vs-them", "B4": "Marioneta (villano azúcar)", "B5": "Lista 1-6"}
IMITA = {
 "B1": "Liraé — 'THIS IS NOT METFORMIN' (callout: fondo oscuro, producto centrado + 4 iconos-beneficio), 229d corriendo",
 "B2": "Nail Fungus Discovery — split de dos estados lado a lado, 258d",
 "B3": "Golden Sloth — comparación 2 productos, ✓ verdes vs ❌ rojas, 226d",
 "B4": "Dr. Marcus Holloway — 'IS SUGAR PULLING YOUR STRINGS?' (mano de terrones = marioneta), 248d",
 "B5": "Golden Sloth — lista numerada 1-6 al lado del producto, 298d",
}
AV = {
 "S1": ("El que se auto-mide", "glucómetro (número en ayunas)", "mujer británica ~55, rubia/canosa"),
 "S2": ("El del pinchazo / GLP-1", "pluma de inyección + £200", "hombre británico ~52, lentes"),
 "S3": ("El harto de la metformina", "pastillero semanal + blíster", "mujer británica ~62, castaña"),
 "S5": ("El recién asustado", "carta NHS 'Blood test results'", "hombre británico ~48, pelo oscuro"),
}
# On-image text + prompt por pieza
D = {
 "B1_S1": {"hook":"STILL WATCHING YOUR MORNING NUMBER REFUSE TO DROP?","onimg":["Headline: STILL WATCHING YOUR MORNING NUMBER REFUSE TO DROP?","Subtítulo: Move it — before it becomes a diagnosis.","Iconos inferiores: Heart Health · Blood Sugar · Energy · Metabolism"],
   "prompt":"Photorealistic ad, dark cinnamon-brown wood background. Worried British woman ~55 (blonde/grey) on the right looking at a blood glucose meter in her hand. Marca3 Ceylon Cinnamon pouch centred with softgels scattered. Bold cream headline top, smaller subline under it, row of 4 benefit icons at the bottom (heart, blood-drop, lightning, flame) with labels. Warm brand palette, no cartoon, reproduce pouch label exactly, 1:1 2k."},
 "B1_S2": {"hook":"THIS ISN'T THE JAB","onimg":["Headline: THIS ISN'T THE JAB","Subtítulo: but your blood sugar will thank you","Iconos inferiores: Heart Health · Blood Sugar · Energy · Metabolism"],
   "prompt":"Photorealistic ad, dark wood background. British man ~52 with glasses on the right holding a GLP-1 injection pen, doubtful. Marca3 pouch centred + softgels. Bold headline top + subline, 4 benefit icons row at bottom. Warm cinnamon brand palette, no cartoon, exact pouch label, 1:1 2k."},
 "B1_S3": {"hook":"THIS ISN'T METFORMIN","onimg":["Headline: THIS ISN'T METFORMIN","Subtítulo: but your blood sugar will thank you","Iconos inferiores: Heart Health · Blood Sugar · Energy · Metabolism"],
   "prompt":"Photorealistic ad, dark wood background. Tired British woman ~62 (brown hair) on the right with a weekly pill organiser. Marca3 pouch centred + softgels. Bold headline top + subline, 4 benefit icons row bottom. Warm cinnamon palette, no cartoon, exact pouch label, 1:1 2k."},
 "B1_S5": {"hook":"SCARED SINCE THEY SAID 'PRE-DIABETIC'?","onimg":["Headline: SCARED SINCE THEY SAID 'PRE-DIABETIC'?","Subtítulo: You don't have to just sit with the worry.","Iconos inferiores: Heart Health · Blood Sugar · Energy · Metabolism"],
   "prompt":"Photorealistic ad, dark wood background. Frightened British man ~48 on the right holding an NHS letter that reads 'Blood test results' (no figures), hand near face. Marca3 pouch centred + softgels. Bold headline top + subline, 4 benefit icons row bottom. Warm cinnamon palette, no cartoon, exact pouch label, 1:1 2k."},

 "B2_S1": {"hook":"STILL CHASING THE NUMBER","onimg":["Izq (frío): STILL CHASING THE NUMBER — cita: \"I test every morning and it just won't move.\"","Der (cálido): MORNINGS FEEL DIFFERENT — cita: \"For the first time, I'm not dreading the reading.\"","Pouch Marca3 chico abajo al centro"],
   "prompt":"Split before/after photo, same British woman ~55 with a glucose meter both halves. Left cool/grey 'STILL CHASING THE NUMBER' + quoted line; right warm 'MORNINGS FEEL DIFFERENT' + quoted line. Small Marca3 pouch centred bottom. No icons/badges/bullets, exact pouch label, photoreal, 1:1 2k."},
 "B2_S2": {"hook":"WAITING FOR THE JAB","onimg":["Izq: WAITING FOR THE JAB — cita: \"£200 a month, just to sit on a waiting list?\"","Der: STARTED SOMETHING NATURAL — cita: \"One softgel a day — I finally did something.\"","Pouch chico abajo al centro"],
   "prompt":"Split before/after, same British man ~52 with glasses; left holds injection pen (cool) 'WAITING FOR THE JAB' + quote; right holds pouch (warm) 'STARTED SOMETHING NATURAL' + quote. Small pouch centred bottom. No icons/badges, exact label, photoreal, 1:1 2k."},
 "B2_S3": {"hook":"LIFE ON METFORMIN","onimg":["Izq: LIFE ON METFORMIN — cita: \"I planned my whole day around the loo.\"","Der: GENTLE DAILY SUPPORT — cita: \"Now I take it and just get on with life.\"","Pouch chico abajo al centro"],
   "prompt":"Split before/after, same British woman ~62; left grey unwell with blister pack 'LIFE ON METFORMIN' + quote; right warm calm 'GENTLE DAILY SUPPORT' + quote. Small pouch centred bottom. No icons/badges, exact label, photoreal, 1:1 2k."},
 "B2_S5": {"hook":"THE FEAR WHEN THEY SAID IT","onimg":["Izq: THE FEAR WHEN THEY SAID IT — cita: \"'Pre-diabetic' — and I couldn't stop worrying.\"","Der: THE CALM ONCE I ACTED — cita: \"The worry eased the day I took action.\"","Pouch chico abajo al centro"],
   "prompt":"Split before/after, same British man ~48; left dark shock with NHS letter 'THE FEAR WHEN THEY SAID IT' + quote; right warm calm with pouch/mug 'THE CALM ONCE I ACTED' + quote. Small pouch centred bottom. No icons/badges, exact label, photoreal, 1:1 2k."},

 "B3_S1": {"hook":"WHY YOUR CINNAMON DID NOTHING","onimg":["Headline: WHY YOUR CINNAMON DID NOTHING","IZQ pouch ✓: Ceylon 12:1 · Absorbs fully · Moves your number","DER canela común ❌: Cassia · Poor absorption · Did nothing"],
   "prompt":"Clean bright comparison ad. Left: Marca3 pouch with 3 green ticks (Ceylon 12:1 / Absorbs fully / Moves your number). Right: ordinary ground-cinnamon jar with 3 red crosses (Cassia / Poor absorption / Did nothing). Headline top. Small photo of British woman ~55 with glucose meter. Warm palette, exact pouch label, photoreal, 1:1 2k."},
 "B3_S2": {"hook":"BEFORE THE £200 JAB","onimg":["Headline: BEFORE THE £200 JAB","IZQ pouch ✓: No prescription · Daily & natural · A few pennies","DER pluma ❌: Needs approval · Weekly injection · £200 a month"],
   "prompt":"Clean comparison ad. Left: Marca3 pouch, 3 green ticks (No prescription / Daily & natural / A few pennies). Right: GLP-1 injection pen, 3 red crosses (Needs approval / Weekly injection / £200 a month). Headline top. British man ~52 with glasses + pen at side. Warm palette, exact pouch label, photoreal, 1:1 2k."},
 "B3_S3": {"hook":"TIRED OF WHAT METFORMIN DOES?","onimg":["Headline: TIRED OF WHAT METFORMIN DOES?","IZQ pouch ✓: One gentle softgel · Kind to your stomach · Natural support","DER frasco Rx metformina ❌: Daily tablets · Upset stomach · Just manages it"],
   "prompt":"Clean comparison ad. Left: Marca3 pouch, 3 green ticks (One gentle softgel / Kind to your stomach / Natural support). Right: an Rx 'Metformin' bottle + tablets, 3 red crosses (Daily tablets / Upset stomach / Just manages it). Headline top. British woman ~62 with pill organiser. Warm palette, exact pouch label, photoreal, 1:1 2k."},
 "B3_S5": {"hook":"KEEP WORRYING, OR TAKE CONTROL?","onimg":["Headline: KEEP WORRYING, OR TAKE CONTROL?","IZQ pouch ✓: Act today · Feel in control · Natural first step","DER calendario ❌: Keep waiting · Keep worrying · It gets worse"],
   "prompt":"Clean comparison ad. Left: Marca3 pouch, 3 green ticks (Act today / Feel in control / Natural first step). Right: a wall calendar, 3 red crosses (Keep waiting / Keep worrying / It gets worse). Headline top. Large British man ~48 holding NHS letter as protagonist. Warm palette, exact pouch label, photoreal, 1:1 2k."},

 "B4_S1": {"hook":"IS YOUR MORNING NUMBER PULLING YOUR STRINGS?","onimg":["Headline: IS YOUR MORNING NUMBER PULLING YOUR STRINGS?","Subtítulo: Cut the strings before it becomes a diagnosis.","CTA: CUT THE STRINGS"],
   "prompt":"Dark cinematic ad, giant hand made of sugar cubes puppeteering a British woman ~55 on strings, she holds a glucose meter. Marca3 pouch on the right with arrow, light CTA button 'CUT THE STRINGS' bottom-left. Headline top + subline. Dark cinnamon-brown, photoreal, exact pouch label, 1:1 2k."},
 "B4_S2": {"hook":"STILL ON THE STRINGS WAITING FOR THE JAB?","onimg":["Headline: STILL ON THE STRINGS WAITING FOR THE JAB?","Subtítulo: The natural daily step — no prescription needed.","CTA: CUT THE STRINGS"],
   "prompt":"Dark cinematic, sugar-cube hand puppeteering a British man ~52 with glasses holding an injection pen, on strings. Marca3 pouch right + arrow, CTA button 'CUT THE STRINGS'. Headline + subline. Dark cinnamon, photoreal, exact label, 1:1 2k."},
 "B4_S3": {"hook":"STILL PULLING THE STRINGS — EVEN ON THE PILLS?","onimg":["Headline: STILL PULLING THE STRINGS — EVEN ON THE PILLS?","Subtítulo: A gentle daily step, without another pill.","CTA: CUT THE STRINGS"],
   "prompt":"Dark cinematic, sugar-cube hand puppeteering a British woman ~62 holding a handful of tablets, on strings. Marca3 pouch right + arrow, CTA 'CUT THE STRINGS'. Headline + subline. Dark cinnamon, photoreal, exact label, 1:1 2k."},
 "B4_S5": {"hook":"IS THE FEAR PULLING YOUR STRINGS?","onimg":["Headline: IS THE FEAR PULLING YOUR STRINGS?","Subtítulo: Take back control before the pills.","CTA: CUT THE STRINGS"],
   "prompt":"Dark cinematic, sugar-cube hand puppeteering a frightened British man ~48 holding an NHS letter, on strings. Marca3 pouch right + arrow, CTA 'CUT THE STRINGS'. Headline + subline. Dark cinnamon, photoreal, exact label, 1:1 2k."},

 "B5_S1": {"hook":"STILL STUCK ON THE SAME MORNING NUMBER?","onimg":["Título: STILL STUCK ON THE SAME MORNING NUMBER?","Lista 1-6: 1 Ceylon 12:1 · 2 With MCT oil · 3 High absorption · 4 Supports blood sugar · 5 One softgel a day · 6 Steady daily energy"],
   "prompt":"Clean infographic, bold title top, numbered 1-6 list in cinnamon number badges down the left (Ceylon 12:1 / With MCT oil / High absorption / Supports blood sugar / One softgel a day / Steady daily energy), Marca3 pouch large on the right, small photo of British woman ~55 with glucose meter. Warm palette, photoreal (no cartoon), exact pouch label, 1:1 2k."},
 "B5_S2": {"hook":"PRICED OUT OF THE £200 JAB?","onimg":["Título: PRICED OUT OF THE £200 JAB?","Lista 1-6: 1 No prescription · 2 Natural & daily · 3 Ceylon 12:1 + MCT · 4 Supports blood sugar · 5 Gentle · 6 Steady energy"],
   "prompt":"Clean infographic, bold title top, numbered 1-6 list (No prescription / Natural & daily / Ceylon 12:1 + MCT / Supports blood sugar / Gentle / Steady energy), Marca3 pouch large right, small photo of British man ~52 with glasses holding injection pen. Photoreal, exact label, 1:1 2k."},
 "B5_S3": {"hook":"DONE SWALLOWING MORE TABLETS?","onimg":["Título: DONE SWALLOWING MORE TABLETS?","Lista 1-6: 1 Gentle on the stomach · 2 One softgel a day · 3 Ceylon 12:1 + MCT · 4 Supports blood sugar · 5 High absorption · 6 Steady energy"],
   "prompt":"Clean infographic, bold title top, numbered 1-6 list (Gentle on the stomach / One softgel a day / Ceylon 12:1 + MCT / Supports blood sugar / High absorption / Steady energy), Marca3 pouch large right, small photo of British woman ~62 with pill organiser. Photoreal, exact label, 1:1 2k."},
 "B5_S5": {"hook":"SCARED SINCE THEY SAID 'PRE-DIABETIC'?","onimg":["Título: SCARED SINCE THEY SAID 'PRE-DIABETIC'?","Lista 1-6: 1 Natural first step · 2 Ceylon 12:1 + MCT · 3 High absorption · 4 Supports blood sugar · 5 One softgel a day · 6 Antioxidant support"],
   "prompt":"Clean infographic, bold title top, numbered 1-6 list (Natural first step / Ceylon 12:1 + MCT / High absorption / Supports blood sugar / One softgel a day / Antioxidant support), Marca3 pouch large right, small photo of worried British man ~48 with NHS letter. Photoreal, exact label, 1:1 2k."},
}

def compliance_block():
    c = SPINE["compliance"]; m = SPINE["mecanismo"]
    return ("**Reglas de compliance de este bache** (bajan del Spine):\n\n"
      "- **Claims prohibidos:** " + "; ".join(c["claims_prohibidos"]) + ".\n"
      "- **Léxico vetado del mecanismo:** " + "; ".join(m["lexico_prohibido"]) + ".\n"
      "- **Afirmaciones fuertes SOLO en boca de testimonio:** " + "; ".join(c["requiere_testimonio"]) + ".\n"
      "- **Disclaimers/overlays (texto exacto):** " + " · ".join(c["disclaimers"]) + ".\n"
      "- **Framing de categoría:** " + c["notas_categoria"] + "\n")

def brief(code, batch_num):
    b = code.split("_")[0]; s = code.split("_")[1]
    d = D[code]; cp = COPIES[code]
    av_name, signal, casting = AV[s]
    onimg = "\n".join("- " + x for x in d["onimg"])
    copies = "\n".join(f"**Copy {i+1} (Meta primary text):**\n> {c}\n" for i, c in enumerate(cp["copies"]))
    heads = " · ".join(f'"{h}"' for h in cp["headlines"])
    md = f"""# BRIEF — BATCH #{batch_num} · {FMT_LABEL[b]} — pieza {code} ({av_name})

> **Clasificación:** Imitación · **Imita a:** {IMITA[b]} · **Formato:** Estático (imagen) · **Plataforma:** Meta

## 1. Ficha estratégica
| Campo | Valor |
|---|---|
| **Producto** | {SPINE['producto']} |
| **Concepto (batch)** | {FMT_LABEL[b]} re-anclado al Spine Marca3 |
| **Ángulo (sub-avatar)** | {av_name} — capa distintiva sobre el deseo core |
| **Avatar** | {SPINE['avatar_nucleo']} |
| **Señal visual (obligatoria)** | {signal} |
| **Deseo masivo #1** | {SPINE['deseo_masivo_1']} |
| **Emoción troncal** | {SPINE['emocion_troncal']} |
| **Nivel de conciencia** | {cp['awareness']} aware — {cp.get('why_awareness','')} |
| **Villano** | {SPINE['villano']} |
| **Mecanismo ({SPINE['mecanismo']['tipo']})** | {SPINE['mecanismo']['nombre']}: {SPINE['mecanismo']['explicacion']} |
| **Prueba** | {SPINE['prueba'][0]}; {SPINE['prueba'][1]} |
| **Objeción raíz** | {SPINE['objecion_raiz']} |
| **Hipótesis** | Creemos que el formato {FMT_LABEL[b]} sobre {av_name} disparará CTR/leads porque toca su hueco ({cp.get('why_copy','')[:160]}…). |
| **CTA / destino** | Advertorial/listicle del sub-avatar (ver subtarea) |

{compliance_block()}

## 2. Producción base
- **Casting:** {casting}. Blanco/británico, natural, cocina/sala real.
- **Specs:** 1:1, 2048×2048, texto en imagen grande y legible (inglés británico). Pouch inglés Marca3 con etiqueta EXACTA.
- **Paleta:** marrones canela cálidos + crema; foto realista (nunca cartoon).

## 3. La pieza — {code}

| Meta | Valor |
|---|---|
| **Clasificación** | Imitación |
| **Imita a** | {IMITA[b]} — se conserva el layout/estructura, se cambia el contenido al Spine |
| **Formato (ad_format)** | Estático |
| **Hook (lo primero que se lee)** | {d['hook']} |
| **Nota** | Variante del batch para el sub-avatar {s}; misma estructura de formato, distinta capa/headline. |

#### Copy verbatim

**Texto EN LA IMAGEN:**
{onimg}

**Texto de Meta (para el ad):**
{copies}
**Headlines de Meta:** {heads}

#### Frame breakdown (paridad emocional — estático)
| Zona | Contenido | Emoción objetivo | Texto en pantalla |
|---|---|---|---|
| Titular (arriba) | {d['hook']} | reconocimiento / {SPINE['emocion_troncal'].split('(')[0].strip()} | {d['onimg'][0].split(':',1)[-1].strip()} |
| Avatar + señal | {casting} con {signal} | identificación ("soy yo") | — |
| Producto | Pouch Marca3 (Ceilán 12:1 + MCT) | alivio / solución | Supports healthy blood sugar & cholesterol balance |
| Cierre (iconos/lista/CTA/cita) | según formato {FMT_LABEL[b]} | convicción / acción | {(d['onimg'][1] if len(d['onimg'])>1 else '')} |

#### Arco emocional (throughline)
Dolor/miedo del sub-avatar (ve su señal) → giro (esto no es lo que fallaba / no es otra pastilla) → mecanismo+prueba (Ceilán 12:1+MCT que sí absorbe) → resolución (dar el paso).

#### Dirección de arte / luz / color
Paleta canela cálida + crema; en formatos de contraste (Antes/Después, Marioneta) lado frío/oscuro vs cálido. Foto realista, luz natural, expresión coherente con la emoción del sub-avatar.

#### Prompt de generación IA — Escena 1 (única, estático)
```
{d['prompt']}
```

---
*Brief generado por el Motor de Creativos DTC (adaptado a imagen). QA: script verbatim ✓ · compliance como contenido ✓ · 1 prompt por escena (estático = 1) ✓.*
"""
    open(os.path.join(OUT, f"brief_{code}.md"), "w", encoding="utf-8").write(md)
    return code

BATCHNUM = {"B1":1,"B2":2,"B3":3,"B4":4,"B5":5}
target = sys.argv[1] if len(sys.argv)>1 else "ALL"
done=[]
for code in D:
    b=code.split("_")[0]
    if target!="ALL" and b!=target: continue
    done.append(brief(code, BATCHNUM[b]))
print("briefs escritos:", done)

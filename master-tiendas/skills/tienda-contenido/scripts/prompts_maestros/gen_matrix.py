# -*- coding: utf-8 -*-
# Matriz 9 formatos visuales del board x angulos ganadores, adaptado al producto (sin estacional).
# Ortografia corregida: tildes + ñ en todo el texto fuente. Sin la palabra 'CTA' (nano la renderizaba literal).
import json, os, sys
OUT = r"D:\CarpetaAnterior\FOTOS_HF\prompts"
POUCH = "D:/videos/assets/pouch/MOCKUP.png"
MARKETS = {
 "es": {"OFFER":"3 BOTES 69,95 EUR (23,32/bote) MÁS VENDIDO; 5 BOTES 104,95 EUR (20,99/bote); 1 bote 34,95 EUR antes 79,95 EUR",
        "FROM":"desde 20,99 EUR / bote", "OFF":"-56%", "P3":"3 BOTES 69,95 EUR"},
 "mx": {"OFFER":"3 BOTES $1,399 ($466/bote) MÁS VENDIDO; 5 BOTES $1,939 ($388/bote); 1 bote $699",
        "FROM":"desde $388 / bote", "OFF":"-44%", "P3":"3 BOTES $1,399"},
}
# NOTA: no listar palabras de ejemplo aqui (nano las renderizaba como placeholders). Solo reglas.
ANTITYPO = ("Render every Spanish word EXACTLY as written in this prompt, keeping all tildes and the letter ñ. "
 "Do not drop accents, do not swap ñ for n, do not move a tilde to the wrong letter. "
 "IMPORTANT: never render the literal words 'CTA', 'button', 'headline', 'pill', 'placeholder', 'insert', 'label' as visible text on the image; "
 "only render the exact quoted Spanish phrases given. Do not repeat/duplicate any headline, badge or bar twice. "
 "All text in Spanish, zero English except the brand on the pouch. Keep the attached Marca3 Canela de Ceilan pouch EXACT (same label/design).")

# Cada angulo: H=titular, SUB=subtitulo/miedo, TEST=testimonio, Q=lista de 4 (preg,resp), BEN=6 beneficios
ANGLES = {
 "ozempic": {
   "H":"EL OZEMPIC NATURAL", "SUB":"Sin agujas, sin receta cara. Apoya tu glucosa desde la raíz.",
   "TEST":"Iba camino a la insulina. Con esto mi azúcar en ayunas bajó de 140 a 118 y mi médico me preguntó qué hacía distinto.",
   "PERS":"Javier L., 61, Sevilla", "TAG":"DIABETES TIPO 2 - YA VA EN SU 3ER FRASCO",
   "BAND":"El apoyo tipo GLP-1 natural, sin pincharte.",
   "Q":[("¿Es como el Ozempic?","Apoyo natural tipo GLP-1, sin agujas ni receta."),
        ("¿Cómo se toma?","UNA CÁPSULA al día con agua."),
        ("¿Puedo tomarlo con mi medicación?","SÍ, es complemento. Consulta a tu médico."),
        ("¿Cuándo veo resultados?","Primeras diferencias el DÍA 7, completos AL MES.")],
   "BEN":["Apoyo tipo GLP-1 natural","Sin agujas","Menos antojos","Apoya tu glucosa","Una cápsula al día","Garantía 60 días"] },
 "senales": {
   "H":"SI TIENES ESTAS SEÑALES, TU AZÚCAR YA SUBIÓ", "SUB":"Sed que no se quita, cansancio tras comer, orinar de noche, vista que se nubla.",
   "TEST":"Tenía todas las señales y las ignoré. A las pocas semanas de tomarlo mi azúcar en ayunas bajó.",
   "PERS":"Manuel R., 59, Valencia", "TAG":"PREDIABETES - YA VA EN SU 3ER FRASCO",
   "BAND":"Apoya tu glucosa antes de que el daño avance.",
   "Q":[("¿Qué señales da el azúcar alto?","Sed, cansancio, orinar de noche, vista borrosa."),
        ("¿Cómo se toma?","UNA CÁPSULA al día con agua."),
        ("¿Sirve si ya tengo síntomas?","Sí, apoya tu glucosa desde la raíz."),
        ("¿Cuándo veo resultados?","Primeras diferencias el DÍA 7, completos AL MES.")],
   "BEN":["Apoya tu glucosa","Menos cansancio","Energía estable","Menos antojos","Una cápsula al día","Garantía 60 días"] },
 "higado": {
   "H":"TU AZÚCAR SUBE DE NOCHE POR TU HÍGADO", "SUB":"Y la pastilla no lo toca. La canela de Ceilán ayuda a frenarlo.",
   "TEST":"Amanecía con el azúcar alto sin haber comido nada. Esto por fin lo movió y duermo tranquilo.",
   "PERS":"Gerardo T., 57, Madrid", "TAG":"DIABETES TIPO 2 - YA VA EN SU 3ER FRASCO",
   "BAND":"Frena la fábrica de azúcar de tu hígado.",
   "Q":[("¿Por qué sube de noche?","Tu hígado libera glucosa mientras duermes."),
        ("¿La pastilla lo frena?","Baja el número pero no toca esa causa."),
        ("¿Cómo se toma?","UNA CÁPSULA al día con agua."),
        ("¿Cuándo veo resultados?","Primeras diferencias el DÍA 7, completos AL MES.")],
   "BEN":["Frena el hígado de noche","Apoya tu glucosa","Mejor ayunas","Energía estable","Una cápsula al día","Garantía 60 días"] },
 "metformina": {
   "H":"LA METFORMINA BAJA EL NÚMERO, NO LA CAUSA", "SUB":"Y a muchos les enferma el estómago. Toca la raíz, sin diarrea.",
   "TEST":"La metformina me tenía corriendo al baño. Esto lo tomo junto y sin malestar, y mi número bajó.",
   "PERS":"Eduardo S., 58, Bilbao", "TAG":"DIABETES TIPO 2 - YA VA EN SU 3ER FRASCO",
   "BAND":"El complemento que tu médico no tuvo tiempo de darte.",
   "Q":[("¿Puedo tomarlo con mi metformina?","SÍ, es complemento. Consulta a tu médico."),
        ("¿Da diarrea como la metformina?","No. Una cápsula al día, sin malestar."),
        ("¿Reemplaza mi medicación?","No, la complementa. Nunca la dejes por tu cuenta."),
        ("¿Cuándo veo resultados?","Primeras diferencias el DÍA 7, completos AL MES.")],
   "BEN":["Toca la causa","Sin diarrea","Apoya tu glucosa","Junto a tu medicación","Una cápsula al día","Garantía 60 días"] },
 "dano": {
   "H":"EL DAÑO NO DUELE HASTA QUE ES TARDE", "SUB":"Pies, ojos, riñones: cada semana sin actuar avanza en silencio.",
   "TEST":"No quería terminar como mi padre, con diálisis. Empecé a tiempo y mi azúcar en ayunas bajó.",
   "PERS":"Rosa M., 57, Sevilla", "TAG":"PREDIABETES - YA VA EN SU 3ER FRASCO",
   "BAND":"Apoya tu glucosa antes de que el daño avance.",
   "Q":[("¿Qué daña el azúcar alto?","Pies, ojos y riñones, en silencio y sin dolor."),
        ("¿Sirve si aún no tengo daño?","Sí, es el mejor momento para apoyar tu glucosa."),
        ("¿Cómo se toma?","UNA CÁPSULA al día con agua."),
        ("¿Cuándo veo resultados?","Primeras diferencias el DÍA 7, completos AL MES.")],
   "BEN":["Apoya tu glucosa","Protege tus órganos","Actúa a tiempo","Energía estable","Una cápsula al día","Garantía 60 días"] },
 "esposa": {
   "H":"A MI MARIDO LE BAJÓ EL AZÚCAR", "SUB":"Se lo di junto a su medicación y en semanas su ayunas bajó.",
   "TEST":"Se lo di a mi marido y en pocas semanas su azúcar en ayunas bajó de 140 a 118. Volvió a dormir tranquilo.",
   "PERS":"Lucía H., 55, Madrid", "TAG":"SU MARIDO YA VA EN SU 3ER FRASCO",
   "BAND":"El apoyo natural que le cambió las mañanas.",
   "Q":[("¿Se lo puedo dar a mi pareja?","Sí, junto a su medicación. Consulta a su médico."),
        ("¿Cómo se toma?","UNA CÁPSULA al día con agua."),
        ("¿En cuánto se nota?","Primeras diferencias el DÍA 7, completos AL MES."),
        ("¿Y si no funciona?","Garantía de 60 días, le devolvemos cada céntimo.")],
   "BEN":["Apoya su glucosa","Mejor ayunas","Duerme tranquilo","Energía estable","Una cápsula al día","Garantía 60 días"] },
}

def beforeafter(a):
  return (f"Split before/after testimonial supplement ad, 4:5. Top: two side-by-side real photos of the SAME man ~60 in a kitchen, left tagged 'DÍA 1' (black tag) tired, right tagged 'DÍA 14' (green tag) energetic smiling. Show each day tag EXACTLY ONCE, do not duplicate them. Bottom white: left a Spanish testimonial quote with key numbers in red/green: '{a['TEST']}'. Right: five gold stars, round avatar, '{a['PERS']}', small gray '{a['TAG']}'. A teal band: '{a['BAND']}' Tiny disclaimer '*Los resultados individuales pueden variar.' An orange rounded button that says 'QUIERO PROBARLO' and 'ENVÍO GRATIS'. Integrate the pouch small in the testimonial area. "+ANTITYPO)

def billboard(a):
  return (f"A real city bus-stop billboard poster on a street (blurred street, trees, car behind), 4:5. Poster: top huge bold black '{a['H']}'. A real hand holding the pouch upright with two more pouches behind. Teal underlined line: '{a['SUB']}' Big headline 'OFERTA - {M['P3']}'. Trust row: 'Envío GRATIS | 100% Natural | 60 días de prueba'. A dark rounded button that says 'QUIERO EL MÍO AHORA'. Small '+858 reseñas | 4.7 Excelente'. Realistic outdoor billboard mockup. "+ANTITYPO)

def warehouse(a):
  return (f"Dark warehouse scarcity ad, 4:5. Dim warehouse, wooden pallets and open boxes overflowing with many Marca3 Canela de Ceilan pouches, a tape gun on the floor. Foreground a real hand holding one pouch close to camera. Top white bold headline '{a['H']}' small, then bold 'STOCK LIMITADO'. A boxed subline 'AYÚDANOS A LIMPIAR NUESTROS ESTANTES'. A white box with green bold 'HASTA {M['OFF']} ->'. Gritty, real, native. "+ANTITYPO)

def pedestals(a):
  return (f"Premium dark offer ad, 4:5, near-black background with gold arcs and sparkles. Top huge bold white headline '{a['H']}'. A white rounded pill dark text 'OFERTA LIMITADA'. Center: three Marca3 Canela de Ceilan pouches on three black glossy pedestals with gold edge lighting. Gold price line '{M['P3']}'. Small teal subline '{a['SUB']}' No other floating words or labels around the pedestals. Luxurious premium retail. "+ANTITYPO)

def shelfstock(a):
  return (f"Scarcity ad over a real photo of a store shelf packed with rows of the Marca3 Canela de Ceilan pouch, 4:5. Top: yellow warning triangle and huge red-outlined white '{a['H']}' small above bold 'ÚLTIMAS UNIDADES' (spell ÚLTIMAS with the accent on the U, never on the I). One single black+red bar reading 'Stock de esta semana: 89% VENDIDO' (show this bar only once, do not duplicate it). A green rounded button that says 'PIDE EL TUYO'. Urgent, real, native. "+ANTITYPO)

def radialbenefits(a):
  bens=", ".join([f"'{b}'" for b in a["BEN"]])
  return (f"Clean light benefit-callout offer ad, 4:5, soft white-to-mint background. Top teal bold headline '{a['H']}'. Center the pouch as hero with a black starburst badge reading 'OFERTA LIMITADA'. Around the pouch six small teal line icons each with a short Spanish label: {bens}. Bottom 'Garantía 60 días - Envío gratis' and small price '{M['FROM']}'. "+ANTITYPO)

def faq(a):
  q=a["Q"]
  cards="; ".join([f"card{i+1} '{qq}' -> '{aa}'" for i,(qq,aa) in enumerate(q)])
  return (f"4-question FAQ offer ad, 4:5, white background. Top black bar 'Todo lo que nadie te dice antes de comprarlo' then large teal+gray headline '4 PREGUNTAS / 4 RESPUESTAS. SIN LETRA CHICA'. Four rounded Q&A cards in the corners around the centered pouch, each with a colored round '?' bubble and a bold Spanish question plus answer: {cards}. Bottom teal band 'Sin trucos. Solo lo que necesitas para decidir.' A red rounded button that says 'VER LA OFERTA' and 'ENVÍO GRATIS'. "+ANTITYPO)

def mostordered(a):  # ex-cyberday, sin estacional
  return (f"A real hand holding the Marca3 Canela de Ceilan pouch close to camera over blurred cardboard shipping boxes (more pouches inside) on a wooden desk near a bright window, 4:5. Top bold black '{a['H']}' then big bold green 'EL MÁS PEDIDO' and black '{a['SUB']}'. A white circle badge with green text 'OFERTA - {M['P3']}'. Bottom a white rounded button that says 'APROVECHAR HASTA {M['OFF']} ->'. Bright native ecommerce, NO seasonal, NO cyberday. "+ANTITYPO)

def clocksign(a):  # ex-beach, fondo neutro
  return (f"Urgency offer ad on a clean neutral studio background (soft warm beige, NO beach, NO summer), 4:5. Top red bar with an alarm-clock icon and bold white 'OFERTA LIMITADA' then yellow bold '{M['P3']}'. Center: a red alarm clock on the left and the Marca3 Canela de Ceilan pouch standing in the middle, and a small card on the right reading '{M['OFF']}' in red. White bold headline '{a['H']}' and yellow 'STOCK LIMITADO'. "+ANTITYPO)

FORMATS = {"beforeafter":beforeafter,"billboard":billboard,"warehouse":warehouse,"pedestals":pedestals,
 "shelfstock":shelfstock,"radialbenefits":radialbenefits,"faq":faq,"mostordered":mostordered,"clocksign":clocksign}

ang = sys.argv[1] if len(sys.argv)>1 else "ozempic"
mk = sys.argv[2] if len(sys.argv)>2 else "es"
M = MARKETS[mk]
a = ANGLES[ang]
suffix = "" if mk=="es" else "_"+mk
prompts=[]
for fname, fn in FORMATS.items():
    prompts.append({"id":f"AN.{ang}.{fname}{suffix}","formato":f"{fname} [{mk}]","aspect_ratio":"4:5","full_prompt":fn(a)})
obj={"batch":f"AN_{ang}{suffix}","avatar":"Most Aware matrix","tema":f"{ang} {mk}",
     "reglas_globales":{"modelo":"nano_banana_2","pouch_ref":POUCH,"aspect_ratio_default":"4:5","resolucion":"2k"},
     "prompts":prompts}
open(os.path.join(OUT,f"AN_{ang}{suffix}_PROMPTS_JSON.json"),"w",encoding="utf-8").write(json.dumps(obj,ensure_ascii=False,indent=2))
print(f"escrito AN_{ang}{suffix}", len(prompts),"formatos")

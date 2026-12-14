#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
parse_research.py — DOSSIER MAESTRO -> bz_research_*

    python parse_research.py            # escribe
    python parse_research.py --dry-run  # solo muestra

ORIGEN: D:\\apify\\marca3\\DOSSIER MAESTRO — Marca3 (Investigación Integral).md
(el dossier es el ORIGEN, no la verdad: si cambia, se re-parsea. Todo entra con
origen='research' y editado=false, así que cualquier cosa que el equipo toque después
queda distinguible de lo que salió de la investigación.)

REGLAS QUE SIGO (white-label CLAUDE.md §8):
  - Fidelidad literal. No completo huecos. NULL si el doc no lo dice.
  - Un dato inventado acá se vuelve una decisión de negocio equivocada.
  - Lo que no mapea limpio se REPORTA (ver AMBIGUEDADES abajo), no se maquilla.

`producto` = 'Canela' en TODAS las filas de research. Ojo: en el resto del sistema
`producto` significa MERCADO (Spain/Mexico/UsaLatino) porque Marca3 es 1 SKU en N
países. Pero el research es del PRODUCTO y aplica a todos los mercados por igual: el
dossier cubre "México y España" en un solo cuerpo. Meterlo como 'Spain' sería mentir.
Los ads linkean por FK (avatar_id/deseo_id/angulo_id), así que el label no rompe nada.
"""
import json, io, os, sys, argparse, urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
CFG = json.loads(io.open(os.path.join(BASE, "marca.config.json"), encoding="utf-8").read())
SB_URL = CFG["supabase"]["url"]
SB_KEY = os.environ['SUPABASE_SERVICE_ROLE_KEY']  # SECRETO
PRE = CFG["supabase"]["prefijo_tablas"]
P = "Canela"
DOC = "DOSSIER MAESTRO — Marca3 (Investigación Integral)"

# ============================================================================
# 3.1 + 3.3 — AVATARES
# rango_edad va NULL A PROPÓSITO en todos: el §3.4 dice explícitamente que no se
# puede afirmar edad ni género, que "mujer de 45+" sería inferencia y no dato.
# nivel_conciencia va NULL salvo donde el doc habla del nivel: no invento códigos
# de Schwartz que el dossier no asigna.
# ============================================================================
AVATARES = [
    dict(codigo="CORE", orden=0,
         nombre="El que hace todo bien y aún así el cuerpo le avisa",
         descripcion="Adulto hispanohablante que acaba de recibir una señal de alarma (diagnóstico de prediabetes, diagnóstico reciente de tipo 2, o síntomas que lo asustaron) y que no quiere solo bajar un número: quiere entender qué le pasa y atacar la causa.",
         que_cree="Que no experimenta la enfermedad como una cifra, sino como un cuerpo que le manda señales que no sabía leer. Aspira a REVERTIR, no a administrar de por vida — y ya cree que es posible.",
         que_necesita_oir="Que no es su falta de disciplina: es biología. Y que se puede atacar la causa.",
         dolor="El susto del diagnóstico. Miedo a las complicaciones y a la dependencia — no la abstracción 'diabetes', sino imágenes concretas y familiares (riñón, diálisis).",
         deseo="Revertir, no administrar. El final feliz: 'me quitaron la pastilla porque ataqué la causa'.",
         escepticismo="Escaldado de curas mágicas. Desconfianza de fondo hacia médicos e industria farmacéutica.",
         ev_ids=["EV2f54103f7b2c", "EVfbbbef70d2f6", "EVf84c6630ce43", "EV09c67a4e3dcc",
                 "EVe40ca05e78db", "EV64313ad7a56d", "EV9935ba4f6b47"]),
    dict(codigo="A", orden=1,
         nombre="El preventivo que entra por un síntoma visible",
         descripcion="No llega por una cifra sino por algo que ve o siente: manchas oscuras en el cuello, panza que no baja, antojos incontrolables.",
         que_cree="Que sus síntomas son otra cosa (estrés, higiene, edad).",
         que_necesita_oir="Que ese síntoma visible es su insulina avisando.",
         dolor="Manchas oscuras en el cuello, panza que no baja, antojos incontrolables.",
         notas="El doc lo marca como EL MÁS FÁCIL DE ENGANCHAR EN FRÍO, porque el síntoma es su propia prueba.",
         ev_ids=["EVc53655e6db93"]),
    dict(codigo="B", orden=2,
         nombre="El tipo 2 que ya toma metformina y quiere reducir su dependencia",
         descripcion="Ya está medicado, desconfía del fármaco y busca 'sumar' algo natural.",
         que_cree="Que la pastilla le está dañando los riñones y no ve mejoría.",
         que_necesita_oir="'Súmale, no reemplaces'.",
         deseo="Reducir su dependencia del fármaco.",
         escepticismo="Desconfía del fármaco.",
         compliance_flag=True,
         compliance_nota="El dossier (Partes VIII y IX) advierte: convertir la desconfianza en 'deja tu medicamento' es médicamente falso E ILEGAL. El equilibrio correcto es 'empodérate entendiendo la causa'. Ver también la corrección del villano-metformina en COMPARACION_DOSSIER (mito + ilegal en MX).",
         ev_ids=["EV52a119264c6b"]),
    dict(codigo="C", orden=3,
         nombre="El buscador de reversión total",
         descripcion="Cree firmemente que se revierte y busca protocolo (keto, ayuno, dieta).",
         que_cree="Que la diabetes se puede revertir cuando es por resistencia a la insulina.",
         nivel_conciencia="El doc lo llama 'el más avanzado en conciencia' (no le asigna un nivel de Schwartz)",
         ev_ids=["EV6ba215e682dd"]),
    dict(codigo="D", orden=4,
         nombre="La mujer con SOP / ovario poliquístico",
         descripcion="La resistencia a la insulina en mujeres aparece muy ligada al síndrome de ovario poliquístico, con un cuadro propio (manchas en cuello, aumento de peso, acné, alteraciones hormonales).",
         dolor="Manchas en cuello y axilas, aumento de peso, acné, testosterona elevada, ausencia de menstruación.",
         notas="NUEVO: descubierto en esta investigación. El doc lo llama 'un segmento coherente y DESATENDIDO'. No hay batches apuntándole todavía.",
         ev_ids=["EVf16d1c580509", "EV039d95fc9031"]),
]

# ============================================================================
# 4.2 — DESEOS. intensidad = PI (ES), que es un score REAL publicado por el doc
# (Índice de Prioridad 0-100, §2.4). orden_doc = el # del ranking.
# `tipo` solo cuando el propio nombre del tema lo dice ("Miedo…" -> miedo,
# "Motivación…" -> driver). En el resto va NULL: clasificarlos sería mi lectura,
# no la del dossier.
# ============================================================================
DESEOS = [
    (1, "Revertir / recuperar el control", 96, None, "El deseo maestro. Todo el mensaje se cuelga de aquí."),
    (2, "Ácido alfa lipoico (ALA)", 89, None, "El nicho ya conoce este suplemento (es lo que vende Nutrissa)."),
    (3, "Dieta / low-carb / ayuno", 86, None, "El camino que la gente ya intenta (y sufre)."),
    (4, "Resistencia a la insulina", 83, None, "El marco causal. Alto arbitraje: se desea pero casi nadie lo explica en español."),
    (5, "Natural vs. fármaco", 67, None, "Preferencia fuerte por lo natural. 'Súmale, no reemplaces'."),
    (6, "Canela", 49, None, "Ya asociada a bajar glucosa. En EE.UU. es tema #1 (Δ −51)."),
    (7, "Miedo a complicaciones", 48, "miedo", "Riñón, diálisis, ceguera. Miedo concreto, no abstracto."),
    (8, "Metformina (experiencia)", 46, None, "Se teme y se desea dejar (ver corrección de la Parte VIII)."),
    (9, "Grasa abdominal / panza", 43, None, "Gancho de apertura, síntoma vivido."),
    (10, "Miedo / shock del diagnóstico", 42, "miedo", "El punto de entrada emocional #1."),
    (11, "Antojos de azúcar / pan", 41, None, "Síntoma frustrante y cotidiano."),
    (12, "Manchas en el cuello (acantosis)", 39, None, "Síntoma visible + con respaldo médico. Oro para el sub-avatar A."),
    (14, "Hormigueo / neuropatía", 37, None, "Vívido, pero es complicación tardía (no señal temprana)."),
    (16, "Motivación: la familia", 32, "driver", "El 'porqué' que mueve a actuar."),
    (20, "Sueño / cansancio tras comer", 28, None, "Hook potente — pero NO es señal médica validada (Parte VIII)."),
    (21, "Puerta de la célula (metáfora)", 25, None, "Ya es lenguaje nativo del nicho."),
]
# (#13 'Objeción: precio' del ranking NO entra acá: es objeción, va a su tabla.)

# ============================================================================
# 4.6 — OBJECIONES
# ============================================================================
OBJECIONES = [
    dict(nombre="'No vendo milagros' / escepticismo", pi_score=None,
         origen_texto="El mercado está escaldado de curas mágicas: \"Esa es la solución: hacer cambio de vida. La gente quiere milagros\"",
         como_se_vence="No prometer magia. Encuadrar el producto como APOYO a un cambio real, con un mecanismo creíble, no como pastilla milagrosa.",
         ev_ids=["EV5a48885eb61c"]),
    dict(nombre="El precio — pero no el del producto, el de la DIETA", pi_score=38,
         origen_texto="\"Muy lindas tus recetas, pero cada uno come lo que tiene y lo que puede. ¡Es muy cara una dieta para diabéticos!\" / \"Pero soy pobre, gano 10 dólares al día, no puedo hacer esa dieta, algo más barato por favor\"",
         como_se_vence="Posicionar Marca3 como EL APOYO ACCESIBLE frente a la dieta cara e imposible de sostener: 'No necesitas una dieta de ricos: necesitas destrabar la puerta.'",
         ev_ids=["EV42d4d2e4aaef", "EVfdec0d30f044"]),
    dict(nombre="Desconfianza a los médicos y a la industria farmacéutica", pi_score=None,
         origen_texto="Sentimiento de fondo enorme, encarnado en la devoción por figuras como Frank Suárez (cuyos videos dominan el corpus de YouTube).",
         como_se_vence="El tono anti-establishment vende — PERO convertir esa desconfianza en 'deja tu medicamento' es médicamente falso e ilegal. El equilibrio correcto es 'empodérate entendiendo la causa', no 'no confíes en tu médico'.",
         ev_ids=["EVf7afc28a540b", "EV090934e411c2"]),
]

# ============================================================================
# 6.1 — MECANISMOS. La `sustanciacion` del UMP es la nota de honestidad del propio
# dossier, no un agregado mío: importa que viaje pegada al mensaje.
# ============================================================================
MECANISMOS = [
    dict(tipo="UMP", titulo="La puerta trabada de la célula (la causa oculta)",
         cuerpo="El problema no es que te falte disciplina ni que 'ya seas diabético para siempre'. Es que tu insulina está alta y la puerta de tus células está trabada. Por eso tienes antojos, sueño después de comer y grasa que no baja aunque hagas todo bien — y por eso la pastilla sola empuja el azúcar hacia adentro, pero no destraba la puerta.",
         sustanciacion="Hace tres cosas a la vez: (1) DES-CULPA (no es tu flojera, es biología); (2) explica por qué fallan las soluciones obvias; (3) es contra-intuitivo pero con sentido inmediato. ⚠️ NOTA DE HONESTIDAD DEL DOSSIER: el vínculo causal 'puerta trabada -> tus síntomas' es una HIPÓTESIS PERSUASIVA DE VENTA, no un hecho clínico probado sobre este producto. La evidencia respalda el marco general (la resistencia a la insulina es real y precede a la diabetes) pero NO prueba que esta cápsula destrabe nada. Por eso el copy dice 'apoya', no 'cura'."),
    dict(tipo="UMS", titulo="Canela de Ceilán 12:1 + MCT sobre la sensibilidad",
         cuerpo="Como el problema real es la puerta trabada, necesitas mejorar la sensibilidad — y para eso la canela de Ceilán concentrada 12:1 + MCT actúa sobre esa señal, baja en cumarina a diferencia de la Cassia barata que estresa el hígado.",
         sustanciacion="Parte VIII: 'Ceilán bajo en cumarina = más seguro' es 🟢 FUERTE (el mejor argumento). PERO 'la canela baja el azúcar' es 🟡->🟠 MODESTO y con una trampa, y el 'extracto 12:1' es 🟠 SIN RESPALDO DE EFICACIA."),
    dict(tipo="USP", titulo="Ataca la causa que la pastilla ignora",
         cuerpo="Ataca la causa que la pastilla ignora: destraba la puerta de tus células con canela de Ceilán 12:1 + MCT — apoya tu azúcar de raíz.",
         sustanciacion=None),
]

# ============================================================================
# 6.3 — LOS CINCO ÁNGULOS DE PRODUCCIÓN
# "Cada ángulo cuenta la MISMA historia (la puerta de la célula), entrando por una
# puerta distinta" — por eso se agrupa por ÁNGULO y no por ejecución.
# Los hooks salen del banco §6.2, que el doc organiza por ángulo.
# ============================================================================
ANGULOS = [
    dict(numero=1, nombre="Así avisa en silencio", eje="síntoma",
         formato_sugerido="Lista de síntomas a cámara (médico/enfermera)",
         avatar_codigo="A",
         hook="Empieza avisando en silencio: hambre constante, sueño después de comer y grasa abdominal. La mayoría lo ignora hasta que ya avanzó.",
         puente_ump="El síntoma vivido es la puerta de entrada emocional: el lector se reconoce antes de saber que es un anuncio de canela.",
         ev_ids=["EVf84c6630ce43", "EVc53655e6db93"]),
    dict(numero=2, nombre="No es el azúcar, es la puerta", eje="mecanismo",
         formato_sugerido="Animación del mecanismo",
         hook="Tu problema no es el azúcar — es que tu insulina está alta y la puerta de tus células no abre.",
         puente_ump="Doblar el arbitraje: responde directo a la pregunta que el mercado hace en voz alta (§4.3, '¿qué es la resistencia a la insulina?').",
         notas="El doc marca §4.3 como el HALLAZGO #1: el mercado PIDE que le expliquen la causa. Quien se la explique bien, gana su confianza."),
    dict(numero=3, nombre="Recuperé el control", eje="testimonio",
         formato_sugerido="Testimonio / UGC",
         avatar_codigo="B",
         hook="El día que ataqué la causa —no solo el número— fue el día que todo cambió.",
         puente_ump="El arco de identidad (§4.7): de 'soy diabético para siempre' a 'me salí de ser diabético'. El cliente no quiere la diabetes controlada: quiere dejar de ser 'el diabético'.",
         compliance_flag=True,
         compliance_nota="El doc dice literal: 'para el que ya toma metformina (con cuidado legal)'.",
         ev_ids=["EV9935ba4f6b47", "EV30d80ee9259a"]),
    dict(numero=4, nombre="No es tu disciplina, es biología", eje="des-culpar",
         formato_sugerido="Cara a cámara empático",
         hook="'Hago todo bien' y aún así subo de peso y vivo cansado. No es tu fuerza de voluntad — es una puerta trabada.",
         puente_ump="El UMP des-culpa: no es tu flojera, es biología."),
    dict(numero=5, nombre="La canela correcta, no la barata", eje="producto",
         formato_sugerido="Producto + diferenciador Ceilán/cumarina + garantía",
         hook="La canela correcta baja el azúcar en prediabetes — pero de Ceilán, no la Cassia barata que estresa el hígado.",
         puente_ump="El UMS: Ceilán bajo en cumarina vs Cassia. Es el único argumento con evidencia 🟢 FUERTE.",
         ev_ids=["EV7215ac1acc6b"]),
]

AMBIGUEDADES = """
LO QUE NO MAPEÓ LIMPIO (se reporta, no se maquilla — vale más que fingir que todo entró perfecto):

 1. El ranking de deseos §4.2 SALTA NÚMEROS: va 12 -> 14 -> 16 -> 20 -> 21. Los puestos
    13(=objeción precio, movido a su tabla), 15, 17, 18 y 19 no están en el doc. Entran 16
    deseos, no 21. NO inventé los que faltan.
 2. `rango_edad` va NULL en los 5 avatares A PROPÓSITO. El §3.4 dice que no hay datos
    demográficos fiables y que "mujer de 45+" sería inferencia. El doc se cuida solo: yo también.
 3. `nivel_conciencia` de los avatares: el dossier NO asigna niveles de Schwartz por avatar.
    El §5.1 dice del mercado entero "sabe el nombre, no entiende el mecanismo" (bajo-medio) y
    del avatar C dice "el más avanzado en conciencia". Lo puse como texto literal en C y NULL
    en el resto. Traducir eso a U/PR/SO/PD/MA sería inventarme una escala.
 4. `tipo` de los deseos (dolor|driver|miedo): el doc no clasifica. Solo lo llené donde el
    nombre del tema lo dice solo ("Miedo a complicaciones", "Miedo/shock", "Motivación: la
    familia"). En los otros 13 va NULL.
 5. Los deseos #2 (ALA) y #3 (dieta/ayuno) son de la CATEGORÍA, no de Marca3: el nicho los
    desea pero el producto no los ofrece. Quedan como research fiel; no son ángulos vendibles.
 6. El ángulo 4 ("No es tu disciplina") no tiene banco de ganchos propio en §6.2: su hook lo
    tomé del grupo "control recuperado", que es donde el doc lo puso. Es mi lectura, no la del
    doc — revisalo.
 7. `deseo_id` de los ángulos queda NULL: el doc no linkea ángulo->deseo explícitamente.
    Se puede completar a mano si el equipo quiere esa lectura.
 8. El §4.2 trae PI(EN) y Δ por deseo — la tabla no tiene columnas para eso, así que ese dato
    (la brújula de arbitraje: qué está fresco en español) NO entra a la base. Vive solo en el
    dossier. Es una pérdida real: el Δ de "Resistencia a la insulina" (+35) y de "Canela" (−51)
    es media estrategia.
"""


def sb(metodo, tabla, filas=None, params=""):
    url = "%s/rest/v1/%s%s" % (SB_URL, tabla, params)
    h = {"apikey": SB_KEY, "Authorization": "Bearer " + SB_KEY,
         "Content-Type": "application/json; charset=utf-8", "Prefer": "return=representation"}
    data = json.dumps(filas, ensure_ascii=False).encode("utf-8") if filas is not None else None
    req = urllib.request.Request(url, data=data, headers=h, method=metodo)
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read().decode("utf-8")
        return json.loads(body) if body.strip() else []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    avs = [dict(producto=P, codigo=x["codigo"], nombre=x["nombre"],
                descripcion=x.get("descripcion"), rango_edad=None,   # ver AMBIGUEDADES #2
                nivel_conciencia=x.get("nivel_conciencia"),
                que_cree=x.get("que_cree"), que_necesita_oir=x.get("que_necesita_oir"),
                dolor=x.get("dolor"), deseo=x.get("deseo"), escepticismo=x.get("escepticismo"),
                compliance_flag=x.get("compliance_flag", False), compliance_nota=x.get("compliance_nota"),
                ev_ids=x.get("ev_ids"), notas=x.get("notas"), orden=x["orden"],
                origen="research", editado=False, creado_por="claude/parse_research.py") for x in AVATARES]

    des = [dict(producto=P, texto=t, tipo=tipo, orden_doc=n, intensidad=pi, notas=nota,
                origen="research", editado=False, creado_por="claude/parse_research.py")
           for (n, t, pi, tipo, nota) in DESEOS]

    obj = [dict(producto=P, **o) for o in OBJECIONES]
    mec = [dict(producto=P, **m) for m in MECANISMOS]
    ang = [dict(producto=P, numero=x["numero"], nombre=x["nombre"], eje=x.get("eje"),
                hook=x.get("hook"), puente_ump=x.get("puente_ump"),
                formato_sugerido=x.get("formato_sugerido"), avatar_codigo=x.get("avatar_codigo"),
                deseo_id=None,   # ver AMBIGUEDADES #7
                nivel_conciencia=None,
                compliance_flag=x.get("compliance_flag", False), compliance_nota=x.get("compliance_nota"),
                ev_ids=x.get("ev_ids"), notas=x.get("notas"),
                origen="research", editado=False, creado_por="claude/parse_research.py") for x in ANGULOS]

    print("Parse del dossier -> %s_research_*  (%s)" % (PRE, "DRY-RUN" if a.dry_run else "escribiendo"))
    print("  avatares   : %d" % len(avs))
    print("  deseos     : %d" % len(des))
    print("  angulos    : %d" % len(ang))
    print("  objeciones : %d" % len(obj))
    print("  mecanismos : %d" % len(mec))
    if a.dry_run:
        print(AMBIGUEDADES)
        return

    for tabla, filas, oc in (("avatares", avs, "producto,codigo"), ("deseos", des, "producto,texto"),
                             ("angulos", ang, "producto,nombre"), ("objeciones", obj, "producto,nombre"),
                             ("mecanismos", mec, "producto,tipo,titulo")):
        r = sb("POST", "%s_research_%s" % (PRE, tabla), filas,
               "?on_conflict=%s" % oc)
        print("  %-11s -> %d filas" % (tabla, len(r)))
    print(AMBIGUEDADES)


if __name__ == "__main__":
    main()

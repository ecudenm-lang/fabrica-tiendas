# -*- coding: utf-8 -*-
"""VoC de los CUATRO ANGULOS NUEVOS de C, medidos contra los seis originales.

POR QUE
  Los seis angulos originales de C se eligieron por VoC nombrado, y eso metio TRES angulos de
  medicion en la capa del MIEDO y dejo fuera el unico que ataca el deseo nucleo. La regla
  corregida dice que el eje lo fija el spine, no el contador — pero una vez fijado el eje,
  conviene saber cuanto se habla de cada uno. Eso es esto.

MISMO METODO, A PROPOSITO
  Misma arena (solo comunidades de presion), mismo filtro de capa C sin tocar, mismo
  etiquetado multiple, y **lexicos de amplitud pareja: entre 6 y 9 alternativas cada uno**.
  Si los nuevos llevaran mas alternativas que los viejos, saldrian inflados y la comparacion
  no valdria nada — fue el fallo #2 de las corridas viejas.

LO QUE ESTA MEDICION NO PUEDE DECIR
  Sigue contando **lenguaje nombrado**, que es la limitacion que nos trajo aqui. Asi que un
  numero bajo en C-A o C-D **no los descalifica**: dice que se habla poco de eso con esas
  palabras. Lo que si es informativo es un numero ALTO, porque significa que ademas de ser
  el eje correcto, la gente lo dice.
"""
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
RAW = r'D:\apify\marca1\raw'  # MARCA: ruta de datos de la marca -> tiendas/<slug>/research/raw
REPORTS = r'D:\apify\marca1\reports'  # MARCA: tiendas/<slug>/research/reports
FUENTE = os.path.join(RAW, 'voc_arctic.json')
PRESION = ('bloodpressure', 'hypertension', 'highbloodpressure')  # MARCA: comunidades de la CONDICION = arena neutral (propuesta research.comunidades)
UK = re.compile(r'\b(gp\b|nhs|surgery|chemist|boots|mmol|stone\b|consultant|a&e)\b', re.I)  # MARCA: marcador de pais (propuesta research.marcador_pais; depende de marca.pais)

# el filtro de capa C, copiado sin tocar de angulos_voc.py
CAPA_C = re.compile(
    r"\b(anxiet|anxious|panic|scared|terrified|frightened|afraid|worried|worry|"
    r"stroke|heart attack|kidney|organ|damage|dying|die)", re.I)

# ── los SEIS originales, copiados sin tocar, para tener la referencia en la misma corrida ──
VIEJOS = [
 ('C1', 'te dieron el riesgo y ni un instrumento',
  r"\b(silent killer|no symptoms|without symptoms|asymptomatic|feel(ing)? (completely )?fine|"
  r"did ?n[o']?t feel|no warning|call 999|999\b)"),
 ('C2', 'el bucle: ansiedad y lectura se empujan',
  r"\b(made my anxiety|anxiety (got|is) worse|anxious about (the|my) reading|"
  r"the more i check|checking makes|obsess|spiral|worked myself up)"),
 ('C3', 'la contraprueba: todo sale normal',
  r"\b((came|come) back normal|all (came back )?normal|tests? (are|were|came) normal|"
  r"everything (was |came back )?normal|bloods? (were|are) (fine|normal)|"
  r"ecg (was|is) (fine|normal)|nothing wrong)"),
 ('C4', 'dos medicos, respuestas opuestas',
  r"\b(second opinion|another (doctor|gp|pcp)|different (doctor|gp|pcp)|new (gp|pcp|doctor)|"
  r"one doctor (said|told)|two doctors|first (doctor|gp) said)"),
 ('C5', 'el aparato se volvio la enfermedad',
  r"\b(times a day|\d+ times|put (the|my) (machine|monitor) away|stopped checking|"
  r"ca ?n[o']?t face|look of the bp machine|hid(e|ing)? (the|my) (machine|monitor)|"
  r"checking (it )?constantly)"),
 ('C6', 'que le hace la pastilla a los organos',
  r"\b(stress on (your|my|the) kidney|damage (my|the) (kidney|liver)|kidney (function|levels)|"
  r"bad for (my|your) (kidney|liver)|harm (my|the) kidney|meds? (that )?(can )?affect (my|the) "
  r"kidney|long term (effects?|damage) of (the )?(meds?|tablets?))"),
]

# ── los CUATRO NUEVOS ──────────────────────────────────────────────────────────
NUEVOS = [
 # capas 3 x 4 · la humillacion y la tranquilizacion que no aterriza.
 # Lo que se busca es el DESPACHO: que le devuelvan el miedo convertido en diagnostico.
 ('C-A', 'no te lo estas inventando',
  r"\b(all in (my|your) head|just anxiety|it ?s (just|only) (anxiety|stress)|"
  r"put it down to (anxiety|stress)|fobbed off|dismiss(ed|ive|ing)|"
  r"not taken seriously|made me feel like a hypochondriac|told me not to worry)"),

 # capas 1 x 2 · el dano silencioso y la vigilancia: le dieron el NOMBRE y no las
 # instrucciones. Ojo: comparte «silent killer» con C1 a proposito, porque es el mismo
 # disparador; lo que cambia es lo demas del lexico, que busca la AUSENCIA de guia.
 ('C-B', 'te dieron el nombre y no el mapa',
  r"\b(nobody (told|explained|said)|no ?one (told|explained|said)|"
  r"never explained|was ?n[o']?t told|not given any (advice|information)|"
  r"just told to monitor|left to (get on|figure)|do ?n[o']?t know what to look for|"
  r"what (am i|should i) (even )?looking for)"),

 # capas 4 x 1 · la tranquilizacion que no aterriza y el dano silencioso.
 # Mismo lexico que C3: mide la misma conversacion, cambia el encuadre del angulo.
 ('C-C', 'todo sale normal y el miedo no se mueve',
  r"\b((came|come) back normal|all (came back )?normal|tests? (are|were|came) normal|"
  r"everything (was |came back )?normal|bloods? (were|are) (fine|normal)|"
  r"ecg (was|is) (fine|normal)|nothing wrong)"),

 # capas 1 x 0 · el dano silencioso y el deseo nucleo (saber que mirar).
 # No es el C6 (que mira al FARMACO): mira al DANO y a si se puede ver.
 # OJO: la primera version llevaba `scan` como palabra SUELTA y cazaba cualquier TAC de
 # cualquier cosa (salio una cita de un TAC por dolor de cabeza). Es el fallo #2 del metodo:
 # una palabra suelta contra frases exactas no se compara. Fuera.
 ('C-D', 'la pared es el organo que si se mide',
  r"\b(damage (to|in) (my|the) (arter|vessel|eye|kidney)|artery damage|arterial damage|"
  r"damage (already|has been) done|what it ?s doing (to|inside)|"
  r"inside (my|the) arter|calcium score|end.organ damage|damaged? (my|the) vessels?)"),
]

PV = [(c, d, re.compile(p, re.I)) for c, d, p in VIEJOS]
PN = [(c, d, re.compile(p, re.I)) for c, d, p in NUEVOS]


def alternativas(patron):
    """Cuenta las alternativas del lexico, para verificar la amplitud pareja."""
    return patron.count('|') + 1


d = json.load(io.open(FUENTE, encoding='utf-8'))
arena = [x for x in d if x['sub'] in PRESION]
capa = [x for x in arena if CAPA_C.search(x['texto'])]
uk = [x for x in capa if UK.search(x['texto'])]
print('volcado %d · arena %d · capa C %d · con marcador UK %d'
      % (len(d), len(arena), len(capa), len(uk)))
print('')

print('amplitud de los lexicos (tiene que ser parecida, 6-9)')
print('  viejos: %s' % ', '.join('%s=%d' % (c, alternativas(p)) for c, _, p in VIEJOS))
print('  nuevos: %s' % ', '.join('%s=%d' % (c, alternativas(p)) for c, _, p in NUEVOS))
print('')


def mide(lista):
    out = []
    for c, desc, p in lista:
        a = sum(1 for x in capa if p.search(x['texto']))
        u = sum(1 for x in uk if p.search(x['texto']))
        out.append(dict(code=c, desc=desc, arena=a, uk=u,
                        pa=100.0 * a / max(1, len(capa)),
                        pu=100.0 * u / max(1, len(uk))))
    return out


todos = mide(PV) + mide(PN)
todos.sort(key=lambda f: -f['arena'])
print('%-2s %-5s %-42s %7s %7s %6s %6s' % ('', 'code', 'angulo', 'arena', '% capa', 'UK', '% UK'))
for i, f in enumerate(todos, 1):
    marca = 'N' if f['code'].startswith('C-') else ' '
    print('%-2s %-5s %-42s %7d %6.1f%% %6d %5.1f%%'
          % (marca, f['code'], f['desc'][:42], f['arena'], f['pa'], f['uk'], f['pu']))

# ejemplos reales de los nuevos, para poder leerlos y no fiarse solo del numero
print('')
print('CITAS de los cuatro nuevos (3 por angulo, recortadas)')
for c, desc, p in PN:
    print('')
    print('  %s · %s' % (c, desc))
    n = 0
    for x in capa:
        m = p.search(x['texto'])
        if not m:
            continue
        t = re.sub(r'\s+', ' ', x['texto'])
        i = max(0, m.start() - 90)
        print('     ...%s...' % t[i:m.end() + 90])
        n += 1
        if n == 3:
            break

io.open(os.path.join(REPORTS, 'ANGULOS_C_V2_VOC.json'), 'w', encoding='utf-8').write(
    json.dumps({'capa_C': len(capa), 'uk': len(uk), 'angulos': todos},
               ensure_ascii=False, indent=1))
print('')
print('json en reports/ANGULOS_C_V2_VOC.json')

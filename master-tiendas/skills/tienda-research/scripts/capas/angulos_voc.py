# -*- coding: utf-8 -*-
"""VoC por ANGULO dentro de cada capa del ajo UK.

POR QUE HACE FALTA
  `capas_final.py` mide el tamano de cada CAPA. `voces_capas.md` da las frases. Pero para
  elegir 4 de los 6 angulos de cada sub-avatar hace falta el volumen POR ANGULO, y eso no
  estaba medido: los angulos se escribieron leyendo las citas, no contandolas.

EL METODO ES EL MISMO QUE EL DE LAS CAPAS, a proposito
  1. ARENA NEUTRAL. Solo las comunidades de presion. Medir sobre el volcado entero infla
     lo que sea que el sub trate por definicion.
  2. DENTRO DE SU CAPA. El denominador de un angulo es su capa, no el corpus: un angulo es
     un sub-tema de la capa, y compararlo contra el total lo hunde artificialmente.
  3. AMPLITUD PAREJA. Cada angulo lleva entre 6 y 9 alternativas. Este fue el fallo #2 de
     las corridas viejas de capas: una palabra suelta contra frases exactas no se compara.
  4. ETIQUETADO MULTIPLE. Un texto puede tocar dos angulos, como en la vida. Las columnas
     suman mas de 100 y esta bien.

LIMITE, Y HAY QUE DECIRLO AL USARLO
  Mide VOLUMEN DE CONVERSACION, no intencion de compra. Reddit tira joven (71% por debajo
  de 40 entre los que declaran edad) y el comprador esta en 55-75. Sirve para ORDEN
  RELATIVO dentro de una capa, que es exactamente para lo que se usa aqui: elegir 4 de 6.

  python angulos_voc.py     -> reports/ANGULOS_VOC.md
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

UK = re.compile(r'\b(gp\b|nhs|surgery|chemist|boots|mmol|stone\b|consultant|a&e)\b', re.I)  # MARCA: marcador de pais (propuesta research.marcador_pais; depende de marca.pais)
PRESION = ('bloodpressure', 'hypertension', 'highbloodpressure')  # MARCA: comunidades de la CONDICION = arena neutral (propuesta research.comunidades)

# Los mismos patrones de capa de capas_final.py, sin tocar.
CAPA = {
 'C': r"\b(anxiet|anxious|panic|scared|terrified|frightened|afraid|worried|worry|"
      r"stroke|heart attack|kidney|organ|damage|dying|die)",
 'H': r"\b(side effect|dizzy|dizziness|ankles? (are )?swollen|swelling|cough|"
      r"exhausted|fatigue|brain fog|cramp|palpitation)",
 'B': r"\b(eat (healthy|clean|well)|exercise|running|gym|lost weight|losing weight|"
      r"low sodium|cut salt|dash diet|athlete|marathon|healthy weight|"
      r"still high despite|does ?n[o']?t make sense|no idea why|doing everything)",
 'G': r"\b(never understood|do ?n[o']?t understand|is this normal|are these normal|"
      r"dodgy reading|different every|fluctuat|accurate|white coat|first reading|"
      r"readings all over|what do these mean)",
}

# 6 angulos por capa. Entre 6 y 9 alternativas cada uno para que sean comparables.
ANG = {
 'C': [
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
 ],
 'H': [
  ('H1', 'no me lo invento: me dicen que no tiene relacion',
   r"\b(unrelated|not related to|nothing to do with (the|my) (med|tablet|pill)|"
   r"dismiss(ed|ive)?|making it up|being dramatic|in my head|not listed|"
   r"not (on|in) the leaflet)"),
  ('H2', 'la cifra esta bien y yo no',
   r"\b(ca ?n[o']?t drive|stopped driving|dizzy (when|on) (i )?stand|light ?headed|"
   r"fainted|passed out|nearly fell|head rush|dizzy spells?)"),
  ('H3', 'ni trabajar puedo',
   r"\b(ca ?n[o']?t work|off work|sick note|fit note|brain fog|ca ?n[o']?t concentrate|"
   r"ca ?n[o']?t function|struggling at work|work from home)"),
  ('H4', 'lo deje yo solo',
   r"\b(stopped taking|came off (my|the)|quit taking|stopped my (med|tablet|pill)|"
   r"without telling (my|the)|on my own|weaned myself|stopped it myself)"),
  ('H5', 'se lo dije y no quiso cambiarlo',
   r"\b(wo ?n[o']?t change|refused to change|would ?n[o']?t switch|same dose|"
   r"asked to switch|different (med|tablet|class)|another (med|tablet) instead|"
   r"kept me on)"),
  ('H6', 'no se que causa que',
   r"\b(is it the (med|tablet|pill)|not sure (if|whether) (it ?s|its) the|"
   r"could be the (medication|tablet|med)|or the blood pressure|"
   r"the meds? or the|hard to tell (if|whether))"),
 ],
 'B': [
  ('B1', 'hago todo bien y no se por que',
   r"\b(doing everything|no idea why|does ?n[o']?t make sense|still high despite|"
   r"why (have )?i developed|do ?n[o']?t know why|everything right|"
   r"everything (they|the doctor) (said|asked))"),
  ('B2', 'el pico es antes de hacer nada',
   r"\b(morning (spike|reading|bp)|in the mornings?|when i wake|first thing|"
   r"before (i get|getting) up|before breakfast|am reading|early morning)"),
  ('B3', 'verguenza, no frustracion',
   r"\b(embarrass(ed|ing)|ashamed|feel like a failure|judged|lectured?|"
   r"told off|feel (so )?stupid|guilty)"),
  ('B4', 'perdi peso y no se movio',
   r"\b(lost \d+ ?(kg|lbs?|stone|pounds)|lost a lot of weight|lost weight|"
   r"healthy weight|normal bmi|bmi (of |is )?\d|slim|not overweight)"),
  ('B5', 'la falsa tranquilidad de estar en forma',
   r"\b(athlete|marathon|half marathon|i run|running \d+|gym \d+|fittest|"
   r"in (great |good )?shape|very active|exercise tolerance)"),
  ('B6', 'vale la pena molestar al medico',
   r"\b(worth (going|seeing|booking)|should i (see|go|book)|waste of (their|his|her) time|"
   r"bother(ing)? (my|the) (gp|doctor)|make a fuss|do ?n[o']?t want to waste|"
   r"is this high enough)"),
 ],
 'G': [
  ('G1', 'bata blanca, y empiezo a dudarlo',
   r"\b(white coat|at the surgery|in the (doctor|gp)|at the (doctor|gp)|"
   r"different at home|higher (at|in) the (surgery|doctor)|"
   r"fine at home|lower at home)"),
  ('G2', 'cual de todas es la buena',
   r"\b(different every|readings? (are )?all over|which (one|reading)|more accurate|"
   r"boots|pharmacy machine|chemist machine|three (different )?readings?|"
   r"do ?n[o']?t match)"),
  ('G3', 'hay cifras en mi historial que no son ciertas',
   r"\b(on my (notes|record|file)|in my (notes|records|file)|wrote (it )?down|"
   r"went in my notes|on my chart|they recorded|logged as)"),
  ('G4', 'el manguito y como se toma',
   r"\b(cuff|wrist monitor|arm (position|support)|sitting for|feet flat|"
   r"over (my|the) sleeve|wrong size|cuff size)"),
  ('G5', 'deje de medirme por la manana',
   r"\b(stopped (taking|checking) (my|the) bp|do ?n[o']?t check (in the )?morning|"
   r"avoid checking|stopped measuring|skip(ped|ping)? (the )?morning|"
   r"do ?n[o']?t want to (see|know))"),
  ('G6', 'el de 24 horas lo zanjo',
   r"\b(24 ?hour|24 ?hr|ambulatory|abpm|monitor for (a|the) (day|24)|"
   r"wore a monitor|wearing a monitor|home monitoring kit)"),
 ],
}
PC = {k: re.compile(v, re.I) for k, v in CAPA.items()}
PA = {k: [(c, d, re.compile(p, re.I)) for c, d, p in v] for k, v in ANG.items()}

NOMBRE = {'C': 'C · miedo a lo que hace donde no se ve',
          'H': 'H · el farmaco me hace algo',
          'B': 'B · hago todo bien y no baja',
          'G': 'G · no entiendo mi lectura'}


def main():
    d = json.load(io.open(FUENTE, encoding='utf-8'))
    arena = [x for x in d if x['sub'] in PRESION]
    print('volcado %d · arena %d' % (len(d), len(arena)))

    L = ['# VoC por angulo — ajo UK', '',
         'Volumen de conversacion de cada angulo **dentro de su propia capa**, medido sobre '
         'la arena neutral (comunidades de presion) del volcado de Arctic Shift: %d textos '
         'de %d.' % (len(arena), len(d)), '',
         'Mismo metodo que `capas_final.py`: lexicos de amplitud pareja (6-9 alternativas '
         'por angulo) y **etiquetado multiple**, asi que las columnas suman mas de 100. El '
         'denominador de cada angulo es **su capa**, no el corpus: un angulo es un sub-tema '
         'de la capa y compararlo contra el total lo hundiria artificialmente.', '',
         '> **Mide volumen de conversacion, no intencion de compra.** Reddit tira joven '
         '(71% por debajo de 40 entre los que declaran edad) y el comprador esta en 55-75. '
         'Vale para el **orden relativo dentro de una capa**, que es justo para lo que se '
         'usa: elegir 4 de 6.', '']

    salida = {}
    for k in ('C', 'H', 'B', 'G'):
        capa = [x for x in arena if PC[k].search(x['texto'])]
        uk = [x for x in capa if UK.search(x['texto'])]
        filas = []
        for code, desc, p in PA[k]:
            a = sum(1 for x in capa if p.search(x['texto']))
            u = sum(1 for x in uk if p.search(x['texto']))
            filas.append(dict(code=code, desc=desc, arena=a, uk=u,
                              pa=100.0 * a / max(1, len(capa)),
                              pu=100.0 * u / max(1, len(uk))))
        filas.sort(key=lambda f: -f['arena'])
        for i, f in enumerate(filas):
            f['rank'] = i + 1
            f['entra'] = i < 4
        salida[k] = dict(capa=len(capa), uk=len(uk), angulos=filas)

        L += ['## %s' % NOMBRE[k], '',
              '%d textos en la capa, %d con marcador britanico.' % (len(capa), len(uk)), '',
              '| # | angulo | | arena | % de la capa | solo UK | % |',
              '|---|---|---|---|---|---|---|']
        for f in filas:
            L.append('| %d | **%s** %s | %s | %d | %.1f%% | %d | %.1f%% |'
                     % (f['rank'], f['code'], f['desc'],
                        'ENTRA' if f['entra'] else 'fuera',
                        f['arena'], f['pa'], f['uk'], f['pu']))
        L.append('')

    io.open(os.path.join(REPORTS, 'ANGULOS_VOC.md'), 'w', encoding='utf-8').write('\n'.join(L))
    io.open(os.path.join(REPORTS, 'ANGULOS_VOC.json'), 'w', encoding='utf-8').write(
        json.dumps(salida, ensure_ascii=False, indent=1))

    for k in ('C', 'H', 'B', 'G'):
        print('')
        print('%s  (capa %d textos)' % (NOMBRE[k], salida[k]['capa']))
        for f in salida[k]['angulos']:
            print('  %s %-4s %-46s %6d  %5.1f%%   UK %4d %5.1f%%'
                  % ('>>' if f['entra'] else '  ', f['code'], f['desc'][:46],
                     f['arena'], f['pa'], f['uk'], f['pu']))


main()

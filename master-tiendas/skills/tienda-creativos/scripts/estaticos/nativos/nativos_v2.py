# -*- coding: utf-8 -*-
"""Los nativos v2: UN copy por sub-avatar, 3 headlines y 3 fotos cada uno.

Decision del planteo: el copy NO cambia dentro del sub-avatar, para que la historia
del nativo sea la misma que abre su advertorial. Lo que se testea es la imagen y el
headline, o sea que el resultado es legible: si un adset gana, se sabe por que.

Los copies salen de los tres primeros tiempos del advertorial de cada uno (escena
del comportamiento -> inventario del costo -> la grieta), cortados donde el
advertorial sigue. Asi el lector que hace clic cae en la continuacion literal de lo
que acaba de leer, no en otra version de la misma cosa.

Largo: 900-1.400 caracteres. Referencia medida en gethookd: los de score 100 con
mas dias (Cheryl Wittman, Cardiovascular Support Group) corren confesiones largas
en primera persona con identidad profesional declarada.

Los 3 arquetipos de foto, sacados de lo que rinde en GB:
  N = EL NUMERO     el tensiometro con SU lectura, foto de telefono, cero texto
  C = EL CUERPO     la evidencia fisica (tobillo, cicatriz, escena medica)
  D = EL DOCUMENTO  etiqueta / analisis / recibos, plano cenital, letra real
"""

# ---------------------------------------------------------------- copies
COPY = {
'A': """I have not mentioned the cough to my GP in two years.

I sleep in the back bedroom now. Not because anything is wrong between my wife and
me — because at about ten at night I start coughing, and it comes in bursts until
one or two in the morning. I moved in 2024. The room still has my daughter's
curtain rail in it.

Ramipril since I was fifty-one. Amlodipine on top at fifty-four. Bisoprolol at
fifty-six. My reading this morning was 128 over 80, which my surgery is happy with.

And in seven years I have never once told them about the cough. Or the ankles — the
sock elastic leaves a ring you can put your thumb into by teatime. I told my wife
it was the heat. It was February.

I am a quantity surveyor. I have itemised other people's costs for thirty-one
years, and I had never once itemised my own.

Then a man I have known since school said one sentence to me at a wake, holding a
plate of sandwiches, and I have not been able to put it down since. It was about
what those three tablets were actually aimed at — and what they were never
designed to touch.""",

'B': """I run twenty-five miles a week and my blood pressure is 151 over 94.

I am forty-one. I weigh eighty-one kilos, which is what I weighed at university.
Three easy runs, one session, one long. My resting heart rate is fifty-two.

Here is the list I have been working through for four years. Read it properly,
because the point is how boring it is. Salt: nothing added, nothing processed.
Weight: same as it was at twenty. Alcohol: four units a week. Sleep: seven and a
half hours, tracked. Caffeine: one coffee, before nine. Beetroot: eighteen months.
Magnesium: a year. Meditation app: ninety-one days unbroken.

151 over 94 four years ago. 151 over 94 this morning.

I am a structural engineer. I calculate loads for a living — what a thing can
carry, for how long, before something in it gives. And in my trade you do not get
to write "keep monitoring" about a member carrying more than it was drawn to
carry.

There are men at my club who drink, smoke and sit at 118 over 76. I stopped
thinking that was unfair when somebody explained to me which part of this the list
never touched.""",

'C': """I read kidney bloods for nineteen years. Nobody ever came in asking about
their kidneys.

Nineteen years at a bench in Leeds running renal panels. Creatinine. eGFR. Urea.
Albumin-to-creatinine ratio. Thousands a week, in racks of gold-topped tubes
arriving from surgeries all over West Yorkshire.

I know what those patients were thinking about while their blood was in my rack,
because I have been on the other side of it with my own family. Is she going to put
the dose up. Can I ask her to put it down. Is there one without the cough.

That is the whole conversation. Nineteen years, and I could count on one hand the
number of patients I ever heard of asking their surgery what their filtration was
doing.

Then I went in about my own dose, and I did not ask either.

I went home and pulled my own results. 91 in 2019. 78 now. Every single one of
those readings sits inside normal, which is exactly why nobody said a word to me
about the direction they were travelling in.""",

'D': """£389.40 of supplements that could not have worked. I kept every receipt.

Six bottles in the second drawer by the sink, every one of them more than half
full. Garlic. Beetroot. CoQ10. Magnesium. Hawthorn. And a "cardio blend" that cost
£34 and smelled like a hedge.

Under them, held together with a bulldog clip, £389.40 of receipts. I photographed
every one, because I was a school business manager for twenty-two years and that
is simply what I do.

And on my phone, 574 blood pressure readings with the date stamped on
automatically, because I did not trust myself to be honest with a notebook.

Nineteen months. My average systolic fell by two points, which is not a fall, it is
noise.

So last March I put the lot in the drawer, shut it, and reached a conclusion I
suspect is yours as well: supplements do not work on me. Not "supplements do not
work". On me.

Then my nephew, who tests supplements for a living, asked me one question about
those bottles at a family party. Four minutes later I understood what nineteen
months and £389.40 had failed to teach me.""",

'E': """I stopped taking my statins in March and I did not tell my GP for nine
months.

There is a box on my windowsill, behind the coffee jar, and it has never been
opened. March to December. A repeat prescription I collected, brought home and put
where I would not have to look at it and nobody else would either.

I did not have a row with anybody. I did not read a conspiracy on the internet. I
just stopped, quietly, the way I now know a very large number of women do — and
then said nothing at my next review, because the conversation felt impossible to
start.

I spent twenty-two years as a dispensing technician in a community pharmacy in
this city. I have handed that exact box across a counter to four hundred women. I
know precisely how indefensible that was, and I did it anyway.

The aching went in about three weeks. What came instead was fear, because I had
removed the one thing standing between me and a number I knew, and put absolutely
nothing in its place.

That is the part nobody writes about. Not the side effects — the nine months
afterwards, uncovered and on your own with it.""",
}

# ---------------------------------------------------------------- headlines
# 3 por avatar, uno por arquetipo. Reglas que ya fijamos: <=40 caracteres, la
# presion nombrada sin ambiguedad, y la agresividad al final.
HEADLINE = {
'A': {'N': "128/80. And I Sleep In The Spare Room",
      'E': "128/80 Is The Reading They Approve",
      'D': "3 Pressure Pills. None Touch The Wall"},
'B': {'N': "151/94, Taken After Eleven Miles",
      'E': "Fittest Man At The Club. Worst Pressure",
      'D': "8 Things Done. Pressure Ignored All 8"},
'C': {'N': "My eGFR Went 91 To 78. Nobody Rang",
      'E': "High Pressure Is Visible In Your Eye",
      'D': "The eGFR Column Nobody Reads To You"},
'D': {'N': "574 Readings. Systolic Fell 2 Points",
      'E': "Six Half-Empty Bottles, Pressure Unmoved",
      'D': "£389.40 Of Garlic My Pressure Ignored"},
'E': {'N': "5.9 mmol/L, And A Box I Never Opened",
      'E': "9 Months Of Statins Behind A Coffee Jar",
      'D': "22 Years Selling £8.99 Pressure Garlic"},
}

DESTINO = {
 'A': 'https://ejemplo.com',
 'B': 'https://ejemplo.com',
 'C': 'https://ejemplo.com',
 'D': 'https://ejemplo.com',
 'E': 'https://ejemplo.com',
}

# el enlace de abajo del anuncio
DESCRIPCION = {
 'A': 'What the tablet was never aimed at',
 'B': 'The one line that was never on the list',
 'C': 'Ask your surgery for this column',
 'D': 'Turn your own bottle round and read it',
 'E': 'Aimed at the layer nobody has a column for',
}

if __name__ == '__main__':
    import io
    import re
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    print('%-3s %7s %7s  %s' % ('av', 'chars', 'palabras', 'headlines (<=40)'))
    for av in sorted(COPY):
        c = re.sub(r'\s+', ' ', COPY[av]).strip()
        hs = HEADLINE[av]
        largos = [k for k, v in hs.items() if len(v) > 40]
        print('%-3s %7d %8d  %s' % (av, len(c), len(c.split()),
                                    'OK' if not largos else 'LARGOS: %s' % largos))
        for k in ('N', 'C', 'D'):
            print('      %s  %-42s %d' % (k, hs[k], len(hs[k])))

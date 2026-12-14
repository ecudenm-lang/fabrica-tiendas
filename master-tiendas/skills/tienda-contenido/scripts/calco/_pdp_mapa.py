# -*- coding: utf-8 -*-
"""Mapa bloque -> {indice de nodo: texto Marca2 AR} para calcar la PDP de Marca5.
Los indices son los de ref/pdp_nodos.txt (split por etiquetas/style/script de cada bloque)."""

Q_STATS = '"Después de dos semanas, me levantaba con la cara menos hinchada y sentía las piernas más livianas al terminar el día."'

# nombre, descripcion, remate en negrita  (el original pone ahi los mg; Marca2 no declara mg)
ING = [('Cola de Caballo', 'Saca el líquido retenido que hincha tobillos, piernas y cara.', 'El drenante natural más usado del mundo'),
       ('Perejil', 'Rico en antioxidantes y potasio: elimina líquido sin dejarte agotada.', 'Donde el diurético arrastra, el perejil repone'),
       ('Aloe Vera', 'Depura y calma: desinflama la panza y pone en marcha las vías de limpieza.', 'Depurativo suave de uso diario'),
       ('Vitamina B1', 'Convierte lo que comés en energía y sostiene la circulación.', 'Deshinchada y con pilas')]
_ing = {}
for base in (36, 166):                      # el carrusel trae las 4 tarjetas dos veces
    paso = 30 if base == 36 else 34
    for k, (n, d, b) in enumerate(ING):
        i = base + k * paso
        _ing[i] = n; _ing[i + 6] = d + ' '; _ing[i + 8] = b

RES = [('"Ya no me levanto con la cara hinchada"', 'Yo pensaba que era por mi peso. Me maté con dietas y la cara seguía redonda. Con las gotas en dos semanas se me definió la cara. Era líquido estancado, no grasa.', 'Gabriela M., 44 años · Testimonio verificado', 'Cara Deshinchada', 'Mandíbula Definida'),
       ('"Los tobillos ya no me terminan el doble"', 'Laburo parada 10 horas y antes llegaba con los tobillos el doble y los zapatos apretados. Ahora siento las piernas livianas cuando termino el turno.', 'Carolina T., 39 años · Testimonio verificado', 'Tobillos Livianos', 'Menos Pesadez'),
       ('"El pantalón ya no me aprieta igual"', 'Yo decía que había engordado, pero en realidad estaba inflamada todo el día. Tomando las gotas todos los días la panza se desinfló y la ropa me queda mejor.', 'Karina R., 38 años · Testimonio verificado', 'Panza Desinflamada', 'Cambio Gradual'),
       ('"No es como un diurético fuerte"', 'Me daba miedo pasarme el día en el baño. Con las Gotas Marca2 nada que ver: la liviandad fue apareciendo de a poco, sobre todo en manos y piernas.', 'Patricia S., 55 años · Testimonio verificado', 'Rutina Suave', 'Uso Diario'),
       ('"Los zapatos me vuelven a entrar cómodos"', 'Con el calor se me hinchaban muchísimo los pies. Después de varias semanas tomándolas todos los días, los zapatos ya no me aprietan a la tarde.', 'Mabel A., 46 años · Testimonio verificado', 'Pies Menos Hinchados', 'Más Comodidad'),
       ('"Me siento liviana otra vez"', 'Con la menopausia sentía que mi cuerpo retenía todo. Con esta rutina recuperé una liviandad que ya extrañaba.', 'Claudia G., 52 años · Testimonio verificado', 'Equilibrio Diario', 'Sensación de Liviandad')]
_res = {}
for k, (t, x, q, a, b) in enumerate(RES):
    i = 168 + k * 102
    _res[i] = t; _res[i + 4] = x; _res[i + 16] = q; _res[i + 22] = a; _res[i + 26] = b

M = {
 'pFewHt': {30: 'Sentí la Liviandad en Tu Cuerpo',
            34: 'Destapa el drenaje natural de líquidos para que te veas menos hinchada y te sientas más liviana durante todo el día.',
            98: 'Piernas Livianas'},
 '9CJi63': {},
 'hkDnGF': {44: 'Personas reales cuentan su experiencia', 50: 'Cambios que se Notan en el Día a Día',
            100: '"Yo me levantaba con la cara hinchada aunque hubiera dormido bien. Después de dos semanas con las Gotas Marca2, tengo los ojos más despejados y ya no me veo tan cansada en el espejo."',
            176: '"Laburo todo el día parada y a la tarde se me hinchaban los tobillos. Ahora llego a casa con las piernas menos pesadas y ya no me queda la marca de las medias."',
            252: '"Sentía la panza como un globo y el pantalón me apretaba desde temprano. Con la rutina diaria estoy menos inflamada y la ropa ya no me molesta igual."',
            328: '"Pensé que era otro diurético, pero no me la paso en el baño. Lo que noto es una liviandad que va llegando de a poco, sobre todo en manos, cara y piernas."'},
 'DEDcpX': {14: '¿Por qué confiar en Marca2?', 50: 'Industria', 52: 'Argentina', 86: 'Aprobado por', 88: 'ANMAT',
            110: 'Sin Diuréticos Químicos', 126: 'Sin Efecto Rebote', 158: 'Envío Gratis', 174: 'Garantía 45 Días'},
 'XAUa9B': _ing,
 'p9aKDz': {26: '94%', 44: 'notaron la cara deshinchada al despertarse', 54: '87%', 72: 'redujeron la hinchazón en tobillos y piernas al final del día',
            82: '81%', 100: 'sintieron más energía y menos pesadez después de 3 semanas', 114: Q_STATS, 142: Q_STATS},
 'qLgfww': {},
 'U7qQXf': {20: 'La hinchazón de todos los días no siempre significa que hayas subido de grasa. El calor, las horas parada o sentada y los cambios hormonales pueden hacer que retengas líquido y te sientas pesada.',
            120: 'Liviandad', 166: 'Panza desinflamada'},
 'CUgeRy': {24: 'Tu Camino Hacia la Liviandad',
            72: 'Día 3-7:', 74: 'Primeras Señales', 90: 'Te levantás con la cara menos hinchada', 102: 'Los tobillos empiezan a aflojar',
            110: '93% de clientas', 112: 'notó cambios en la primera semana',
            152: 'Día 8-14:', 154: 'Cambios Visibles', 170: 'La papada se empieza a definir', 182: 'Las piernas se sienten livianas todo el día',
            190: '87% de clientas', 192: 'redujo la hinchazón en tobillos y piernas',
            232: 'Día 15-30:', 234: 'Transformación Real', 250: 'La cara se ve definida y los tobillos vuelven a su tamaño', 262: 'Energía estable todo el día',
            270: '81% de clientas', 272: 'sintió más energía y menos pesadez',
            312: 'Día 30+:', 314: 'Nueva Versión de Vos', 330: 'Piernas livianas y cara definida', 342: 'El drenaje se mantiene activo',
            350: '94% de clientas', 352: 'lo recomendaría a una amiga'},
 'YFLp44': {20: 'Por Qué Miles Eligen Marca2', 24: 'Una rutina de 30 segundos. Ingredientes herbales. Liviandad todos los días.',
            44: 'Va a la Raíz: la Linfa', 48: 'En lugar de comprimir o esconder la hinchazón, las Gotas Marca2 destapan el drenaje para que el líquido salga por donde tiene que salir.',
            72: 'No te deshidrata ni te tiene todo el día en el baño. Tu cuerpo elimina lo que le sobra, sin urgencia.',
            96: 'Cola de caballo, perejil, aloe vera y vitamina B1. Industria argentina, nada raro.',
            116: '20 Gotas en un Vaso de Agua', 120: 'Mañana y noche, 30 segundos. Sin cápsulas gigantes, sin tés de tres tazas, sin turnos de masajes.',
            140: 'Resultados que se Ven en el Espejo', 144: 'Cara deshinchada en la primera semana; tobillos y piernas livianas entre la segunda y la tercera.'},
 'wf8iTp': {16: 'Marca2®', 24: 'Marca2®', 386: 'Marca2®', 44: 'MARCA2', 74: 'Va a la raíz: el drenaje',
            398: '— Sin químicos ni efecto rebote', 404: 'Liviandad gradual con constancia', 406: '— Las clientas notan cambios progresivos',
            414: '— Destapa el flujo natural, sin ir al baño todo el día', 420: 'En gotas y práctico', 422: '— Dos tomas al día, sin preparar tés',
            428: 'Probalo Sin Riesgo Hoy', 444: 'Garantía de 45 días de devolución'},
 'PPfJyN': {18: '45', 24: 'SENTÍ LA LIVIANDAD', 28: 'Prueba Sin Riesgo 45 Días',
            32: 'Probá las Gotas Marca2 durante 45 días. Si no quedás conforme, nos escribís y te devolvemos tu dinero en 24 horas. Sin preguntas, sin letra chica.',
            36: 'Probalo Sin Riesgo Hoy'},
 'XgqwVR': {**{84: 'Valoración 4.7 / 5', 86: '| +858 Reseñas', 92: 'Ellas Sintieron el Cambio. Vos También Podés.'}, **_res},
 'XV4DEG': {},
}

IMG = {'adaptado_tinicalm_1': 'pdp_pack_living32', 'tinicalm_35': 'pdp_pack_wide', 'hf_20260302_172250': 'bg_hojas',
       '20260716_101606': 'ugc_01', '20260716_101638': 'ugc_02', '20260716_103729': 'ugc_03', '20260716_103737': 'ugc_04',
       '20260716_104026': 'ugc_05', '20260716_104133': 'pdp_selfie_stats', '20260716_104316': 'ugc_07', '20260716_104344': 'ugc_08',
       '20260716_104530': 'ugc_09', '20260716_104626': 'ugc_10', '20260716_100749': 'ugc_11',
       '20260716_125100': 'ing_cola_caballo', '20260716_125228': 'ing_perejil', '20260716_125234': 'ing_aloe', '20260716_125237': 'ing_b1',
       '20260716_130018': 'flujo_img', '20260716_131238': 'timeline_sofa',
       '20260716_131956': 'raz_4', '20260716_133234': 'raz_3', '20260716_133411': 'raz_1', '20260716_133512': 'raz_amigas', '20260716_133518': 'raz_lab',
       'MARCA5_1': 'te_png', 'MARCA5_5': 'frasco_ref_sq_png', 'DROP_MEXICO_46': 'pastillas_png', '20260303_005545': 'bg_cmp',
       'MARCA5_2': 'garantia_v2'}

ORDEN = ['XV4DEG', 'main', 'pFewHt', '9CJi63', 'hkDnGF', 'DEDcpX', 'XAUa9B', 'p9aKDz', 'qLgfww', 'U7qQXf', 'CUgeRy', 'YFLp44', 'wf8iTp', 'PPfJyN', 'XgqwVR']

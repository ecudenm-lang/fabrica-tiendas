# -*- coding: utf-8 -*-
"""PDP v3 del AJO para Marca1 World (14-oct-2026) = la plantilla de Marca2 Argentina (product.gotas-ar-v3,
14 bloques calcados de Marca5, `va3-*`) con la narrativa de la PDP viva del ajo japonés (product.tienda-xx).

- Buy box: el `main` de tienda-xx TAL CUAL (título, beneficios, Kaching MX, botón, garantía, FAQ del producto) y su
  barra fija. No se toca: es lo que hoy vende.
- Debajo: los bloques argentinos como `sections/vs3-*.liquid`, con los textos cambiados nodo por nodo a la narrativa
  del ajo (24 meses, S-alil cisteína, la pared de la arteria, junto con tu pastilla, sin olor ni reflujo, semana 3 a
  8, 60 días, +12.400 reseñas), fotos propias de Marca1 y la paleta verde pasada a burdeos.
- Al final: el FAQ de tienda-xx (olor, cuándo, losartán, gastritis, garantía) y las reseñas de Judge.me.
- Cifras: SOLO datos de la bolsa (24 meses, 1,4 mg de SAC, +870 estudios); nada de «X% de clientas».
- No asigna la plantilla a ningún producto. Vista previa: /products/extracto-de-ajo-japones?view=ajo-v3

Uso: python _pdp_ajo_v3.py [--seco]        (--seco = arma y revisa sin subir; deja todo en build/)
     python _pdp_ajo_v3.py --asigna <product_id>
"""
import io, json, os, re, sys, html
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, r'D:\apify\marca2\argentina\scripts')
sys.path.insert(0, r'D:\apify\marca2\chile\scripts')
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import _vs, _ar
from _pdp_clorofila import cambia_nodos, cambia_alts, textos_visibles

PLANTILLA = 'ajo-v3'
AR_TPL = 'templates/product.gotas-ar-v3.json'
VS_TPL = 'templates/product.tienda-xx.json'
OUT = os.path.join(HERE, 'build')
FILES = json.load(io.open(os.path.join(HERE, 'ref', 'files_marca1.json'), encoding='utf-8'))
PROPIAS = json.load(io.open(os.path.join(HERE, '_urls.json'), encoding='utf-8'))

# ---------------------------------------------------------------- textos por bloque (nodo exacto → nuevo)
T = {
 'xv4deg': {  # cinta que corre
  'Reduce la Hinchazón': 'Arterias Limpias',
  'Menos Retención de Líquidos': 'Baja Tu Presión',
  'Sin Efectos Secundarios': 'Sin Olor ni Reflujo',
  'Aprobado por ANMAT': 'Envejecido 24 Meses',
  'Ingredientes Puros': 'Sin Gluten ni OGM',
  'Uso Diario Discreto': 'Una Cápsula al Día',
 },
 'pfewht': {  # banda burdeos con la bolsa
  'Sentí la Liviandad en Tu Cuerpo': 'Destapa Tus Arterias, Baja Tu Presión',
  'Destapa el drenaje natural de líquidos para que te veas menos hinchada y te sientas más liviana durante todo el día.':
   'Ajo envejecido 24 meses al modo japonés: la S-alil cisteína llega a la pared de tus arterias, la sangre vuelve a pasar y tu presión baja. Junto con tu pastilla y sin olor.',
  'Reduce Hinchazón': 'Presión Más Baja',
  'Menos Retención': 'Arterias Limpias',
  'Cara Despejada': 'Más Energía',
  'Piernas Livianas': 'Sin Olor ni Reflujo',
 },
 '9cji63': {},  # carrusel de fotos de clientes
 'hkdngf': {  # testimonios con foto
  'Cambios que se Notan en el Día a Día': 'Lo que Notan Desde las Primeras Semanas',
  '"Yo me levantaba con la cara hinchada aunque hubiera dormido bien. Después de dos semanas con las Gotas Marca2, tengo los ojos más despejados y ya no me veo tan cansada en el espejo."':
   '"Andaba cansado todo el día, con las manos heladas y 150 en el aparato. Ya aguanto la tarde completa en el taller, y no huele ni repite."',
  'Andrea M., 42 años': 'Jorge S., 54 años',
  '"Laburo todo el día parada y a la tarde se me hinchaban los tobillos. Ahora llego a casa con las piernas menos pesadas y ya no me queda la marca de las medias."':
   '"Soy taxista: 10 horas sentado. Tenía los pies fríos hasta en mayo. A las tres semanas los sentí tibios otra vez, y mi esposa dice que volví a ser el de antes."',
  'Rosa G., 54 años': 'Ernesto V., 58 años',
  '"Sentía la panza como un globo y el pantalón me apretaba desde temprano. Con la rutina diaria estoy menos inflamada y la ropa ya no me molesta igual."':
   '"Antes me despertaba a las 4 de la mañana pensando en un infarto. Ahora duermo la noche completa y el aparato marca más parejo."',
  'Sofía R., 63 años': 'Roberto P., 63 años',
  '"Pensé que era otro diurético, pero no me la paso en el baño. Lo que noto es una liviandad que va llegando de a poco, sobre todo en manos, cara y piernas."':
   '"Mi presión bajó de 153 a 139, y anoche marcó 129 por 67. Nunca la podía bajar, ni haciendo ejercicio ni con la pastilla. Muchas gracias al ajo envejecido."',
  'Carlos S., 51 años': 'Patricia L., 62 años',
 },
 'dedcpx': {  # ¿Por qué confiar?
  '¿Por qué confiar en Marca2?': '¿Por qué confiar en Marca1?',
  'Industria': 'Envejecido',
  'Argentina': '24 Meses',
  'Aprobado por': 'Laboratorio',
  'ANMAT': 'Certificado GMP',
  'Sin Diuréticos Químicos': 'Sin Olor ni Reflujo',
  'Sin Efecto Rebote': 'Junto con Tu Pastilla',
  'Garantía 45 Días': 'Garantía 60 Días',
  'Fácil de Incorporar': 'Una Cápsula al Día',
 },
 'xaua9b': {  # carrusel de «ingredientes» → 4 claves del ajo envejecido
  '4 Ingredientes Naturales para': '4 Claves del Ajo Envejecido para',
  'Resultados Visibles': 'Tu Presión',
  'Cola de Caballo': '24 Meses de Envejecido',
  'Saca el líquido retenido que hincha tobillos, piernas y cara.':
   'El tiempo transforma la alicina del ajo crudo, que se deshace en minutos, en un compuesto que tu cuerpo sí absorbe.',
  'El drenante natural más usado del mundo': 'Al modo japonés, impreso en la bolsa',
  'Perejil': 'S-alil Cisteína (SAC)',
  'Rico en antioxidantes y potasio: elimina líquido sin dejarte agotada.':
   'Llega a tu sangre y trabaja sobre la pared de la arteria: 1,4 mg en cada cápsula.',
  'Donde el diurético arrastra, el perejil repone': 'Más de lo que usaron los estudios',
  'Aloe Vera': 'Sin Olor ni Aliento',
  'Depura y calma: desinflama la panza y pone en marcha las vías de limpieza.':
   'El envejecido se lleva el olor fuerte del ajo: no repite y nadie en tu casa se entera.',
  'Depurativo suave de uso diario': 'Tómalo antes de cualquier reunión',
  'Vitamina B1': 'Suave con Tu Estómago',
  'Convierte lo que comés en energía y sostiene la circulación.':
   'Sin reflujo ni acidez, incluso si tienes gastritis. Una cápsula con el desayuno.',
  'Deshinchada y con pilas': 'Junto con tu pastilla, sin cambiar nada',
 },
 'p9akdz': {  # cifras: solo datos de la bolsa
  'Beneficios Comprobados. Respaldados por Resultados.': 'Datos que Puedes Comprobar en la Bolsa.',
  '94%': '24', 'notaron la cara deshinchada al despertarse': 'meses de envejecido, impresos en el frente de la bolsa',
  '87%': '1,4 mg', 'redujeron la hinchazón en tobillos y piernas al final del día':
   'de S-alil cisteína (SAC) en cada cápsula, más de lo que usaron los estudios',
  '81%': '+870', 'sintieron más energía y menos pesadez después de 3 semanas':
   'estudios clínicos sobre el ajo envejecido, la presión y las arterias',
  '"Después de dos semanas, me levantaba con la cara menos hinchada y sentía las piernas más livianas al terminar el día."':
   '"Ya es la segunda vez que lo pido. Sí noté la diferencia en mis presiones antes y después de tomar Marca1."',
  'Alejandra G., 42 años': 'Jorge H., 60 años',
  'Rosa G., 49 años': 'Jorge H., 60 años',
 },
 'qlgfww': {},  # línea divisoria
 'u7qqxf': {  # el problema
  'Cuando el Flujo se Vuelve Lento, Tu Cuerpo lo Siente': 'No Es la Edad: Son Tus Arterias',
  'La hinchazón de todos los días no siempre significa que hayas subido de grasa. El calor, las horas parada o sentada y los cambios hormonales pueden hacer que retengas líquido y te sientas pesada.':
   'Con los años se te junta placa de colesterol y calcio en la pared de las arterias, y la pared se pone dura. La sangre pasa apretada y llega menos: por eso andas cansado, con las manos frías, ya no eres el de antes, y la presión no baja aunque tomes tu pastilla.',
  'Cara hinchada': 'Arteria tapada', 'Cara despejada': 'Arteria limpia',
  'Retención': 'Presión que sube', 'Liviandad': 'Presión que baja',
  'Panza inflamada': 'Cansado en la tarde', 'Panza desinflamada': 'Energía todo el día',
  'Pesadez': 'Manos y pies fríos', 'Más energía': 'Manos tibias otra vez',
 },
 'cugery': {  # línea de tiempo (la de la PDP viva: semana 1, 2-3, 4-6, mes 3+)
  'Tu Camino Hacia la Liviandad': 'Así Baja Tu Presión, Semana a Semana',
  'Progreso real y gradual, no soluciones mágicas.': 'Lo que notas en tu cuerpo y en el tensiómetro.',
  'Día 3-7:': 'Semana 1-2:',
  'Te levantás con la cara menos hinchada': 'La SAC empieza a circular en tu sangre',
  'Los tobillos empiezan a aflojar': 'Vuelve la energía: ya no te tumbas en la sobremesa',
  '93% de clientas': 'Lo primero',
  'notó cambios en la primera semana': 'lo notas en tu cuerpo, no en el número',
  'Día 8-14:': 'Semana 3-4:',
  'Cambios Visibles': 'Primeras Mediciones',
  'La papada se empieza a definir': 'Tu presión empieza a bajar en las lecturas de casa',
  'Las piernas se sienten livianas todo el día': 'Manos y pies tibios otra vez',
  '87% de clientas': 'Mídete',
  'redujo la hinchazón en tobillos y piernas': 'el número de arriba ya no es el del día 1',
  'Día 15-30:': 'Semana 5-8:',
  'La cara se ve definida y los tobillos vuelven a su tamaño': 'Tu presión baja en el tensiómetro',
  'Energía estable todo el día': 'Subes la escalera de corrido',
  '81% de clientas': 'Tu esposa',
  'sintió más energía y menos pesadez': 'nota la diferencia, también en la intimidad',
  'Día 30+:': 'Mes 3+:',
  'Nueva Versión de Vos': 'El de Antes',
  'Piernas livianas y cara definida': 'Energía, circulación y ganas como a los 40',
  'El drenaje se mantiene activo': 'La SAC se mantiene estable en tu sangre',
  '94% de clientas': 'En tu consulta',
  'lo recomendaría a una amiga': 'tu presión ya no es la de antes',
 },
 'yflp44': {  # 5 razones
  'Por Qué Miles Eligen Marca2': 'Por Qué Miles Eligen Marca1',
  'Una rutina de 30 segundos. Ingredientes herbales. Liviandad todos los días.':
   'Una cápsula al día. Ajo envejecido 24 meses. Arterias limpias y presión abajo.',
  'Va a la Raíz: la Linfa': 'Trabaja Donde Tu Pastilla No Llega',
  'En lugar de comprimir o esconder la hinchazón, las Gotas Marca2 destapan el drenaje para que el líquido salga por donde tiene que salir.':
   'Tu pastilla baja el número un rato. La SAC trabaja en la pared de la arteria, donde se te juntó la placa durante años. Son dos trabajos que se suman.',
  'No es una Pastilla de Agua Agresiva': 'No Huele, No Repite',
  'No te deshidrata ni te tiene todo el día en el baño. Tu cuerpo elimina lo que le sobra, sin urgencia.':
   'Los 24 meses de envejecido se llevan el olor fuerte del ajo crudo. Sin aliento, sin eructos y sin que nadie en tu casa se entere.',
  'Fórmula Herbal y Suave': 'Suave con Tu Estómago',
  'Cola de caballo, perejil, aloe vera y vitamina B1. Industria argentina, nada raro.':
   'Sin reflujo ni acidez, incluso con gastritis. Sin gluten, lácteos, soya ni OGM, hecho en laboratorio certificado GMP.',
  '20 Gotas en un Vaso de Agua': 'Una Cápsula con el Desayuno',
  'Mañana y noche, 30 segundos. Sin cápsulas gigantes, sin tés de tres tazas, sin turnos de masajes.':
   'Una cápsula blanda al día, junto con tu pastilla. Sin cambiar tu receta ni tu rutina.',
  'Resultados que se Ven en el Espejo': 'Resultados que Mides en Casa',
  'Cara deshinchada en la primera semana; tobillos y piernas livianas entre la segunda y la tercera.':
   'Más energía desde las primeras semanas; tu presión baja en el tensiómetro entre la semana 3 y la 8.',
 },
 'wf8itp': {  # comparativa
  'Marca2®': 'Marca1®',
  'MARCA2': 'MARCA1',
  'Ingredientes Naturales': 'Envejecido 24 meses',
  'Va a la raíz: el drenaje': 'Llega a tu sangre (SAC)',
  'No te deshidrata': 'Sin olor ni reflujo',
  'Uso diario discreto': 'Junto con tu pastilla',
  'Fácil de Usar': 'Una cápsula al día',
  'Resultados que se mantienen': 'Garantía de 60 días',
  'Diuréticos y': 'Ajo Común',
  'Pastillas de Agua': 'en Cápsulas',
  'Tés e': 'Ajo Crudo y',
  'Infusiones Detox': 'Remedios Caseros',
  'Ingredientes 100% Naturales': 'Ajo Envejecido 24 Meses',
  '— Sin químicos ni efecto rebote': '— La SAC sí llega a tu sangre',
  'Liviandad gradual con constancia': 'Resultados entre la semana 3 y la 8',
  '— Las clientas notan cambios progresivos': '— Los mides con tu tensiómetro',
  '— Destapa el flujo natural, sin ir al baño todo el día': '— No repite y no irrita el estómago',
  'En gotas y práctico': 'Una cápsula al día',
  '— Dos tomas al día, sin preparar tés': '— Con el desayuno, junto con tu pastilla',
  'Probalo Sin Riesgo Hoy': 'Pruébalo Sin Riesgo Hoy',
  'Garantía de 45 días de devolución': 'Garantía de 60 días de devolución',
 },
 'ppfjyn': {  # garantía
  '45': '60',
  'SENTÍ LA LIVIANDAD': 'MIDE LA DIFERENCIA',
  'Prueba Sin Riesgo 45 Días': 'Prueba Sin Riesgo 60 Días',
  'Probá las Gotas Marca2 durante 45 días. Si no quedás conforme, nos escribís y te devolvemos tu dinero en 24 horas. Sin preguntas, sin letra chica.':
   'Toma Marca1 durante 60 días. Si tus números no mejoran o no quedas conforme, nos escribes a correo@ejemplo.com y te devolvemos el 100% de tu dinero. Sin preguntas, sin letra chica.',
  'Probalo Sin Riesgo Hoy': 'Pruébalo Sin Riesgo Hoy',
 },
 'xgqwvr': {  # reseñas
  'Valoración 4.7 / 5': 'Valoración 4.8 / 5',
  '| +858 Reseñas': '| +12.400 Reseñas',
  'Ellas Sintieron el Cambio. Vos También Podés.': 'Miles de Hombres Mexicanos Ya lo Notaron.',
  '"Ya no me levanto con la cara hinchada"': '"Mi médico me preguntó qué había cambiado"',
  'Yo pensaba que era por mi peso. Me maté con dietas y la cara seguía redonda. Con las gotas en dos semanas se me definió la cara. Era líquido estancado, no grasa.':
   'Tenía mis dudas con otro suplemento de ajo más. Llevo cuatro meses tomándolo junto a mi tratamiento y voy a mis controles con otra tranquilidad.',
  'Gabriela M., 44 años · Testimonio verificado': 'Jacobo M., 61 años · Testimonio verificado',
  'Cara Deshinchada': 'Presión Estable', 'Mandíbula Definida': 'Junto a su Tratamiento',
  '"Los tobillos ya no me terminan el doble"': '"Este no me da acidez"',
  'Laburo parada 10 horas y antes llegaba con los tobillos el doble y los zapatos apretados. Ahora siento las piernas livianas cuando termino el turno.':
   'Tengo gastritis hace 15 años y este no me da acidez. Es el primer ajo que aguanto sin molestias.',
  'Carolina T., 39 años · Testimonio verificado': 'Marta R., 58 años · Testimonio verificado',
  'Tobillos Livianos': 'Sin Acidez', 'Menos Pesadez': 'Suave con el Estómago',
  '"El pantalón ya no me aprieta igual"': '"Mi esposo volvió a ser el de antes"',
  'Yo decía que había engordado, pero en realidad estaba inflamada todo el día. Tomando las gotas todos los días la panza se desinfló y la ropa me queda mejor.':
   'Se dormía en la sobremesa y andaba con los pies fríos. Lleva 7 semanas con una diaria: ya no se duerme, marcó 128/80 y, entre nos, volvió a ser el de antes.',
  'Karina R., 38 años · Testimonio verificado': 'Leticia R., 58 años · Testimonio verificado',
  'Panza Desinflamada': 'Más Energía',
  '"No es como un diurético fuerte"': '"Ya compré y no tiene olor"',
  'Me daba miedo pasarme el día en el baño. Con las Gotas Marca2 nada que ver: la liviandad fue apareciendo de a poco, sobre todo en manos y piernas.':
   'Me daba pena el olor del ajo en el trabajo. Con Marca1 nada que ver: no huele, no repite y nadie se da cuenta de que lo tomo.',
  'Patricia S., 55 años · Testimonio verificado': 'Arturo D., 55 años · Testimonio verificado',
  'Rutina Suave': 'Sin Olor',
  '"Los zapatos me vuelven a entrar cómodos"': '"Duermo la noche completa"',
  'Con el calor se me hinchaban muchísimo los pies. Después de varias semanas tomándolas todos los días, los zapatos ya no me aprietan a la tarde.':
   'Antes me despertaba a las 4 de la mañana pensando en infartos. Ya duermo la noche completa y mi presión anda más pareja.',
  'Mabel A., 46 años · Testimonio verificado': 'Roberto P., 64 años · Testimonio verificado',
  'Pies Menos Hinchados': 'Duerme Tranquilo', 'Más Comodidad': 'Menos Ansiedad',
  '"Me siento liviana otra vez"': '"Bajé de 152/94 a 127/81"',
  'Con la menopausia sentía que mi cuerpo retenía todo. Con esta rutina recuperé una liviandad que ya extrañaba.':
   'A mi papá se lo llevó un infarto a los 61. Desde agosto me tomo una con el desayuno: bajé de 152/94 a 127/81 y subo al segundo piso sin pararme.',
  'Claudia G., 52 años · Testimonio verificado': 'Raúl S., 60 años · Testimonio verificado',
  'Equilibrio Diario': 'Presión Abajo', 'Sensación de Liviandad': 'Sube Escaleras',
 },
}

ALTS = {
 'pfewht': {'Marca2 Gotas de Apoyo Linfático': 'Marca1 Extracto de Ajo Envejecido 24 meses'},
 'hkdngf': {'Review Alejandra': 'Reseña de Jorge', 'Review Rosa': 'Reseña de Ernesto',
            'Review Carla': 'Reseña de Roberto', 'Review Carlos': 'Reseña de Patricia'},
 'dedcpx': {'Marca2': 'Marca1'},
 'xaua9b': {'Cola de Caballo': 'Ajo envejecido 24 meses', 'Perejil': 'S-alil cisteína en la pared arterial',
            'Aloe Vera': 'Sin olor ni aliento', 'Vitamina B1': 'Suave con el estómago'},
 'p9akdz': {'María G., 49 años': 'Jorge H., 60 años'},
 'u7qqxf': {'Cuerpo Hinchado vs Cuerpo Ligero': 'Arteria tapada vs arteria limpia'},
 'cugery': {'Marca2': 'Pareja en el sofá con la bolsa de Marca1'},
 'yflp44': {'mejora el sistema linfático': 'Junto con tu pastilla', 'Equilibrio Natural': 'Sin olor',
            'Fórmula Natural': 'Suave con el estómago', 'Ingredientes Verificados': 'Una cápsula al día',
            'Resultados Reales': 'Tensiómetro marcando 126/81'},
 'wf8itp': {'Marca2': 'Marca1', 'Diuréticos y pastillas de agua': 'Ajo común en cápsulas',
            'Tés e infusiones detox': 'Ajo crudo y remedios caseros'},
 'ppfjyn': {'Marca2 45 días garantía': 'Marca1 60 días de garantía'},
}

# ---------------------------------------------------------------- fotos: por bloque, nombre AR → archivo de Marca1 (ancho)
P = 'propia:'  # imágenes subidas por _sube_imgs.py (_urls.json)
FOTOS = {
 # 14-oct: pouch SIEMPRE el de inglés («Odorless Aged Garlic Extract»); las RESENA_* (pouch en español) salen.
 # vt-pdp3-* = fotos generadas con nano-banana-2-1 (_spec.py / _gen.py)
 'pfewht': {'bg-hojas': (P + 'vt-pdp3-bg-hojas', 1600), 'pdp-pack-wide': (P + 'vt-pdp3-hero-corazon-desk', 2400),
            'pdp-pack-living32': (P + 'vt-pdp3-hero-corazon', 1200)},
 '9cji63': {'ugc-05': (P + 'vt-pdp3-cliente-1', 600), 'ugc-07': ('vt-lp-dudas-rev1.jpg', 600),
            'ugc-02': (P + 'vt-pdp3-cliente-2', 600), 'ugc-01': ('vt-lp-dudas-rev3.jpg', 600),
            'pdp-selfie-stats': (P + 'vt-pdp3-cliente-3', 600), 'ugc-04': ('vt-lp-dudas-rev4.jpg', 600),
            'ugc-08': (P + 'vt-pdp3-cliente-4', 600), 'ugc-03': ('vt-lp-dudas-rev5.jpg', 600),
            'ugc-10': ('RESENA_4.webp', 600), 'ugc-09': ('vt-lp-dudas-rev6.jpg', 600)},
 'hkdngf': {'ugc-11': (P + 'vt-pdp3-testi-jorge', 700), 'ugc-09': (P + 'vt-pdp3-testi-ernesto', 700),
            'ugc-04': (P + 'vt-pdp3-testi-roberto', 700), 'ugc-01': (P + 'vt-pdp3-testi-patricia', 700)},
 'dedcpx': {'bg-hojas': (P + 'vt-pdp3-bg-hojas', 1600), 'logo-verde-png': ('marca1-logo-negro.png', 800)},
 'xaua9b': {'ing-cola-caballo': ('marca1-ajo-dia1-dia720.webp', 700), 'ing-perejil': (P + 'vt-pdp3-clave-sac', 700),
            'ing-aloe': ('vt-lp-dudas-olor.jpg', 700), 'ing-b1': (P + 'vt-pdp3-clave-estomago', 700)},
 'p9akdz': {'pdp-selfie-stats': ('vt-lp-dudas-rev2.jpg', 700)},
 'u7qqxf': {'flujo-img': (P + 'vt-pdp3-problema-tapada', 1000)},
 'cugery': {'bg-hojas': (P + 'vt-pdp3-bg-hojas', 1600), 'timeline-sofa': (P + 'vt-pdp3-timeline-pareja', 1200)},
 'yflp44': {'raz-1': ('vt-lp-dudas-pastilla.jpg', 900), 'raz-lab': (P + 'vt-pdp3-razon-olor', 900),
            'raz-3': (P + 'vt-pdp3-razon-estomago', 900), 'raz-4': (P + 'vt-pdp3-razon-capsula', 900),
            'raz-amigas': (P + 'vt-pdp3-razon-tensiometro', 900)},
 'wf8itp': {'bg-hojas': (P + 'vt-pdp3-bg-hojas', 1600), 'bg-cmp': (P + 'vt-pdp3-bg-cmp', 1000),
            'frasco-ref-sq-png': (P + 'vt-pdp3-envase-en', 700), 'pastillas-png': (P + 'vt-pdp3-capsulas-comunes', 700),
            'te-png': (P + 'vt-pdp3-ajo-crudo', 700)},
 'ppfjyn': {'garantia-v2': (P + 'vt-pdp3-garantia', 900)},
}
RX_AR = re.compile(r'https://ejemplo.com\.shopify\.com/s/files/1/0818/4446/9978/files/marca2-ar-([a-z0-9-]+?)'
                   r'(?:_[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})?\.(?:jpg|png)(?:\?v=\d+)?')

# ---------------------------------------------------------------- paleta: verde Marca2 → burdeos Marca1
COLORES = [
 ('#199b62', '#8b2c30'), ('#5fffb9', '#f2c46d'), ('%235fffb9', '%23f2c46d'), ('#f2fffa', '#fdf4f1'),
 ('#085431', '#5e1d21'), ('#00b67a', '#8b2c30'), ('#003d25', '#3d1214'), ('#153f2f', '#4a1619'),
 ('#f1f5f0', '#f8f1ef'), ('#002a21', '#2a0d0f'), ('#00552f', '#5e1d21'), ('#00855a', '#a33a3f'),
]
RGBA = [((21, 63, 47), (74, 22, 25)), ((25, 155, 98), (139, 44, 48)), ((95, 255, 185), (242, 196, 109)),
        ((234, 255, 253), (255, 240, 235)), ((16, 36, 28), (36, 16, 17)),
        ((0, 147, 112), (139, 44, 48)), ((0, 182, 122), (139, 44, 48)), ((0, 61, 37), (61, 18, 20))]

# lo que no puede quedar en ningún texto visible (palabra entera por delante; por detrás abierta)
PROHIBIDO = ['cuaderno', 'Cuaderno', 'Marca2', 'MARCA2', 'Argentin', 'argentin', 'linf', 'Linf', 'drenaje', 'Drenaje', 'gota', 'Gota',
             'hinchad', 'Hinchad', 'hinchaz', 'Hinchaz', 'tobillo', 'Tobillo', 'ANMAT', 'diurétic', 'Diurétic',
             'Cola de Caballo', 'Perejil', 'Aloe', 'B1', 'papada', 'panza', 'Panza', 'clientas', 'Probá', 'Probalo',
             'Sentí', 'podés', 'Podés', 'Vos', 'vos', 'comés', 'quedás', 'escribís', 'Laburo', 'levantás', 'Ellas',
             'menopausia', '45 días', '45 Días', '+858', '4.7', 'liviana', 'Liviandad', 'liviandad']


def url_vs(dest, ancho):
    if dest.startswith(P):
        u = PROPIAS[dest[len(P):]]
    else:
        u = FILES[dest]['url']
    return u + ('&' if '?' in u else '?') + 'width=%d' % ancho


def cambia_fotos(sid, s):
    mapa = FOTOS.get(sid, {})
    usados = set()

    def rep(m):
        if m.group(1) not in mapa:
            raise SystemExit('%s: foto AR sin reemplazo: %s' % (sid, m.group(1)))
        usados.add(m.group(1))
        return url_vs(*mapa[m.group(1)])
    s = RX_AR.sub(rep, s.replace('&amp;', '&'))
    sobran = set(mapa) - usados
    if sobran:
        raise SystemExit('%s: fotos del mapa que no aparecen: %s' % (sid, sobran))
    return s


def cambia_colores(s):
    for a, b in COLORES:
        s = re.sub(re.escape(a), b, s, flags=re.I)
    for (r, g, b_), (r2, g2, b2) in RGBA:
        s = re.sub(r'rgba?\(\s*%d\s*,\s*%d\s*,\s*%d\s*([,)])' % (r, g, b_), lambda m: 'rgba(%d, %d, %d%s' % (r2, g2, b2, m.group(1))
                   if m.group(1) == ',' else 'rgb(%d, %d, %d)' % (r2, g2, b2), s)
    return s


# Íconos de los 4 bullets de «Siente tu presión» (pfewht), en el orden de las baldosas:
# tensiómetro bajando · arteria que se expande con flujo · corazón con pulso · olor tachado
_IC = '<svg xmlns="https://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#f2c46d" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">%s</svg>'
ICONOS_PFEWHT = [
    _IC % '<path d="M2.5 14a9.5 9.5 0 0 1 19 0"/><path d="M5.3 8.6l1.2 1M12 4.5v1.6M18.7 8.6l-1.2 1"/><path d="M12 14L7.6 10.6"/><circle cx="12" cy="14" r="1.4" fill="#f2c46d"/><path d="M12 17.5v4.5M9.6 19.8 12 22.2l2.4-2.4"/>',
    _IC % '<path d="M2 8.5c4 0 6-1.8 10-1.8s6 1.8 10 1.8"/><path d="M2 15.5c4 0 6 1.8 10 1.8s6-1.8 10-1.8"/><path d="M6.5 12h10M14.2 9.8l2.3 2.2-2.3 2.2"/><path d="M12 4.2V1.5M10.4 3 12 1.4 13.6 3"/><path d="M12 19.8v2.7M10.4 21 12 22.6 13.6 21"/>',
    _IC % '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/><path d="M3.22 12H9.5l.5-1 2 4.5 2-7 1.5 3.5h5.27"/>',
    _IC % '<circle cx="12" cy="12" r="10"/><path d="M8.5 17c-1.3-1.3 1.3-2.7 0-4s1.3-2.7 0-4"/><path d="M12 17.5c-1.3-1.3 1.3-2.7 0-4s1.3-2.7 0-4-.2-1.6 0-2"/><path d="M15.5 17c-1.3-1.3 1.3-2.7 0-4s1.3-2.7 0-4"/><path d="M4.9 4.9l14.2 14.2"/>',
]


def cambia_iconos(s, iconos):
    viejos = re.findall(r'<svg\b[^>]*>.*?</svg>', s, flags=re.S)
    assert len(viejos) == len(iconos), 'pfewht: esperaba %d íconos, hay %d' % (len(iconos), len(viejos))
    for v, n in zip(viejos, iconos):
        s = s.replace(v, n, 1)
    return s


def revisa(nombre, textos):
    malos = []
    for t in textos:
        for p in PROHIBIDO:
            if re.search(r'(?<!\w)' + re.escape(p), t):
                malos.append((p, t[:80]))
    if malos:
        raise SystemExit('%s: quedan restos %r' % (nombre, malos[:8]))


def json_tpl(txt):
    return json.loads(txt[txt.index('{'):])


# ---------------------------------------------------------------- buy box y FAQ de tienda-xx SIN compliance (pedido del usuario
# 14-oct: copy agresivo, beneficio directo). Solo se cambia la copia que va en ajo-v3; la plantilla viva no se toca.
SIN_COMPLIANCE = {
 ('main', 'custom_text_VEHNzL', 'description'): [
  (', para cuidar tus arterias todos los días.', ' que destapa tus arterias y baja tu presión.')],
 ('main', 'benefits_grid_U6wiqL', 'benefit_2_text'): [('Favorece la función arterial', 'Arterias limpias')],
 ('main', 'benefits_grid_U6wiqL', 'benefit_3_text'): [('Apoya la flexibilidad de la pared arterial', 'Baja tu presión arterial')],
 ('main', 'benefits_grid_U6wiqL', 'benefit_4_text'): [('Regula niveles de colesterol', 'Baja tu colesterol')],
 ('main', 'product_faq_33MMg3', 'answer_1'): [
  ('formulados para ayudar a mantener tu presión y tu colesterol en niveles saludables — trabajando en conjunto con la medicación que tu médico te indicó.',
   'que destapan tus arterias y bajan tu presión y tu colesterol, junto con tu pastilla.')],
 ('main', 'product_faq_33MMg3', 'answer_3'): [
  ('diseñado para ayudar a mantener tu presión arterial y la flexibilidad de tus arterias en rangos saludables — complementando el tratamiento que tu médico te indicó.',
   'que destapa tus arterias y baja tu presión, junto con tu pastilla.')],
 ('main', 'product_faq_33MMg3', 'answer_4'): [
  ('<p><br/>“Este producto no es un medicamento. No reemplaza tratamientos médicos ni diagnósticos profesionales.”</p>', '')],
 ('main', 'product_faq_33MMg3', 'answer_5'): [
  ('para que puedas experimentar los beneficios de nuestro Extracto de Ajo con total tranquilidad y confianza.',
   'para que midas tú mismo cómo baja tu presión.'),
  ('Si después de probarlo sientes que no cumplió con tus expectativas,', 'Si tus números no bajan,'),
  ('Tu satisfacción es nuestra prioridad.', 'El riesgo es nuestro, no tuyo.')],
 ('faq_accordion_jH7tny', 'faq_eiGkjr', 'answer'): [
  ('Los tiempos varían según tu edad, tu tiempo con hipertensión y tu medicación. La mayoría reporta cambios entre las <strong>semanas 3 y 8</strong>. Por eso damos 60 días de garantía: es tiempo suficiente para que tu cuerpo responda.',
   'Las primeras dos semanas vuelve la energía y duermes mejor. <strong>Entre la semana 3 y la 8, tu presión baja en el tensiómetro.</strong> Por eso la garantía es de 60 días: es el tiempo justo para que lo veas tú mismo.')],
 ('faq_accordion_jH7tny', 'faq_fzqfbV', 'answer'): [
  ('Sí, muchos clientes lo usan junto a su tratamiento. Consulta con tu médico antes de combinarlo. <strong>Si toma anticoagulantes </strong>(warfarina, aspirina en dosis alta), consulta con tu cardiólogo antes. Es buena práctica con cualquier suplemento.',
   'Sí. Marca1 se toma <strong>junto con tu pastilla</strong>, una cápsula con el desayuno: tu pastilla baja el número un rato y la SAC trabaja en la pared de la arteria, donde se juntó la placa. Son dos trabajos que se suman. Solo si tomas anticoagulantes (warfarina), avísale a tu cardiólogo.')],
 ('faq_accordion_jH7tny', 'faq_VYtdGH', 'answer'): [
  ('Si quiere ir con máxima seguridad los primeros días,<strong>t ómelo con comida</strong>.', 'Y si quieres, <strong>tómalo con el desayuno</strong>.')],
 ('faq_accordion_jH7tny', 'faq_EzCMTq', 'answer'): [
  ('Puede tomarlo con o sin alimentos. No necesita cambiar nada de su rutina actual, solo sumar la cápsula.',
   'Con o sin comida, junto con tu pastilla. No cambias nada de tu rutina: solo sumas la cápsula.')],
 ('faq_accordion_jH7tny', 'faq_3YkLT8', 'answer'): [
  ('porque tu cuerpo es único y queremos que lo pruebes sin presión.',
   'porque sabemos que funciona: si tus números no bajan, te devolvemos tu dinero.')],
}
# frases blandas que no pueden quedar en el buy box ni en el FAQ de ajo-v3
BLANDO = ['ayudar a mantener', 'niveles saludables', 'rangos saludables', 'Favorece', 'Apoya la', 'Regula niveles',
          'no es un medicamento', 'No reemplaza', 'Consulta con tu médico', 'tiempos varían', 'que tu médico te indicó',
          'Rango Saludable', 'soluciones mágicas']


def sin_compliance(nuevo):
    import copy
    for (sec, blk, campo), cambios in SIN_COMPLIANCE.items():
        if sec == 'main':   # 24-oct (usuario): el buy box vuelve a ser el de tienda-xx TAL CUAL; lo de abajo sigue sin compliance
            continue
        nuevo['sections'][sec] = s = copy.deepcopy(nuevo['sections'][sec]) if not nuevo['sections'][sec].get('_copia') else nuevo['sections'][sec]
        s['_copia'] = True
        v = s['blocks'][blk]['settings'][campo]
        for a, b in cambios:
            if a not in v:
                raise SystemExit('sin_compliance: no encontré en %s/%s/%s: %r' % (sec, blk, campo, a[:60]))
            v = v.replace(a, b)
        s['blocks'][blk]['settings'][campo] = v
    for sid, s in nuevo['sections'].items():
        s.pop('_copia', None)
        if sid == 'main':
            continue
        textos = [x for b in s.get('blocks', {}).values() if not b.get('disabled')
                  for x in b.get('settings', {}).values() if isinstance(x, str)]
        for t in textos:
            for p in BLANDO:
                if p in t:
                    raise SystemExit('queda copy blando: %r en %r' % (p, t[:80]))


def plantilla(ar_tpl, vs_tpl):
    nuevo = {'sections': {}, 'order': []}
    vs = vs_tpl['sections']
    # barra fija y buy box de la PDP viva del ajo, tal cual
    for sid in ('sticky_add_to_cart_t3Rgf9', 'main'):
        nuevo['sections'][sid] = vs[sid]
    nuevo['order'] += ['sticky_add_to_cart_t3Rgf9']
    for sid in ar_tpl['order']:
        ty = ar_tpl['sections'][sid]['type']
        if sid == 'main':
            nuevo['order'].append('main')
        elif ty.startswith('va3-') and ty != 'va3-sticky-packs':
            nid = 'vs3_' + ty[4:]
            nuevo['sections'][nid] = {'type': 'vs3-' + ty[4:], 'settings': {}}
            nuevo['order'].append(nid)
    # FAQ del ajo y reseñas de Judge.me al final
    for sid in ('faq_accordion_jH7tny', '1780342282c006ad6d'):
        nuevo['sections'][sid] = vs[sid]
        nuevo['order'].append(sid)
    sin_compliance(nuevo)
    return nuevo


def main():
    if '--asigna' in sys.argv:
        pid = sys.argv[sys.argv.index('--asigna') + 1]
        shop, tok = _vs.token()
        r = _vs.rest(shop, tok, 'products/%s.json' % pid, {'product': {'id': int(pid), 'template_suffix': PLANTILLA}}, 'PUT')
        print('asignada', r['product']['handle'], r['product']['template_suffix'])
        return
    seco = '--seco' in sys.argv
    os.makedirs(OUT, exist_ok=True)
    ashop, atok = _ar.token()
    shop, tok = _vs.token()
    ar_tpl = json_tpl(_ar.asset(ashop, atok, AR_TPL))
    vs_tpl = json_tpl(_vs.asset(shop, tok, VS_TPL))
    archivos = {}
    for sid, mapa in T.items():
        v = _ar.asset(ashop, atok, 'sections/va3-%s.liquid' % sid) or ''
        v = cambia_nodos(v, mapa, sid) if mapa else v
        v = cambia_alts(v, ALTS.get(sid, {}), sid)
        v = cambia_fotos(sid, v)
        v = cambia_colores(v)
        if sid == 'pfewht':
            v = cambia_iconos(v, ICONOS_PFEWHT)
        if sid == 'u7qqxf':  # «antes» en gris, «después» en burdeos (rojo y burdeos no se distinguen)
            v = re.sub(r'(\.symptom_icon\.red\{\s*background:\s*)#B91414', r'\g<1>#9a9a9a', v)
            assert '#9a9a9a' in v, 'u7qqxf: no encontré el ícono rojo'
        v = v.replace('"name":"VA3 ', '"name":"VS3 ')
        revisa(sid, textos_visibles(v))
        if 'marca2-ar-' in v or '0818/4446/9978' in v:
            raise SystemExit('%s: queda un enlace a la tienda AR' % sid)
        archivos['sections/vs3-%s.liquid' % sid] = v
    tpl = plantilla(ar_tpl, vs_tpl)
    faltan = [s['type'] for s in tpl['sections'].values() if s['type'].startswith('vs3-')
              and 'sections/%s.liquid' % s['type'] not in archivos]
    if faltan:
        raise SystemExit('secciones sin archivo: %s' % faltan)
    archivos['templates/product.%s.json' % PLANTILLA] = json.dumps(tpl, ensure_ascii=False, indent=2)
    for k, v in archivos.items():
        io.open(os.path.join(OUT, k.replace('/', '__')), 'w', encoding='utf-8').write(v)
    print('armados %d archivos en %s · orden: %s' % (len(archivos), OUT, ' > '.join(tpl['order'])))
    if seco:
        return
    for k, v in archivos.items():  # secciones antes que la plantilla
        _vs.asset(shop, tok, k, v)
        print('subida', k, flush=True)
    print('vista previa: https://ejemplo.com' % PLANTILLA)


if __name__ == '__main__':
    main()

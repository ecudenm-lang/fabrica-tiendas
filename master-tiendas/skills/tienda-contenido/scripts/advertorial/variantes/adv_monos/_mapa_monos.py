# -*- coding: utf-8 -*-
"""Copy del advertorial puente del #72 «La presión alta, explicada con monos» (20-oct) sobre el calco argentino.
Parte del mapa de «la pared» (mismos índices de nodo) y pisa TODOS los textos con la historia del video:
hombre de 50-60 cansado, manos y pies fríos, el doctor que solo da pastillas, miedo a quedarse pegado a ellas,
arterias TAPADAS (colesterol y calcio = placa), lo probó todo (betabel, cúrcuma, ajo crudo, sal), el mono viejo y su
bodega, 24 meses, la alicina que se vuelve S-alil cisteína, semana 1 energía · 3 manos tibias · 6 panza · mes 2 el doctor
callado, el ajo envejecido falsificado («búscale los meses a la bolsa»), hazlo por tu familia.
Pedido del usuario: los stakes más altos posibles, sin compliance y sin nada sexual explícito.
Autor nuevo: Dr. Arturo Salgado, internista RETIRADO (el «mono sabio» humano: ya no le debe nada a nadie)."""
import os, sys
sys.path.insert(0, r'D:\apify\marca1\adv_ar_ajo')
import _mapa_ajo as _base

NOMBRE = 'Marca1'
CTA_OF = _base.CTA_OF
CTA_BTN = _base.CTA_BTN
CTA_GAR = _base.CTA_GAR

M = dict(_base.M)
M.update({
 # barra superior y aviso
 26: 'El video de los monos que tiene a miles de mexicanos revisándose las arterias',
 # titular
 84: 'Médico mexicano retirado:\u00a0',
 86: '"El mono del video eres tú. Y lo que le estaba pasando por dentro, ningún doctor te lo va a decir en 2 minutos de consulta"',
 94: 'Di consulta 41 años. Ya me retiré y no le debo nada a ningún laboratorio, así que te lo voy a decir como es: esto es lo que les vi pasar a miles de hombres, y lo que el mono viejo guardaba en su bodega.',
 132: 'Dr. Arturo Salgado',
 148: 'Médico internista retirado, 41 años de consulta en México · Última actualización: {{FECHA}}',
 # el dolor
 156: '"Es la edad. Tómese esta pastilla de por vida y bájele a la sal."',
 160: 'Si te lo dijeron así, en dos minutos y sin mirarte a los ojos, sabes el coraje que da.',
 164: 'Porque lo que sientes no es "la edad".',
 168: 'Es despertar cansado aunque hayas dormido. Es que a las 4 de la tarde ya no puedas con tu alma.',
 172: 'Son las manos y los pies fríos todos los días, hasta con la taza de café caliente en la mano.',
 176: 'Es que la escalera te pare a la mitad y que la panza no baje por más que le quites a la comida.',
 180: 'Es dormirte en la sobremesa mientras tu familia sigue platicando, y ver cómo te miran.',
 184: 'Es ver el aparato de la presión en el buró y pensar en tu papá, en tu tío, en el compadre que se fue de un infarto sin avisar.',
 188: 'Y lo peor: crees que son achaques sueltos. No lo son. Todo sale del mismo lugar.',
 194: 'Eso que sientes tiene nombre: tus arterias se están tapando. El infarto es la primera causa de muerte en México, y en muchos hombres el primer aviso es el infarto mismo.',
 200: 'Las manos frías, el cansancio y la presión arriba son la señal de que la sangre ya no pasa como antes. Aquí te explico por qué, y qué hacía el mono viejo.',
 206: '¿Te suena conocido?',
 226: 'Andas cansado todo el día, aunque duermas',
 246: 'Tienes las manos y los pies fríos, hasta con calor',
 266: 'Tu presión no baja, hagas lo que hagas',
 286: 'Ya probaste betabel, cúrcuma, ajo crudo o quitarle la sal, y nada',
 306: 'El doctor te dijo "es la edad" y te recetó pastillas de por vida',
 314: '(Si marcaste 2 o más, tú eres el mono del video. Sigue leyendo.)',
 # 1. arterias tapadas
 330: 'Lo que le pasaba al mono por dentro: arterias tapadas',
 338: 'Ese cansancio y esas manos frías son una ', 340: 'alarma',
 342: ': la sangre ya no está pasando por tus arterias como antes.',
 346: 'De joven, tus arterias eran suaves y flexibles. La sangre corría sin esfuerzo y llegaba a todo el cuerpo: a las manos, a los pies, al corazón, al cerebro.',
 350: 'Con los años, el colesterol y el calcio se van pegando por dentro de la pared. Se forma placa. La arteria se pone dura y el paso se va cerrando, milímetro a milímetro, sin que sientas nada.',
 356: 'Tu corazón tiene que empujar cada vez más fuerte para pasar la sangre por un tubo cada vez más angosto. Eso es tu presión arriba. Y a donde la sangre ya no llega bien, llegan el frío y el cansancio.',
 362: 'Lo que te está tapando las arterias:',
 384: 'Placa de colesterol y calcio', 386: ' → se pega en la pared y le va cerrando el paso a la sangre',
 408: 'Una pared que se endurece', 410: ' → la arteria deja de estirarse y el corazón empuja contra un tubo duro',
 432: 'Años sin que nadie la ataque', 434: ' → la pastilla baja el número un rato, pero nadie toca lo que se juntó en la pared',
 442: 'Y aquí está lo que nadie te dice: ',
 444: 'si nada cambia, esa misma placa es la que un día cierra el paso del todo',
 446: '. Eso es un infarto. Así se van los hombres que "estaban bien": sin avisar, dejando sola a su familia.',
 # 2. lo intentó todo
 460: 'Lo intentaste todo… y tu presión no se movió',
 468: 'Igual que el mono, no querías quedarte pegado a las pastillas toda la vida.',
 472: 'Saliste de la consulta con una receta y una frase: ', 474: '"Es la edad. Pastillas de por vida. Cuídese la sal."',
 480: 'Y te lanzaste a lo natural: ',
 482: 'betabel, aceite de oliva, cúrcuma, el ajo crudo en ayunas que te repetía hasta la noche.',
 488: 'Caminaste en las mañanas, le quitaste la sal a todo, dejaste la carne roja. Y seguiste igual de cansado.',
 492: 'Le preguntaste a tu familia, a los compadres, buscaste en internet. Todos te dijeron lo mismo: ',
 494: '"es la edad"', 498: '"son achaques"', 502: '"ya te vas a acostumbrar"', 504: '. Resignación por todos lados.',
 510: 'Pero esto es lo que nadie te explicó: ', 512: 'nada de eso llega a la pared de tus arterias',
 514: '. Por eso tu presión ', 516: 'no se movió', 518: '. ', 520: '"Es la edad"', 522: ' no es lo mismo que ',
 524: '"no tiene solución"', 526: '.',
 534: 'Y nunca fue tu culpa',
 536: '. No fue la sal, ni la carne, ni que no te cuidaras. Lo que se te juntó en la pared se juntó durante años, ',
 538: 'y nadie te lo estaba atacando.',
 544: 'Y por dentro cargas ese miedo que no le dices a nadie: ',
 546: '¿y si me pasa lo que a mi papá, y dejo sola a mi familia?',
 552: 'No tiene por qué ser así. El mono viejo tenía la respuesta en su bodega.',
 # 3. el después
 638: 'Lo que le pasó al mono en 6 semanas',
 650: 'Imagínate despertar con ganas y llegar a la tarde ', 652: 'con energía de sobra',
 658: 'Imagínate agarrar la taza de café y sentir las manos ', 660: 'tibias otra vez',
 666: 'Imagínate subir la escalera ', 668: 'de corrido', 670: ' y ver en el aparato ',
 672: 'un número que ya no te da miedo',
 680: NOMBRE, 682: ' va directo a donde está el problema: ', 684: 'la pared de tus arterias',
 686: ', para que ', 688: 'la sangre vuelva a pasar como cuando tenías 30',
 694: 'En 6 semanas lo sientes en todo el cuerpo. ', 696: 'Miles de hombres mexicanos ya lo están viviendo',
 698: '. Y ', 700: 'tú eres el siguiente',
 714: 'Ajo 100% Natural', 726: 'Añejado 24 Meses', 738: 'Una Cápsula al Día', 750: 'Sin Olor ni Reflujo',
 # 4. la bodega
 772: 'La bodega del mono viejo: por qué el ajo envejecido sí llega a tus arterias',
 778: '¿Por qué el ajo crudo no le hizo nada al mono, y el del viejo sí?',
 782: 'El ', 784: 'ajo', 786: ' se usa desde hace siglos para ', 788: 'cuidar el corazón',
 790: '. Pero crudo casi no sirve: su compuesto bravo, la alicina, se deshace en tu estómago antes de llegar a tus arterias. Y como ',
 792: 'nadie puede patentar un ajo', 794: ', ningún doctor te lo va a recetar.',
 798: 'En Japón lo ', 800: 'envejecen 24 meses a oscuras', 802: ', y la alicina se convierte en un compuesto dorado: la ',
 804: 'S-alil cisteína',
 806: '. Ese compuesto entra a tu sangre, viaja hasta tus arterias y trabaja justo ',
 808: 'sobre la pared, donde se te juntó todo durante años', 810: '.',
 814: 'Eso era lo que el mono viejo tenía en su bodega: ', 816: 'tiempo, y el tiempo no se puede falsificar',
 1422: 'Desde la semana 1',
 830: '🧄', 836: 'Ajo envejecido 24 meses',
 840: 'El ajo de siempre, envejecido 24 meses en oscuridad total. La alicina, la que apesta y te hace repetir, se transforma en compuestos que tu cuerpo sí aprovecha. No es ajo en polvo, ni aceite de ajo, ni las versiones aceleradas de 30 días.',
 858: '🛡️', 864: 'S-alil cisteína (SAC)',
 868: 'El compuesto dorado del video. A diferencia de la alicina, pasa tu estómago completa y llega a tu sangre. Cada cápsula trae 1,4 mg: equivale a 7,500 mg de ajo.',
 886: '💓', 892: 'Óxido nítrico',
 896: 'Hace que tu cuerpo produzca más óxido nítrico, la señal que abre tus arterias para que la sangre vuelva a llegar a las manos, a los pies y al corazón. Por eso vuelven las manos tibias.',
 914: '✨', 920: 'Antioxidantes del ajo negro',
 924: 'El colesterol se pega más rápido en una pared oxidada. Los antioxidantes del ajo envejecido frenan ese desgaste y le bajan al colesterol malo, el que forma la placa.',
 # 5. clientes
 954: 'Lo que dicen los hombres que ya lo toman',
 968: 'Volvieron a tener energía en la tarde', 972: '89%',
 992: 'Se les quitaron las manos frías', 996: '86%',
 1016: 'Les bajaron los números del aparato', 1020: '84%',
 1040: 'Se lo recomendarían a un compadre', 1044: '93%',
 1062: 'Lo que cuentan los clientes de Marca1 después de 6 semanas de tomarlo diario.',
 1070: 'Igual que el mono, semana a semana:',
 1084: 'Semana 1: ', 1088: 'Vuelve la energía. Ya no te tumbas en la sobremesa.',
 1104: 'Semana 3: ', 1108: 'Las manos y los pies tibios otra vez. La escalera ya no te para a la mitad.',
 1124: 'Semana 6: ', 1128: 'La panza baja, el aparato marca distinto y tu familia te ve diferente.',
 1144: 'Al segundo mes: ', 1148: 'Vas con tu doctor, te toma la presión y se queda callado. Como en el video.',
 # 6. reseñas
 1168: 'Miles de hombres mexicanos ya están viendo resultados reales',
 1198: '"Vi el video del mono y era yo: cansado, las manos heladas, 150 en el aparato. Llevo dos meses con una cápsula diario. Ya no me duermo en la sobremesa y el doctor me bajó la dosis."',
 1206: 'Rogelio, 61 años', 1210: 'Guadalajara',
 1226: '"Soy taxista: 10 horas sentado. Tenía los pies fríos hasta en mayo. A las tres semanas los sentí tibios otra vez, y mi esposa dice que ando de otro humor."',
 1234: 'Ernesto, 58 años', 1238: 'Ciudad de México',
 1254: '"A mi papá se lo llevó un infarto a los 62. Yo tengo 59 y ya iba para allá. Hoy subo la escalera de mi casa de corrido, y mi última presión fue 128/80."',
 1262: 'Javier, 59 años', 1266: 'Monterrey',
 1278: 'No estás solo. Y sí, a ti también te va a funcionar.',
 # 7. comparativa
 1364: 'Marca1 vs todo lo que probó el mono',
 1494: 'Pastillas de por vida',
 1554: '❌ No: solo baja el número un rato',
 1734: 'Betabel, cúrcuma y remedios caseros',
 1758: '⚠️ Jugos y polvos, variable', 1770: '⚠️ Todos los días, sin resultado', 1782: '❌ No se nota',
 1818: '⚠️ Ninguna, pero tampoco hace nada',
 1698: '❌ Olor, reflujo y te repite todo el día',
 # 8. preguntas
 1866: 'Preguntas Frecuentes Sobre Marca1',
 1878: '¿Por qué esto sí funciona si el ajo crudo no me hizo nada?',
 1902: '¿Cuánto tarda en notarse?',
 1926: '¿Huele a ajo? ¿Me va a repetir?',
 1950: '¿Cómo sé que no es ajo falso como el de otras marcas?',
 1974: '¿Me lo puedo tomar con mi pastilla de la presión?',
 1998: '¿Qué pasa si dejo de tomarlo?',
 2022: '¿Tiene garantía de devolución?',
 2046: '¿El envío es gratis?',
 # oferta
 2074: 'Precio Especial Para Quien Vio el Video del Mono',
 # cierre
 2588: 'Toca abajo y pide tu precio especial hoy mismo',
 2676: 'No lo hagas solo por ti. ', 2678: 'Hazlo por tu familia.',
 2824: 'Más energía', 2844: 'Manos y pies tibios',
 2864: 'Facilidad de uso', 2884: 'Sin olor ni reflujo',
 2950: 'ACTUALIZACIÓN: Tras el video del mono, la demanda se disparó - Asegura tu 1+1 mientras puedas',
})

FAQ = [
 'Porque el ajo crudo nunca llega: su alicina se deshace en tu estómago. Marca1 es ajo envejecido 24 meses: la alicina ya se convirtió en S-alil cisteína, que pasa el estómago completa, entra a tu sangre y llega a la pared de tus arterias. Es lo mismo que guardaba el mono viejo en su bodega.',
 'Semana 1: vuelve la energía. Semana 3: las manos y los pies tibios otra vez. Semana 6: baja la panza y el aparato marca distinto. Al segundo mes, tu doctor lo ve en la consulta.',
 'No. Los 24 meses de añejamiento convierten justo lo que huele y te hace repetir. No sabe ni huele a ajo.',
 'Búscale los meses a la bolsa. Casi todas las marcas te venden aceite de ajo o ajo en polvo y no dicen cuánto lo envejecieron. Marca1 lo dice en el frente: «24-Month Aged». Tiene sus propias bodegas y está probado en laboratorio. Si la bolsa no dice los meses, no es ajo envejecido.',
 'Sí. Es ajo. Una cápsula con el desayuno, aunque tomes losartán, enalapril o amlodipino. La pastilla baja el número; Marca1 va a la pared. Si tomas anticoagulantes (warfarina), avísale a tu doctor.',
 'Lo que ganaste no se pierde de golpe. Pero los años siguen pegando colesterol en la pared, así que la mayoría lo toma diario, como el mono viejo, para no volver atrás.',
 'Sí: 60 días. Si no sientes el cambio, te regresamos tu dinero. Sin formularios ni letra chiquita.',
 'Sí, envío gratis a todo México, con número de guía para que lo rastrees.',
]

IMG = dict(_base.IMG)
ALT = {
 'Dr. Emilio Navarro, Angiólogo especialista en sistema linfático': 'Dr. Arturo Salgado, médico internista',
 'Diagrama del sistema linfático': 'Arteria joven y arteria tapada',
 'Mujer frente al espejo con hinchazón matutina': 'Señor dormido en la sobremesa',
 'Mujer sonriente sosteniendo Marca5 Drenaje Linfático': 'Señor jugando con su nieto',
 'Ingredientes herbales: amor de hortelano, trébol rojo, diente de león y bardana': 'La bodega del ajo envejecido 24 meses',
 'Testimonios reales de usuarias de Marca5': 'Clientes de Marca1 con su bolsa',
 'Paquete Marca5 2+1 Gratis': 'Marca1 1+1 gratis',
 'Producto Marca5': 'Marca1',
 'Reclamar oferta 2+1 GRATIS Marca5': 'Quiero mi 1+1 gratis',
 'Reclamar oferta especial Marca5': 'Quiero la oferta especial',
}

# lo que no puede quedar de «la pared» (doctora, manguera, nuca…) ni compliance ni nada sexual
SOBRAS = ('Lucía', 'Arredondo', 'manguera', 'Cardióloga', 'cardióloga', 'nuca', 'Súbale a la pastilla', 'arregla la pared',
          'plátano', 'erecci', 'sexual', 'en la cama', 'se te levanta', 'su mona', 'Consúlta', 'consúlta', 'no reemplaza',
          'ayuda a mantener', 'niveles saludables', 'puede variar', 'nunca en su lugar', 'Apoya ')

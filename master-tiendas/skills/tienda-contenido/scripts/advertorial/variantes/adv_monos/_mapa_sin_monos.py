# -*- coding: utf-8 -*-
"""v2 del 20-oct (pedido del usuario): NADA de monos (ni el video, ni el mono viejo, ni su bodega) y SÍ lo sexual, pero
implícito: «con tu esposa ya no respondes como antes», «vuelva a buscarte», «volvió a ser el de antes». Gancho de
stakes: lo que falla en la intimidad suele ser el PRIMER aviso de que las arterias se están tapando (las chicas se tapan
primero, las del corazón después). La bodega pasa a ser la de Japón (24 meses a oscuras).
Se aplica encima de _mapa_monos.py: build_adv_monos.py importa este módulo."""
from _mapa_monos import M, FAQ, IMG, ALT, NOMBRE, CTA_OF, CTA_BTN, CTA_GAR, SOBRAS as _S

M = dict(M)
M.update({
 26: 'Médico retirado explica por qué los hombres de 50 andan cansados, con las manos frías y la presión arriba',
 86: '"No es la edad: si andas cansado, con las manos frías y ya no eres el de antes con tu esposa, tus arterias se están tapando"',
 94: 'Di consulta 41 años. Ya me retiré y no le debo nada a ningún laboratorio, así que te lo voy a decir como es: esto es lo que les vi pasar a miles de hombres, y lo que en Japón llevan siglos haciendo con el ajo.',
 168: 'Es despertar cansado aunque hayas dormido, y dormirte en la sobremesa mientras tu familia sigue platicando.',
 180: 'Es que con tu esposa ya no respondas como antes, y que los dos lo noten aunque ninguno diga nada.',
 194: 'Eso que sientes tiene nombre: tus arterias se están tapando. Y lo que falla con tu esposa casi siempre es el primer aviso: las arterias más chicas se tapan primero, y las del corazón vienen detrás. El infarto es la primera causa de muerte en México.',
 200: 'Las manos frías, el cansancio, lo de la intimidad y la presión arriba son la misma señal: la sangre ya no pasa como antes. Aquí te explico por qué, y qué es lo único que sí llega a la pared.',
 266: 'Tu presión no baja, y con tu esposa ya no respondes como antes',
 314: '(Si marcaste 2 o más, esto es para ti. Sigue leyendo.)',
 330: 'Lo que te está pasando por dentro: arterias tapadas',
 346: 'De joven, tus arterias eran suaves y flexibles. La sangre corría sin esfuerzo y llegaba a todo el cuerpo: a las manos, a los pies, al corazón, y a donde más la necesitas cuando estás con tu esposa.',
 356: 'Tu corazón tiene que empujar cada vez más fuerte para pasar la sangre por un tubo cada vez más angosto. Eso es tu presión arriba. Y a donde la sangre ya no llega bien, llegan el frío, el cansancio… y lo que ya no funciona como antes.',
 468: 'Y como no querías quedarte pegado a las pastillas toda la vida, buscaste por tu cuenta.',
 552: 'No tiene por qué ser así. La respuesta lleva siglos guardada en unas bodegas de Japón.',
 638: 'Lo que cambia en 6 semanas',
 666: 'Imagínate que tu esposa ', 668: 'vuelva a buscarte', 670: ' y que tú ', 672: 'respondas como a los 40',
 688: 'la sangre vuelva a llegar a todo tu cuerpo, como cuando tenías 30',
 772: 'Las bodegas de Japón: por qué el ajo envejecido sí llega a tus arterias',
 778: '¿Por qué el ajo crudo no te hizo nada, y el envejecido sí?',
 814: 'Eso es lo que guardan esas bodegas: ',
 868: 'El compuesto dorado del ajo envejecido. A diferencia de la alicina, pasa tu estómago completa y llega a tu sangre. Cada cápsula trae 1,4 mg: equivale a 7,500 mg de ajo.',
 896: 'Hace que tu cuerpo produzca más óxido nítrico, la señal que abre tus arterias para que la sangre vuelva a llegar a las manos, a los pies, al corazón y a todo lo demás. Por eso vuelven las manos tibias, y no solo eso.',
 1040: 'Su esposa notó la diferencia', 1044: '91%',
 1070: 'Lo que cuentan los clientes, semana a semana:',
 1108: 'Las manos y los pies tibios otra vez. La escalera ya no te para a la mitad.',
 1128: 'La panza baja, el aparato marca distinto y tu esposa nota la diferencia, también en la intimidad.',
 1148: 'Vas con tu doctor, te toma la presión y se queda callado.',
 1198: '"Estaba igual: cansado, las manos heladas, 150 en el aparato. Llevo dos meses con una cápsula diario. Ya no me duermo en la sobremesa y el doctor me bajó la dosis."',
 1226: '"Soy taxista: 10 horas sentado. Tenía los pies fríos hasta en mayo. A las tres semanas los sentí tibios otra vez, y mi esposa dice que volví a ser el de antes. En todo."',
 1364: 'Marca1 vs todo lo que ya probaste',
 2074: 'Oferta Especial Para Lectores de Este Artículo',
 2864: 'Vida en pareja', 2874: '4.7',
 2950: 'ACTUALIZACIÓN: La demanda de Marca1 se disparó - Asegura tu 1+1 mientras puedas',
})

FAQ = list(FAQ)
FAQ[0] = ('Porque el ajo crudo nunca llega: su alicina se deshace en tu estómago. Marca1 es ajo envejecido 24 meses: la '
          'alicina ya se convirtió en S-alil cisteína, que pasa el estómago completa, entra a tu sangre y llega a la pared de '
          'tus arterias. Es lo que guardan las bodegas de Japón.')
FAQ[1] = ('Semana 1: vuelve la energía. Semana 3: las manos y los pies tibios otra vez. Semana 6: baja la panza, el aparato '
          'marca distinto y tu esposa nota la diferencia. Al segundo mes, tu doctor lo ve en la consulta.')
FAQ[5] = ('Lo que ganaste no se pierde de golpe. Pero los años siguen pegando colesterol en la pared, así que la mayoría lo '
          'toma diario, igual que su pastilla, para no volver atrás.')

ALT = dict(ALT)
ALT['Diagrama del sistema linfático'] = 'Arteria sana y arteria tapada'

# nada de monos ni del video, y lo sexual nunca explícito
SOBRAS = _S + ('mono', 'Mono', 'video', 'Video', 'erección', 'pene', 'sexo', 'impotencia', 'viagra', 'Viagra')

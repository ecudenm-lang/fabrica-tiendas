# -*- coding: utf-8 -*-
"""Advertorial del drama (#118 «Nunca fue la edad» y #119 ranchera), 26-oct. Pedido del usuario: el drama trae mucha gente
pero no convierte; la página no tiene que seguir la historia de Ramón, pero sí tener relación, y lo que importa es el
PRODUCTO. Por eso es adv-pared (la que convierte) con otra ENTRADA: titular, dolor y lista en el idioma del drama
(«no era la edad, eran sus arterias»: panza, ojeras, sin aire en la escalera, dormido en el sillón a las 7, ya no el de
antes con su esposa) y el «después»/semanas prometiendo lo mismo que el video (energía, aire, ganas, el de antes). Desde
«la pared» hacia abajo (mecanismo, ajo 24 meses, SAC, estudios, oferta, garantías, reseñas) queda IGUAL que adv-pared.
Se aplica encima de adv_ar_ajo/_mapa_ajo.py."""
import sys
sys.path.insert(0, r'D:\apify\marca1\adv_ar_ajo')
from _mapa_ajo import M as _M, FAQ, IMG, ALT, NOMBRE, CTA_OF, CTA_BTN, CTA_GAR

SOBRAS = ()
M = dict(_M)
M.update({
 # barra superior y titular
 26: 'Miles de hombres de más de 50 en México ya volvieron a sentirse como antes',
 84: 'Cardióloga mexicana:\u00a0',
 86: '"No es la edad: si tienes panza, te falta el aire en la escalera y a las 7 ya estás dormido en el sillón, son tus arterias"',
 94: 'Después de 18 años en consulta, esto es lo que les veo a los hombres de más de 50 que se resignaron a «ya estoy viejo»…',
 # el dolor
 156: '"Es la edad. Ya no estás para esos trotes."',
 160: 'Si te dijeron esa frase, sabes cómo pega.',
 164: 'Porque no es que estés viejo. Es que un día dejaste de ser el de antes, y nadie te explicó por qué.',
 168: 'Es despertar cansado aunque hayas dormido, y a las 7 de la noche ya estar dormido en el sillón con la tele prendida.',
 172: 'Es subir una escalera y quedarte sin aire, con la nuca pesada y las manos frías.',
 176: 'Es la panza que no se va, las ojeras que ya no se quitan y las ganas que se te fueron apagando.',
 180: 'Es que con tu esposa ya no seas el mismo, y que los dos lo noten aunque ninguno diga nada.',
 184: 'Es decirle a todos que estás bien, mientras por dentro piensas que así es como uno se empieza a ir.',
 188: 'Y lo peor: todos te dicen que es normal. Que es la edad.',
 194: 'No es la edad. Eso que sientes tiene nombre: la pared de tus arterias se puso dura y se está tapando. La sangre ya no llega como antes a tus músculos, a tu corazón, a tus manos… ni a donde más la necesitas con tu esposa. Y la presión arriba es la misma señal.',
 200: 'Lo que casi nadie te explica es qué está pasando en esa pared, y qué es lo único que sí llega hasta ella.',
 # ¿te suena?
 226: 'A las 7 de la noche ya estás dormido en el sillón',
 246: 'Subes una escalera y te falta el aire',
 266: 'Tienes la presión arriba, aunque te tomes tu pastilla',
 286: 'Con tu esposa ya no eres el de antes',
 306: 'Fuiste al doctor… y te dijeron "es la edad"',
 314: '(Si marcaste 2 o más, esto es para ti. Sigue leyendo.)',
 # 1. la pared (solo el título; el resto igual que adv-pared)
 330: 'No es la edad: es la pared de tus arterias',
 # 3. el después: lo mismo que promete el video
 638: 'Por fin, vuelves a ser el de antes',
 650: 'Imagínate despertar con energía y que a las 7 de la noche sigas de pie, sin el sillón y sin ', 652: 'las ojeras',
 658: 'Imagínate subir la escalera de tu casa sin ', 660: 'quedarte sin aire',
 666: 'Imagínate que tu esposa ', 668: 'vuelva a buscarte', 670: ' y que tú ', 672: 'respondas como antes',
 # semanas
 1084: 'Semana 1: ', 1088: 'Todavía no se ve en el aparato, pero ya no amaneces con la nuca pesada.',
 1104: 'Semana 3: ', 1108: 'Llegas a la noche con energía. Tu familia lo nota antes que tú.',
 1124: 'Semanas 6-8: ', 1128: 'Subes la escalera sin ahogarte, el aparato marca 120 y tantos y vuelves a ser el de antes.',
 1144: 'De ahí en adelante: ', 1148: 'Ganas, aire y energía para tu esposa, tus hijos y tus nietos. Y nadie más te dice que es la edad.',
})

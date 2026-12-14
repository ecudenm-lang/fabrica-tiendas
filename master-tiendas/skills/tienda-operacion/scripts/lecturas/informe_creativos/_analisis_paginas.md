# Páginas de destino de Marca1: qué dice cada una (15-oct-2026)

Se bajaron 25 URL más una extra (`?view=ajo-v3`). El HTML y el texto de cada página están en `paginas/`, y el detalle de cada una en `_analisis_paginas.json`. La descarga se hizo con user agent de iPhone y la tienda la geolocalizó en Chile (mostró CLP). Los precios de los packs se sacaron de la configuración de Kaching que viene en el HTML.

## Lo que falla

- **`/products/ajo-envejecidocl` no existe.** Devuelve un 302 a la portada y su `.js` da 404. Por eso **adv3-chile-cyber no puede vender**: sus 9 botones terminan en el home. En **adv-ajo2cl** pasa lo mismo con el botón principal; solo funciona la tarjeta lateral, que va a la PDP vieja.
- **La PDP "actual" no cambió.** `/products/extracto-de-ajo-japones` sigue sirviendo la plantilla **tienda-xx**: el texto es idéntico al de `?view=tienda-xx`. Lo comprobé dos veces con cache-buster. **ajo-v3 no está asignada** y solo se ve con `?view=ajo-v3`.
- **adv-coag manda a otro producto.** Sus botones van a `extracto-de-ajo-japones-envejecido` (id 1234567890123, plantilla `ajo-pdp4-coagulo`, precio base 747 sin tachado). Además publica dos restos de borrador: «Hasta [X]% de descuento comprando por paquete» y «⚠️ FIJAR LA CITA EXACTA ANTES DE PUBLICAR».
- **Kaching MX tiene una prueba A/B activa** en el pack de entrada: la mitad del tráfico ve el 1+1 a **$699** y la otra mitad a **$799** MXN. El 2+1 ($1,399) y el 3+2 ($1,937) valen lo mismo en las dos versiones. Esto pesa al cruzar el AOV con las páginas.

## Qué tienen en común los advertoriales

- Todos usan el **mismo mecanismo**: ajo envejecido 24 meses (Universidad de Tsukuba, 1992) que convierte la alicina en S-alil cisteína. «El ajo común/de farmacia no llega.» Se presenta como «complemento, no reemplazo» de la pastilla. La excepción es la familia ajo-2, que es anti-pastilla.
- Todos dan **60 días de garantía**, casi siempre sin devolver el envase. La excepción es adv-monos (ver abajo).
- Casi ninguno muestra **precio**. La oferta se reduce a «hasta 60% de descuento / solo hoy / pack de 5». Los únicos que muestran la oferta real (1+1) son **adv-monos** y **lp-dudas**.
- Afirman «**7500 mg** estandarizado en SAC, la dosis de los estudios». Solo lp-dudas y ajo-v3 dan la cifra de SAC (1,4 mg por cápsula). Solo adv-monos cita el envase literal: «7500mg Equivalent», «24-Month Aged».
- Usan **comentarios tipo Facebook** (7) y un aval de doctora: **Dra. Carolina Reyes** en la familia ajo3 y en coag; **Dra. Valentina Ríos** en las demás.
- Hay **dos moldes**. El viejo (familias ajo3 y ajo-2, coag, hombres) va directo y promete resultados: «el cardiólogo ajusta tu medicación», «−10 mmHg comparable a medicamentos». El nuevo (coagulo, intimidad, medicado, proactivo, escéptico, comparador y los 3 listicles) es largo, cauto y honesto: «no te vamos a prometer el número», «semana 1 nada». Repite un bloque fijo «Cómo leer una etiqueta + 4 datos verificables» y lleva un script que pasa las utm del anuncio a los botones. El molde viejo no tiene ese script.

## adv-ajo3 (la principal) frente a las demás

- **Ángulo:** el miedo cardíaco del hipertenso «controlado». La pastilla baja el número pero no protege la arteria; Marca1 es «la otra mitad». Es corta (unas 2.000 palabras) y tiene **9 botones a la PDP actual sin `?view`**.
- **Copy de EE. UU. sobre un embudo mexicano:** «Aquí en Estados Unidos», Costco, Walgreens, «$1.50/día», «cada dólar».
- **Vende una suscripción que no existe:** «60% de descuento al suscribirte, cancela cuando quieras». La PDP no tiene suscripción y la oferta real es 1+1. También dice «32 años de envejecimiento», que no cuadra con los 24 meses.
- **Promete el resultado más agresivo del embudo:** «−10 mmHg comparable a antihipertensivos» y «tu cardiólogo considera ajustar tu medicación».
- **Frente a las nuevas**, no tiene bloque de etiqueta, reseñas con estrellas, video ni script de utm, y es la mitad de larga. Las nuevas hablan a sub-avatares concretos: el que se mide obsesivamente, el de disfunción eréctil, el medicado disciplinado, el proactivo estancado, el escéptico y el comparador. Además, cinco de ellas mandan a la **PDP vieja** con plantillas propias: pdp-p1 (coagulo), pdp-p2 (intimidad), pdp-p3 (lp-esceptico), pdp-p4 (proactivo) y pdp-p5 (lp-comparador). adv-medicado usa una sexta plantilla, pdp-p6.

## Versiones por país

- **Familia ajo-2.** Una sola historia: el padre que murió tomando losartán y el hijo que se niega a seguir el mismo camino. Hay cinco versiones: EE. UU. (`advertorial-ajo-2`, Houston/LA/Miami), Puerto Rico, Chile, Colombia (en usted) y España. Ninguna muestra precio. Dice «**dos cápsulas**» y «**20 meses**», y el narrador **deja el losartán**: choca con el resto del embudo, que dice una cápsula, 24 meses y «junto con tu pastilla». Tiene dos botones a dos PDP distintas: el principal a la nueva y la tarjeta lateral a la vieja.
- **Las tres chilenas que funcionan** (adv-ajo3-cl, adv-esceptico-cl y adv-comparador-cl) mandan a la PDP **mexicana**. Con mercado Chile, Kaching muestra 1+1 a $36.990 CLP.

## Las PDP

- **Vieja (`extracto-de-ajo-envejecido`).** Abre con «Las pastillas controlan los números. No la causa» y cuenta problema → 4 escenas de miedo → «el losartán no toca la pared» → ajo 24 meses → beneficios (incluido «apto para gastritis») → tabla → semanas → FAQ. La cabecera dice **4,7 y +858 reseñas**.
- **pdp-p3.** Es la misma estructura reescrita para el escéptico: «la forma que sí se termina», bloque anti-marketplace, «menos de $13 al día en el pack de 5».
- **Nueva (`extracto-de-ajo-japones`, tienda-xx, la que se sirve hoy).** Más corta (unas 2.950 palabras) y más emocional y urgente: «PROTEGER MI CORAZÓN», «93% Vendido», «¿Por qué actuar hoy y no en seis meses?», «la presión bajó 22 puntos», medidor antes/después y semanas 1/2-3/4-6/mes 3+. La cabecera sube a **4,8 y +12.400 reseñas**, pero el widget de Judge.me sigue mostrando **144 reseñas** en las tres PDP. Pierde el bloque «el losartán no toca la pared» y las 4 escenas de miedo.
- **De vieja a nueva:** el titular pasa de «cuidar tus arterias» a «ajo japonés que tu cuerpo sí absorbe»; el producto se renombra a «Extracto de Ajo Japonés»; la cabecera pasa de 4,7/+858 a 4,8/+12.400; los botones pasan de «RECLAMAR OFERTA» a «PROTEGER MI CORAZÓN»; y se agrega «93% Vendido». El precio base es el mismo en las dos: 699,95 tachado a 1.047,36. Los dos productos usan el mismo bloque de Kaching MX.
- **ajo-v3 (no asignada).** Mantiene el mismo buy box y debajo agrega 14 bloques de listicle: «Cambios que se notan en tu cuaderno», «1,4 mg de SAC», pared rígida contra flexible, 5 razones y «vs otras opciones». El copy va sin compliance («**baja tu presión**», «baja tu colesterol», «si tus números no bajan, te devolvemos»). En contenido es la más alineada con lp-dudas.

## Incoherencias que se repiten

- **Reseñas:** 4,7 y +858 en la PDP vieja; 4,8 y +12.400 en la nueva; 144 en Judge.me en las tres; «4.8 con más de 5,000» en ajo-2. adv-monos es la única que dice el número real (144).
- **Garantía:** casi todas dicen «sin devolver el envase, un correo basta». **adv-monos** publica la política real: envases sin abrir, desde la entrega, y el envío de vuelta a EE. UU. lo paga el cliente. Además, varias páginas venden un protocolo de 90 días con una garantía de 60.
- **Descubrimiento:** «Tsukuba 1992» en los advertoriales, «años 50» en las PDP, «32 años» en ajo3 y «más de mil años» en lp-dudas.
- **Léxico de España en páginas mexicanas:** «herbolario» (hombres, intimidad, medicado, proactivo), «botes» y «coste».
- **Erratas:** «Pedír», «De ahi», «Tu alacena está bien armado», «t ómelo» y «Anótalo compara».

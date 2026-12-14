# DOC 00 — Master Spine CHILE · Marca4 · comparado con el spine de México (9-jul)

> Escrito el 7-sep-2026 sobre tres cosas selladas: (1) el corpus chileno nuevo `v3.1-CL/evidence_bank.csv` (pool `venta_CL`, 2.599 confesiones limpias), (2) el corpus MX-ES de julio (pool `venta_ESMX`, 6.039), y (3) **dinero real**: el benchmark de JP2 (CLP 25,9 M de gasto, 1.164 compras, ROAS 1,67) y nuestra ONE CBO del 1 al 7-sep ($900+, 49 pedidos, ROAS 1,42). Toda cita lleva su `EV-ID`. Lo inferido va como `[INFERENCIA]`.
>
> **Regla de la casa que este spine SÍ respeta y el de MX no:** el compliance lo lleva el usuario. Aquí no se veta ningún ángulo por riesgo legal; se ordena por lo que la voz y el dinero dicen.

---

## 0. Veredicto en una línea

**En Chile el comprador no está resignado a "la edad": está atrapado en un SISTEMA que le pone precio y fecha a su vista** — la sentencia del oftalmólogo ("hay que esperar", "solo lentes", "no hay cura"), la lista de espera de FONASA, el bono PAD de 850.000 pesos, las inyecciones que "son carísimas" y no siempre devuelven la visión, y los lentes de 300.000 que "nunca me sirvieron". Marca4 entra como **la salida que no pasa por el pabellón ni por la óptica**: por cataratas y mácula, con precio como arma, y el comprador familiar como segunda puerta. El mecanismo ("luteína que sí llega al ojo") sigue siendo categoría nueva y sigue cargando toda la educación, igual que en MX.

---

## 1. Qué cambia respecto del spine de México, y por qué

| | Spine MX (9-jul) | Spine CHILE (7-sep) | Qué lo decide |
|---|---|---|---|
| **Punto de entrada** | Presbicia de los 40, "vista de águila" | **Cataratas + evitar el pabellón · DMAE "agrega esto a tus inyecciones"** | El dinero: en JP2, SO3 24 (cataratas) ROAS 2,30 y C3 VP 2,37; en nuestra CBO, SO6 AD 4 (DMAE, "no dejes tus inyecciones") ROAS 2,48-2,88 y 61-70% de paso a PDP; BATCH2 (quirófano) se lleva el 55% del gasto. Presbicia no ha corrido y en el corpus CL casi no aparece (PI 22 vs 74 en MX) |
| **Por qué MX eligió presbicia** | "Masiva, emocional y **sin riesgo legal COFEPRIS**" | Descartado como criterio | Regla de la casa: compliance es contexto, no mandato |
| **Villano** | El fatalismo del oftalmólogo ("es la edad, solo lentes") | **El mismo fatalismo + el SISTEMA**: lista de espera, bono PAD, FONASA que devuelve 25.000 de 300.000, la cirugía de 1.700.000 | `sistema_salud_cl` 50 menciones en CL (`EVfcadb1a9fca4`, `EVa1c376aca0c1`, `EV92ac1cce6eed`) |
| **Objeción #1** | Estafa/milagro (PI 59, Δ+52 vs US) | **PRECIO** (PI 86 en CL vs 52 en MX, Δ+34). Estafa baja a PI 30 pero sigue viva | `obj_precio` es el cluster #1 de Chile |
| **Comprador** | Avatar core = el propio afectado | **El familiar pesa mucho más** (`comprador_familiar` PI 82 vs 62, 57 menciones): el hijo que lleva a los papás al oftalmólogo, la esposa del operado | `EV1bd6228ae246`, `EVb9cdcd9b5790`, `EVe31050750409`, `EV24ff8881c1dc` |
| **Ya probó algo** | Luteína oral minoritaria (sub-avatar D) | **Reseñas reales de PreserVision, Ocuvite, Vision Help en MercadoLibre CL**: 343 chilenas, 42 malas | `EV8454f9b3f085`, `EV46be15fcebcc`, `EV2835f5888a63` |
| **Garantía** | 30 días | 90 días | Oferta real de la tienda |
| **Regulador nombrado** | COFEPRIS | **ISP** ("no se lee autorización del ISP" `EV24e9dce9c948`) | Solo como lenguaje del comprador, no como veto |

**Lo que NO cambia y transfiere entero de MX:** el mecanismo es categoría nueva (`absorcion_directa` PI 18 en CL, PI 16 en MX; 0 menciones de spray ocular en ninguno de los dos) · la desconfianza entrenada · el arco emocional resignado → esperanza creíble · el banco de lenguaje de dolor cotidiano (ver DOC 16 MX) · los sub-avatares B (miedo a enfermedad), C (cuidador) y D (luteína oral).

---

## 2. El mapa del deseo en Chile, contra México

PI del pool `venta_CL` (TikTok 1.989 · YouTube 355 · MercadoLibre 255) contra `venta_ESMX`. **Aviso de lectura:** el corpus CL viene de cuentas de ópticas y oftalmólogos chilenos, así que `lentes_graduados` está inflado por preguntas de precio de armazones; se lee como contexto, no como deseo.

| Cluster | PI CL | PI MX | Δ | n CL | Lectura |
|---|---|---|---|---|---|
| **Objeción: precio** | **86** | 52 | **+34** | 60 | La conversación chilena está atravesada por cuánto cuesta todo: cirugía, lentes, consulta, inyecciones |
| **Comprador familiar** | **82** | 62 | **+19** | 57 | "Para mi madre de 96 en Temuco", "mi papá quedó prácticamente ciego" |
| Lentes / graduación | 60 | 100 | −40 | 208 | Contexto óptico. Útil por el precio: multifocales 89.990-300.000 |
| **Desconfianza de etiqueta** | 59 | 48 | +11 | 15 | "No indica la cantidad de luteína", "no se lee autorización del ISP" |
| Retinopatía / retina | 47 | 75 | −27 | 26 | Desprendimientos, miopía magna |
| **DMAE** | 47 | 77 | −30 | 30 | "Me dicen que no hay remedio", "me inyecto hace años" |
| Cirugía / láser | 47 | 79 | −33 | 63 | Bono PAD, "me operaron y no veo nada" |
| **Sistema de salud CL** | 44 | — | nuevo | 50 | FONASA, isapre, bono PAD, lista de espera, hora médica |
| Inyecciones en el ojo | 27 | 34 | −7 | 10 | "Con 6 inyecciones no fue posible, perdí el 99%" |
| Cataratas | 33 | 88 | −55 | 17 | Poco volumen en CL, pero es lo que VENDE (ver §3) |
| Presbicia | 22 | 74 | −53 | 6 | La entrada de MX casi no existe en la voz chilena capturada |
| Estafa / milagro | 30 | 59 | −30 | 13 | Sigue viva: "eso es un comercial, no un testimonio" |

**Los deltas negativos grandes no dicen que en Chile importe menos: dicen que el corpus CL es 2,3 veces más chico y viene de ópticas.** Lo que sí es lectura firme son los tres clusters donde Chile SUBE con menos corpus: precio, familiar y desconfianza de etiqueta.

---

## 3. Lo que dice el dinero (y manda sobre el corpus)

| fuente | qué ganó | qué perdió |
|---|---|---|
| **JP2 en Chile** (CLP 25,9 M, 1.164 compras, ROAS 1,67 vs be 1,32) | **C3 VP 2,37 · SO3 24 (cataratas) 2,30 · C1 VP 1,98 · SO6 AD 4 (DMAE) 1,93 · PD3 AD 49 1,90**. El de más volumen fue «3» (40% del gasto) a 1,51 | 32 de 50 anuncios sin una compra |
| **Nuestra CBO** 1-7 sep ($900+, ROAS 1,42 vs be 1,30) | **SO6 AD 4 (DMAE, "no dejes tus inyecciones, agrega esto") ROAS 2,48-2,88, 61-70% a PDP**. BATCH2 quirófano (SO3 24 / SO3 31) 55% del gasto a 1,16-1,35 | SD1 AD 16 (VSL calendula unaware) $185 a 0,81 |
| **Embudo medido** | clic→adv 82% · adv→PDP 42% · PDP→carrito 21% · carrito→compra 33% | 65% compra un frasco; el pack de 3 no se lleva |

**Traducción al spine:** el ángulo que convierte en Chile es el de la ENFERMEDAD NOMBRADA (cataratas, DMAE) con la promesa de saltarse el pabellón o de sumarse al tratamiento. Exactamente la zona que el spine MX marcó como "solo en clave protección". El corpus chileno lo confirma por otro lado: cuando se habla de cataratas y DMAE en Chile, se habla de **precio, espera y resultado de la cirugía**, no de "cuidar la vista".

---

## 4. Los sub-avatares de Chile (re-mapeados con voz real)

### VP2 · El que tiene fecha de pabellón (o lista de espera) — **ENTRADA PRINCIPAL**
Ya le dijeron catarata. Vive entre el bono PAD, la lista de espera y el miedo a que salga mal.
- *"Soy afiliado a FONASA y me dijeron que la cirugía tenía un costo de 1.700.000 pesos pero que debo pagar la mitad"* `EVfcadb1a9fca4`
- *"Fui operado de cataratas en el ojo derecho… quedó pendiente el izquierdo pero hay mucha demora, posiblemente para el año que viene y no dan seguridad"* `EV4e530355b715`
- *"Solo veo como neblina y el reflejo de la luz me molesta… ¿se me quitará si me opero?"* `EV742a0a08bb94`
- *"Mi padre fue operado de cataratas y quedó prácticamente ciego, no tenemos una versión clara de por qué"* `EV1bd6228ae246`
- *"Mi esposo debió ser operado de cataratas y lo operaron de glaucoma; quedó con pérdida de visión de un 98% del ojo derecho"* `EV4fc3f7687f51`
- *"No puedo creer el trato dado a mi padre a través del sistema público… se le olvida que atiende a adultos mayores"* `EV92ac1cce6eed`

**Lo que necesita oír:** que hay algo que hacer ANTES del pabellón y mientras espera la hora; que la cirugía sigue ahí si hace falta (no se ataca); que cuesta menos que un mes de gotas post-operatorias. **Villano:** "hay que esperar a que madure" + la lista de espera. **Ancla de precio:** 24.990 contra 850.000 del bono PAD.

### VP3 · El diagnosticado que ya está en tratamiento (DMAE, glaucoma, retina)
Se inyecta, se controla, y le dijeron que "no hay remedio". Es el de mejor ROAS en nuestra cuenta.
- *"Tengo degeneración de la mácula, hace años me inyecto, además tengo cataratas… el médico dice que no me puedo operar por las cicatrices de las inyecciones"* `EV8dd940c41c0f`
- *"Hace 7 años me pasó lo mismo, con 6 inyecciones no fue posible recuperar la visión. Perdí el 99%"* `EV98386691b686`
- *"Si sabía, pero las inyecciones son carísimas"* `EVaebf60605978`
- *"Me dicen que no hay remedio para la degeneración macular"* `EV16c816b05b5f`
- *"Tengo glaucoma agudo severo, tengo 3% de visión. Quiero saber si se puede hacer algo"* `EV3d71810abec8`
- *"Láser e inyecciones solo me calmaron la retinopatía, la enfermedad continúa"* `EV258cdb158345`

**Lo que necesita oír:** "no dejes tus inyecciones, agrega esto" (la línea de SO6 AD 4, que ya mide 2,88). Nunca "reemplaza". Retinólogo como autoridad que reconoce.

### FAM · El hijo o la esposa que compra para otro — **SEGUNDA PUERTA**
En Chile pesa más que en MX (Δ+19). Lleva a los papás al oftalmólogo, tramita el reembolso de FONASA, busca clínica en regiones.
- *"Mi madre tiene glaucoma avanzado pero lo importante todavía ve… quisiera información detallada"* `EVb9cdcd9b5790`
- *"Me interesa saber más, ¿tiene consulta en Temuco? Para mi madre de 96 años"* `EVe31050750409`
- *"Mis papás cuando los llevo al oftalmólogo pasamos de inmediato a comprar lentes en la misma óptica, después a FONASA para el reembolso"* `EV24ff8881c1dc`
- *"¿Alguna posibilidad de mejorar la visión para mi mamá con un glaucoma avanzado?"* `EV42e2394ea083`
- *"Mi mamá lo consume por glaucoma y ha funcionado bastante bien hasta ahora"* `EVa04538b8e00d` (MercadoLibre, 5★)

**Lo que necesita oír:** seguro, fácil de aplicar a un adulto mayor (dos sprays sobre el párpado, no gotas que hay que atinar), garantía de 90 días para atreverse a regalarlo. Este avatar ya tiene BATCH5 corriendo sin gasto: **no perdió, no jugó**.

### VP4 · El que ya compró cápsulas y no le hicieron nada
La voz más nueva del research: reseñas chilenas reales de PreserVision, Ocuvite, Vision Help, Ultra Vision.
- *"El producto no indica la cantidad de luteína y zeaxantina que contiene como lo hacen todos los laboratorios extranjeros, lo que causa desconfianza"* `EV8454f9b3f085` (2★)
- *"Efecto placebo en mi caso. Primer mes súper bien pero después no hizo algún efecto"* `EV46be15fcebcc` (1★)
- *"No cumple objetivo. No repara en nada la vista. Dinero mal gastado"* `EV2835f5888a63` (2★)
- *"Tomando 4 cápsulas al día no he notado ninguna mejora"* `EV4e437e6a405d` (3★)
- *"No se lee autorización del ISP… lo mejor (casi lo único) es su precio"* `EV24e9dce9c948` (3★)
- Y el lado que sí cree: *"Este es el producto que encontré en Chile con zeaxantina y luteína… noto una diferencia"* `EVaba99716f6df`; *"A la semana mi esposo notó mejoría, mi padre a los 2 meses"* `EV203702341575`

**Lo que necesita oír:** por qué la cápsula no llegó (vía, no dosis). **Trampa propia del producto:** este avatar PIDE miligramos en la etiqueta y nosotros llevamos 10 mcg; el argumento es la vía de entrada, jamás "más luteína". Es el ángulo de BATCH4/BATCH6, que en nuestra cuenta todavía no ha convertido.

### VP1 · "Es la edad" (unaware) — sin voz chilena capturada
En el corpus CL `fatalismo_edad` = 0 y `presbicia_leer` = 6. No es que no exista: es que TikTok de ópticas y reseñas de suplementos no lo capturan. BATCH1 y BATCH7 tampoco han jugado ($14 en 3 días). **Queda como hipótesis sin evidencia chilena**; el spine MX lo documenta bien y sirve de lenguaje.

---

## 5. Las objeciones chilenas, en orden

1. **Precio, y con cifras en la cabeza.** *"Que no sean tan caras, si no solo será para los ricos"* `EV00d60ad42791` · *"Los lentes ópticos me costaron 300 mil y FONASA devuelve solo 25 mil"* `EVa1c376aca0c1` · *"Lo único que he encontrado es la UC Christus y sale 70 lucas"* `EV6fd8c93aa144` · *"Pagué literal un ojo de la cara por un multifocal en una óptica de mall, me quedaron mal, nunca me validaron garantía"* `EVb297d51aacb5` · *"Mis multifocales nunca me sirvieron, cancelé $215.000"* `EV5f1f3f040454`. **Respuesta:** anclar contra lo que ya pagó y no le sirvió, no contra "un suplemento". 24.990 es menos que la devolución de FONASA por un lente.
2. **Desconfianza de etiqueta y de registro.** Cantidad de activo, ISP, "falsificación, viene con la portada mal impresa" `EVa64d274b148a`. **Respuesta:** especificidad (luteína de caléndula 10 mcg, vitamina E, mentol), envase con lo que dice la etiqueta, y no esconder el número.
3. **"Es un comercial, no un testimonio"** `EV14fc58904dcc` · *"Por ningún motivo pondré mis datos, hay tantas estafas"* `EVf358286e5b99` · *"Voy a pedir reembolso por estafa"* (óptica) `EV250cf4d45cf3`. Más baja que en MX pero igual de mortal para el UGC: **las reseñas tienen que parecer reseñas**, con lo imperfecto en la cámara y no en la persona (regla de la casa).
4. **"Ya probé y no pasó nada" / "el primer mes bien y después nada."** Es la objeción de VP4 y también el motivo por el que no se llevan el pack de 3: no creen que dure. **Respuesta:** el arco de 4 semanas con el control como cierre, y la garantía de 90 como "ve la diferencia en tu propio control".
5. **El formato.** `obj_spray_raro` = 2, y las dos son sobre orzuelos en el párpado, no sobre spray. Sigue sin objeción pública porque el formato no existe en Chile. **La PDP tiene que enseñarlo antes de que alguien lo pregunte.**

---

## 6. Banco de lenguaje CHILE (lo que se suma al de MX)

| se dice | ejemplo | EV |
|---|---|---|
| **FONASA / isapre / bono PAD / tramo B-C-D** | "el 50% se paga con los bonos FONASA" | `EVfcadb1a9fca4`, `EV924655b91afa` |
| **lista de espera / hora / interconsulta** | "hay mucha demora, posiblemente para el año que viene" | `EV4e530355b715` |
| **retinólogo** (no "retinologo" ni "especialista en retina") | "según mi retinólogo" | `EV194184bda388`, `EV47e81773b460` |
| **lucas** | "sale 70 lucas", "120 lucas le duraron 9 meses" | `EV6fd8c93aa144`, `EVb51293960735` |
| **quedó prácticamente ciego / perdió el 98%** | resultado de cirugía contado por la familia | `EV1bd6228ae246`, `EV4fc3f7687f51` |
| **me inyecto / las inyecciones son carísimas** | tratamiento DMAE vivido | `EV8dd940c41c0f`, `EVaebf60605978` |
| **ver como neblina / me molesta el reflejo** | catarata en primera persona | `EV742a0a08bb94` |
| **los papás / mi viejita / para mi madre de 96** | el comprador familiar | `EV24ff8881c1dc`, `EVe31050750409` |
| **un ojo de la cara / carísimos / nunca me sirvieron** | lo pagado que falló | `EVb297d51aacb5`, `EV9878c8b8a27c` |
| **buta, po, al tiro** (marcadores) | "buta yo tenía mi receta y todo" | `EV250cf4d45cf3` |

Lo que NO se usa: "vista de águila" (0 en CL; es MX), "COFEPRIS", "30 días", "$499", "envío a todo México".

---

## 7. Ángulos priorizados para Chile (con su evidencia y su medición)

| # | ángulo | avatar | evidencia de voz CL | evidencia de dinero | estado |
|---|---|---|---|---|---|
| 1 | **Antes del pabellón: lo que puedes hacer mientras esperas la hora** (cataratas, sin atacar la cirugía) | VP2 | `EVfcadb1a9fca4` `EV4e530355b715` `EV742a0a08bb94` | SO3 24 ROAS 2,30 en JP2; BATCH2 55% del gasto | corriendo, advertorial quirófano |
| 2 | **No dejes tus inyecciones, agrega esto** (DMAE, glaucoma, retina) | VP3 | `EV8dd940c41c0f` `EV98386691b686` `EVaebf60605978` | SO6 AD 4 2,48-2,88, 61-70% a PDP | corriendo, el mejor. **Merece sniper** |
| 3 | **Para tu mamá que ya no quiere más pinchazos ni gotas que no atina** | FAM | `EVb9cdcd9b5790` `EVe31050750409` `EVa04538b8e00d` | BATCH5 sin gasto | lanzado, no jugó |
| 4 | **Lo que ya pagaste y no te sirvió: 300 lucas de lentes, 850 del bono, y las cápsulas que "no indican cuánta luteína"** (precio + desconfianza) | VP4 + VP2 | `EVa1c376aca0c1` `EV8454f9b3f085` `EVb297d51aacb5` | sin medir | **NUEVO: candidato a BATCH8** |
| 5 | **Quedó peor / lo operaron y no ve** (miedo al resultado de la cirugía, contado por la familia) | VP2 + FAM | `EV1bd6228ae246` `EV4fc3f7687f51` `EV181bd04d305d` | sin medir | **NUEVO: candidato, hold específico** |
| 6 | Es la edad / presbicia | VP1 | sin voz CL | BATCH1/7 sin gasto | hipótesis MX |

**Regla de test que sale de aquí:** los ángulos 1-2 ya están en marksman y ganó el 2; lo que toca es **sniper sobre el 2** (tres ejecuciones del "agrega esto a tu tratamiento" con hooks distintos) y marksman con 4 y 5 como conceptos nuevos. El 3 se relee cuando tenga gasto.

---

## 8. Mecanismo, y la trampa chilena

UMP / UMS / USP se heredan del DOC 19 MX: el ojo pierde luteína, la cápsula se pierde en la digestión, el spray entra por el párpado. Sigue siendo categoría nueva en los dos países.

**La trampa de Chile es la DOSIS:** el comprador product-aware chileno pide miligramos en la etiqueta (`EV8454f9b3f085`) porque compara con PreserVision AREDS 2 (el producto con más reseñas del catálogo chileno, 304). Nosotros llevamos **10 mcg**. Cualquier pieza que insinúe "más luteína" es falsa y desmontable por ese mismo comprador. El argumento es y será **la vía de entrada**, y el advertorial de la caléndula ya lo reencuadra ("no es cuestión de miligramos, es que llegue entero").

---

## 9. Lo que este spine NO tiene, dicho sin adornar

- **Dimensionado de capas en Chile.** 2.599 textos, dos tercios de TikTok de ópticas. Sirve para decir qué se dice y cómo; no para decir que el 40% del mercado está en VP2.
- **Voz unaware chilena.** Cero. Los matinales chilenos sobre cataratas no tienen comentarios.
- **Comentarios bajo anuncios.** Los nuestros son pocos; los de JP2 no se han bajado. Es la fuente que más falta.
- **Google Maps de clínicas** (Los Andes, Pasteur, UC Christus, Novovision, Ultravisión): la voz del villano contada por pacientes. Unos $2 de Apify.
- **Retención.** Sigue sin contarse cuántos suscriptores llegan al segundo cobro.

---

## 10. Fuentes y trazabilidad

| pool | fuente | filas limpias | cómo se bajó |
|---|---|---|---|
| venta_CL | TikTok, 46 videos de cuentas chilenas | 1.989 | `xtdata/tiktok-comment-scraper`, filtro `_filtra_cl.py` |
| venta_CL | YouTube, 29 videos chilenos | 355 | `clappi/youtube-comments-scraper` |
| venta_CL | MercadoLibre CL, 43 productos, solo reseñas de Chile | 255 | `sourabhbgp/mercadolibre-scraper` modo reviews |
| venta_ESMX | + reseñas MX/BR/AR del catálogo .cl | 297 (antes 0) | idem, `ml-reviews-CL_resto` |
| venta_ESMX | corpus de julio | 5.742 | `raw/*.json` |
| dinero | `_METRICAS.json` (JP2) · hub bz (CBO) | — | §0.05 y §0.04 del cuaderno |

Motor: `scripts/v31_foundation_cl.py` (pool `venta_CL` + 8 clusters chilenos: sistema de salud, esperar a que madure, inyecciones, cirugía fallida, comprador familiar, resultado notado, sin resultado, desconfianza de etiqueta). Salidas en `v3.1-CL/`.

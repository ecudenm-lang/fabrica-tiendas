# 06 · Dato propio: encuesta post-compra, anuncios con gasto y clientes

Fuentes: manual de research Agencia (16-nov: «el dato propio pesa más que el foro»), memoria
`evolve-market-research-method` (regla de oro: Apify + Zigpoll + Judge.me), `ARCHIVO_MARCA1.md` (09-oct,
Zigpoll; 24-oct, `lp-dudas`), `ARCHIVO_MARCA4_DIARIO.md` (transcripción de los videos con gasto).
Scripts: `scripts/dato_propio/`.

Aplica cuando la marca **ya vende**. Para una marca nueva, este paso se agenda para el primer mes y el
spine se actualiza con lo que traiga (el spine es un documento vivo).

## 1. Encuesta post-compra (Zigpoll)

Qué hay: Zigpoll pregunta en la página de gracias tres preguntas abiertas y las respuestas quedan en el
pedido de Shopify como `customAttributes` «Zigpoll: …». En Marca1 (584 pedidos, 12-jul → 09-oct) el plan
Standard tenía la **API bloqueada** (pide Premium), así que se leyeron **desde los pedidos de Shopify**, no
desde Zigpoll. Zigpoll además trae `utm_content` por pedido (412 de 584 se unieron a su anuncio).

Preguntas usadas:
1. «¿Qué te motivó a comprar con nosotros hoy?» → deseo y gatillo.
2. «¿Por qué nos elegiste a nosotros por encima de otras marcas?» → diferenciador percibido.
3. «¿Hubo algo que casi te impidió completar tu compra hoy?» → objeciones del momento de compra.

Paso a paso:
1. Bajar los pedidos con sus `customAttributes` a `_respuestas.json` (lista de
   `{respuestas: {pregunta: texto}, total, moneda, fecha, pais}`). **El script que armó ese JSON no quedó
   guardado** (fue en sesión, lectura de pedidos por la API de Shopify): POR CONFIRMAR y, si se repite,
   guardarlo como `scripts/dato_propio/baja_respuestas.py`. Solo lectura.
2. `python scripts\dato_propio\zigpoll_analiza.py` (en la carpeta donde está `_respuestas.json`) →
   `_analisis.json`. Por pregunta clasifica cada respuesta en categorías por regex (sin acentos), y por
   categoría da: menciones, % de quienes respondieron, **ticket promedio en USD** (`FX` por moneda) y **% de
   recompra** (respuestas que delatan cliente que vuelve). En la pregunta 3 (objeciones) una respuesta =
   una categoría (la primera que calza). Lista los no clasificados para seguir afinando.
3. Las categorías (`CAT`) están escritas para el ajo MX (presión, arterias, colesterol, «dejar la
   pastilla», recompra…): por marca se reescriben leyendo los no clasificados.

Qué salió y para qué sirvió (Marca1): la landing `lp-dudas` se hizo con las objeciones de Zigpoll; las
citas de «la tarjeta» y «el diccionario» de un estático eran respuestas reales de la encuesta; y el
informe de sub-avatares de PANDA 7 (`D:\apify\marca1\informe_panda7\_subavatares.py`, de la skill de
operación) cruza Zigpoll con Meta y Shopify por creativo.

## 2. Leer a quién le hablan los anuncios que ya gastaron

`python -u scripts\dato_propio\transcribe_anuncios_propios.py > _transcribe.log 2>&1` (Marca4 CL, sep).

- Toma los videos con gasto por encima de un umbral (`MINIMO`, en moneda de la cuenta: CLP 250.000 = 11
  videos ≈ todo el presupuesto; «el top 10 se llevó el 96,4 %») desde `_METRICAS.json`
  (`{videos: [{fichero, ad_name, gasto_clp, roas}]}`) en la carpeta de videos de la marca.
- Extrae audio a wav 16 kHz mono con ffmpeg y transcribe con **faster-whisper large-v3** en CPU int8, sin
  timestamps por palabra (más rápido). Escribe un `.txt` por anuncio y `_TODOS.json`. Reanuda (salta los ya
  hechos).
- Para qué: sacar **avatar y sub-avatar de lo que YA existe** antes del research en serio: a quién le habla
  cada anuncio y con qué promesa (el titular solo lo insinúa).
- Rutas a mano: `HF_HOME` (caché del modelo en `D:\CarpetaAnterior\assets\hf_cache`), `VID`, `MINIMO`.
- Alternativa en la nube: Scribe de ElevenLabs (`_transcribe_eleven.py`, skill `fabrica-videos`).

## 3. Lo que ninguna herramienta da

- **Llamar a un cliente.** Empezar por quien compró muy por encima del ticket promedio. No es encuesta:
  «¿cómo llegaste a nosotros?», silencio, dejarlo hablar sin corregir ni vender. Nada de «¿qué te duele?».
- **Comentarios bajo los anuncios** (propios y del competidor): hueco declarado en Marca4 CL y en el ajo.
- **Reseñas propias** (Judge.me) y la cuenta de anuncios: qué ganó ya es research pagado.

## 4. Cómo entra al spine

El dato propio **corrige** lo que dijeron los prompts y el corpus público: si la encuesta contradice al
foro, gana la encuesta (y se anota la contradicción). Cada hallazgo entra con su etiqueta
(verificado / hipótesis / falta) y, si es cita, con sus seis campos (`04`).

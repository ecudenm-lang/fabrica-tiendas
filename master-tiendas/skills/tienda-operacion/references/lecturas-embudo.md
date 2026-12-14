# Lecturas de embudo y de creativos (cómo se lee una cuenta de verdad)

Tres niveles, de lo diario a lo profundo. Lo diario está en `SKILL.md` (rutina); aquí el método y los scripts.

## 1. Embudo por destino (diario/semanal)

Pregunta: ¿la PDP o el advertorial convierten la visita? Se mide en dos fuentes y se cruzan:

| tramo | fuente |
|---|---|
| clic → visita (LPV/clic) y visita → PDP (VC/LPV) | hub / Growth Guide (`bz_ads_daily`: `link_clicks`, `landing_page_views`, `content_views`) |
| sesiones → ATC → checkout → compra por landing y por utm | ShopifyQL (`FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout GROUP BY landing_page_path`) |
| paso landing → PDP, scroll, quickbacks | Clarity (`tienda-medicion/references/clarity.md`) |

Scripts ShopifyQL (`scripts/lecturas/informe_creativos/`, todos usan `_vs.token()` de la tienda):
`_embudo_sitio.py` (semana a semana, tráfico social + ventas), `_shopify_landing2.py` (top 60 landings
+ semana + referrer), `_shopify_utm.py`/`_shopify_utm2.py`/`_shopify_utm3.py` (sesiones por
`utm_campaign`/`utm_content`/nombre de anuncio). `q.py` + `fila()` de `scripts/profit/` imprime una
fila `sesiones · ATC% · chk% · compra%`. ShopifyQL responde THROTTLED: los scripts esperan 30 s.

Lecturas que ya enseñaron algo (Marca1):
- 20-oct: el #105 por adv-pared convierte **4,3 %** de las visitas vs 0,52 % la PDP.
- La caída de ATC de octubre fue de **MEZCLA** (#72 y #101 metían clic barato), no la PDP rota.
  Antes de culpar a la página, mirar qué anuncios cambiaron el tráfico.
- #118/#119 en la PDP: rebote 72 %, 31 s, 1 % de ATC → se movieron a una landing (`/pages/adv-edad`).
- En México ganan las imágenes; el checkout no tiene OXXO (nunca lo tuvo).
- Ventas reales Shopify por utm (misma visita) = 81 % de Meta (15-oct). En Marca2, Meta ≈ 2× lo real.

## 2. Informe de creativos de una cuenta (cuando se pide «qué está funcionando»)

Hecho el 15-oct-2026 para PANDA 7 (69 videos por Scribe + 65 imágenes, cruzado con compras de Meta
y de Shopify). Orden de los scripts (`scripts/lecturas/informe_creativos/`; se corren en una carpeta de
trabajo, cada uno deja un JSON que lee el siguiente):

1. `_inventario.py vida|mes|semana|ads` → insights por anuncio (`_ins_vida.json`, `_ins_mes.json`,
   `_ins_semana.json`) y anuncios con creativo (`_ads.json`).
2. `_creativos.py` → creativos de los anuncios con datos (`_ads_ajo.json`). Filtra campañas por
   `created_time` ≥ una fecha en `_campaigns.json` (**POR CONFIRMAR:** ese archivo se bajó a mano:
   `GET act_<id>/campaigns?fields=id,name,created_time`).
3. `_grupos.py` (videos que comparten anuncio → grupo) · `_imagenes.py` (imágenes por `image_hash`, baja cada imagen).
4. `_baja_scribe.py` → baja un video por grupo y lo transcribe con ElevenLabs Scribe (`ELEVENLABS_API_KEY`).
   Videos de página se bajan con token de PÁGINA.
5. `_tags.py` → etiqueta cada creativo (formato, ángulo, subavatar, fase) → `_tabla.json`.
6. `_shopify_utm*.py` → sesiones y compras de Shopify por utm; `_real.py` → ventas **reales** por
   creativo y por destino; `_destinos.py` / `_destinos_real.py` → por página de destino (incluye el
   `redirect` de `/discount/`).
7. `_tiempo.py` (semana a semana por creativo) · `_subavatares.py` (asigna cada creativo a un
   subavatar y junta Meta + Shopify + país + edad/sexo + Zigpoll) · `_pedidos.py` (precio pagado,
   moneda, unidades y códigos por pedido: ver cambios de oferta).
8. `_analisis_paginas.md` = ejemplo de la auditoría de las 25 landings (qué dice cada una, qué está roto).

Salida: artifact con ganadores por formato y subavatar. Hallazgos de aquel informe: los ganadores
de video eran de may-jul y vendían sobre todo en EE. UU.; en México ganan las imágenes; la «caída»
de agosto fue el corte de países (la ONE CBO compraba en MX+US+PR+CL+ES hasta el 6-ago).

## 3. Historia de la tienda (cuando la pregunta es «por qué cayó»)

23-oct-2026, Marca1 mayo → octubre (`scripts/lecturas/historia_tienda/`):
`bajar.py` (todos los pedidos), `meta_sem.py` / `ads_hist.py` (Meta por día/semana/país/anuncio),
`etapas.py` (tabla por etapa: CPA, MER, $/bolsa), `cruce.py <países>` (Meta contra Shopify por semana
y país), `ses.py` / `lp_ago.py` / `land.py` (embudo de Shopify y landings), `an_ads.py` / `an_pl.py`
(anuncios y ubicaciones), `precio.py` / `mx.py` / `sem.py` / `mayo.py` (cortes), `otras.py` (otras
cuentas que gastaron en la tienda), `tienda.py` (temas y productos con fechas: qué cambió cuándo).

Método que funcionó:
- Partir la historia en **etapas** por cambios reales (oferta, países, destino) y medir cada una con
  **MER** (ventas Shopify ÷ gasto) y **$/unidad**, no con el ROAS de Meta.
- Un cambio de oferta puede cambiar precio por conversión: el 1+1 bajó el CPA 23 % y el $/bolsa 22 %
  → MER igual. No es una mejora si el MER no se mueve.
- Buscar el día exacto en que un destino absorbió el tráfico (13-ago: adv-coag, ATC del píxel de 19 % a 5,6 % en un día).
- Revisar si hay gasto en OTRAS cuentas que el token no ve (mayo venía de otra cuenta).

## 4. Fatiga y saturación (para la regla de pausar)

Frecuencia alta + CPMR bajo + ROAS bajo, las tres a la vez (`modelo-one-cbo.md`). En el hub: semáforo
de adsets y panel «Decisiones del día». Spain llegó a frecuencia 4,31 en 30 días por solapar 31 adsets
sobre el mismo público: la salida fue campaña nueva con público fresco, no pausar a ciegas.

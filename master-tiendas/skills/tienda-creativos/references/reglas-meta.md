# Reglas de la casa para Meta (nombres, público, páginas, rechazos, errores)

Fuentes: `D:\CarpetaAnterior\CLAUDE.md` §1-§2 y §5, `ARCHIVO_AJO_UK_OPERACION.md` §6.6bis-quater,
`ARCHIVO_MARCA1.md`, `ARCHIVO_MARCA2.md` y las memorias `feedback-*` citadas con su fecha.

## Estructura

- **Siempre CBO, nunca ABO.** «30 por batch» = una CBO con presupuesto 30 × número de adsets, adsets
  sin presupuesto propio (03-nov: las canciones AR salieron en ABO y hubo que rehacerlas de madrugada).
- **One-CBO**: el presupuesto está en la campaña y Facebook reparte. No se mueve presupuesto entre
  adsets. Palancas: lanzar batches nuevos (adsets NUEVOS dentro de la misma CBO, nunca editar el
  viejo) y pausar lo saturado + caro + que no convierte. Nunca apagar solo por ROAS bajo. Un batch
  sin gasto no perdió: no jugó.
- **Un batch = un adset.** Solo se parte por género o por CBO distinta. Dentro del adset cambia UNA
  cosa (la imagen o el video); el copy es uno por adset (2 textos + 2 títulos por `asset_feed_spec`).
  Una tanda de 3 videos del mismo formato = UN batch (usuario 05-oct: «si es 1»).
- Imágenes = marksman (varios ángulos). Videos = sniper (un ángulo, varios hooks). Shotgun prohibido.
- Cada creativo le habla a UN sub-avatar y la imagen deja claro a quién (señal visual del avatar) y
  qué transmite (memoria `feedback-creativos-avatar-visible`, 09-ago).
- Lo de hombres va a la CBO de hombres (Marca2). Lo de oferta/Cyber/código va a la RT (Marca2: «todo
  lo Cyber a RT», 04-oct; Marca1: BOFU en `RT | BOFU AJO10 | MX`).
- **Respetar la landing que dice la tarjeta**; tarjeta sin destino → PDP directa (Marca2: CORE + PDP).
  Tarjeta en «launch ad» se lanza tal cual.

## Arranque y encendido

- Batches nuevos arrancan **06:00 hora de la cuenta del día siguiente** con `start_time` (Marca1
  usó 06:30 Chile hasta oct; DLG usa 06:00 México). Si el usuario dice «que parta ahora», `start_time`
  = ahora.
- **«Lanza» = crear Y encender de una** (11-nov: «prende siempre no más cuando lancemos»). El preview va
  en el informe.
- **Lo que se sube por API se enciende por API.** Orden: campaña → adsets → anuncios. Activar el padre
  no activa a los hijos. `start_time` puesto no lanza nada antes de hora.

## Nombres (lo que hay en cada cuenta HOY)

| marca / carril | adset | anuncio | utm |
|---|---|---|---|
| Marca1 MX | `BATCH #NN \| EXT AJO \| FORMATO \| ÁNGULO` | `VTNN - formato - HOOK - PDP\|ADV - C1H1 \| <archivo>` | `utm_source=meta&utm_medium=paid&utm_campaign=pdp\|adv&utm_content=bNN-<slug>-<destino>` |
| Marca2 Chile (Thomas) | `DD/MM - Batch#NNN - Nivel → Nivel \| ángulo (formato)` | `Vid1 - Nivel \| <archivo>` / `Img1 - Nivel \| <archivo>` | `utm_source=facebook&utm_medium=paid&utm_campaign=marca2_bNNN&utm_content=vid1` (imágenes: `img1_bNNN`) |
| Marca2 Chile (Estratega) | `MARCA2__SALES__PUR__WEBSITE__7DC1DV__W18+__BROAD__AD12__CONCEPTO__DDMMAA` | `página__tipo__archivo__dimensiones__slug copy__slug destino__fecha` | ver `variantes/nativos_estratega/FICHAS.md` |
| Marca2 AR | `Vid1 - <nivel> \| <archivo.mp4>` | | `utm_campaign=marca2_ar_b<N>&utm_content=<archivo>` |
| ajo UK | `BATCH{n} - {avatar} - {ángulo}` | SOLO el formato (nota / pizarra / grabado / rayosX), para agrupar por formato sobre todos los adsets | |

Reglas comunes:
- **El nombre del anuncio lleva el NOMBRE DEL ARCHIVO** (Marca2, 01-oct: para hallarlo en Drive).
- El número de batch va en el nombre del adset y es el mismo que el de la tarjeta de ClickUp y el del
  hub. **La numeración es por cuenta/lista**, no global, y hay números del equipo intercalados: antes de
  crear, verificar el siguiente libre en ClickUp Y en Meta. Un número que ya se usó en una utm no se
  reusa (#79/#80 de Marca1).
- La convención de Estratega solo para lo de Estratega.
- Plantilla de UTM de la marca: `marca.json → utm.plantilla`.

## Público

- Advantage+ audience ON con edad y sexo como **sugerencia** (`targeting_automation.advantage_audience=1`
  + `individual_setting {age:1, gender:1}`), 18-65, país con `home/recent/frequently_in`. Marca1 lo
  adoptó desde el #101 (16-oct). Marca2 AR y la Zombie de Marca1 van con Advantage+ OFF (a respetar
  lo que ya tiene la cuenta: copiar del adset de referencia cuando se cuelga de una CBO existente).
- **Mejoras de creativo de Meta: siempre OPT_OUT** (`advantage_plus_creative`, `biz_ai`,
  `carousel_to_video`). En Estratega se verificaron las 83 features en OPT_OUT.
- Atribución 7d clic / 1d vista (+1d vista de video en videos de Marca2).

## Páginas por destino (cada marca tiene su par página ↔ IG)

| marca | a PDP | a advertorial | oferta / BOF |
|---|---|---|---|
| Marca2 Chile | Marca2 `123456789012345` + IG `12345678901234567` | **Mi Camino al Bienestar** `123456789012345` + IG **Marca2 World `12345678901234567`** (no el de Marca2) | Marca2 |
| Marca2 hombres | «El Camino del Hombre Sano» `1234567890123456` + IG `12345678901234567` | | |
| Marca2 Estratega | «Nosotras y La Hinchazón» `1234567890123456` | | |
| Marca1 MX | «Comunidad de apoyo a la presión arterial» `123456789012345` (sin IG) para nativos y advertoriales | Comunidad | **Marca1 `123456789012345` + IG `12345678901234567`** (12-nov: oferta con marca y código = página de marca) |
| Marca2 AR | «La Ruta del Bienestar» `1234567890123456` | | |

Desde el 16-oct algunas de Marca2 a PDP también van con Mi Camino: lo dice el usuario por batch. Si no
está claro el tipo de pieza, preguntar qué página. En el plugin estos ids viven en
`marca.json → meta.pagina_pdp / pagina_advertorial / instagram`.

## Qué rechaza Meta (medido, 25-ago, ajo UK + canela)

- **Nunca un SÍNTOMA en la pieza** (desmayo, niebla mental, mareo, insomnio, ansiedad como estado).
- **Nunca una INCAPACIDAD** (no puede conducir, trabajar, bajas).
- **Nunca una CONSECUENCIA GRAVE nombrada** (ictus, infarto, diálisis).
- **Nunca afirmar que el producto ACTÚA sobre el cuerpo** («destraba / abre / repara»). «Is studied
  against» pasa.
- **Sí pasan**: cifras (158/101), tensiómetros, medicación nombrada, método, conducta, garantía.
- Para aislar copy vs imagen: el copy es uno por adset; si caen 4 de 4 es el copy, si cae 1 de 4 es la
  imagen de esa pieza.
- **Rechazado se queda rechazado**: no se pide revisión, no se apela, no se relanza el mismo anuncio
  (11-nov, B31 Marca2 AR: «cuando se rechaza se rechaza no más»). Se avisa y se sigue con otro creativo.
- Compliance es contexto, no mandato: el usuario lo maneja; el material va EN BRUTO (memoria
  `feedback-guiones-sin-compliance`). Esta lista sirve para leer un rechazo, no para recortar copy.

## Errores y cupos de la Graph API

| error | qué es | qué hacer |
|---|---|---|
| **#1870194** en Ads Manager («Actualiza la segmentación por lugar…») | validación de la INTERFAZ sobre adsets creados por API con `location_types` | no tiene arreglo desde la UI: se enciende por API (`--activar`) o con `ads_activate_entity` del MCP |
| **(#4) Application request limit reached** | tope de la APP GrowthGuide (hub + lanzadores Marca1 + Marca2 comparten app); puede tardar mucho | respaldo probado 23-oct: el MCP **`meta-ads-local`** (otra app, otro contador) crea adsets, anuncios con `asset_feed_spec`, previews y activa |
| `code 17 User request limit` | tope del usuario tras muchas escrituras | pasa en ~1 min; los lanzadores esperan 60 s y reintentan |
| `(#613)` | 1 escritura cada 30 s sobre el mismo anuncio | esperar; los lanzadores reintentan |
| 429 / 500 / 503 | transitorio | reintento con techo (5 en `post`, 4 en subida con 3 min de espera) |

- **El cupo es por app × cuenta**: `60 + 400 × anuncios activos` por hora en tier estándar; cuentas con
  poco gasto tienen mucho menos (UK-ADC37 tardó 36 min en recuperar; campana1, 2 min).
- **Leer por el MCP `meta-ads-local`, escribir por nuestros scripts.** Las auditorías y los insights
  paginados son los que se comen el cupo; subir un anuncio son 3 llamadas.
- Antes de una carga grande: [`scripts/meta/cupo.py`](../scripts/meta/cupo.py) lee la cabecera
  `X-Business-Use-Case-Usage` (`call_count` %, `estimated_time_to_regain_access`); `--espera` bloquea
  con techo de 45 min. Pausar el cron del hub (`bz-sync`) antes de cargas grandes.

## Links con código de descuento (Shopify)

`/discount/CÓDIGO?redirect=…`: el 302 conserva SOLO el path de `redirect` y le pega los parámetros
de la URL de AFUERA. Las utm dentro de `redirect` SE PIERDEN. Correcto:
`https://<dominio>/discount/AJO10?redirect=%2Fproducts%2F<handle>&utm_source=meta&…` (probado con curl
12-oct). `variantes/bof_descuento/_lanza.py` y `_lanza_dlg_buenfin.py` ya lo arman bien.

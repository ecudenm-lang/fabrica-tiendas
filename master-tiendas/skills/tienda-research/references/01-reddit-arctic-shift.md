# 01 · Reddit con Arctic Shift (volcar comunidades, no buscar frases)

Fuente: `metodo-research-a-spine.md` FASE 1 (20-ago-2026), `ARCHIVO_AJO_CANELA.md` (líneas ~860-875),
scripts `scripts/reddit/`. Costo: **$0** (API pública, sin cuenta).

## La decisión que lo cambia todo

**No se buscan frases: se vuelcan comunidades enteras y se clasifica en local.** Buscar una frase que
uno escribió devuelve exactamente eso y se cuenta como dato: es medir la propia hipótesis. Pasó en el
ajo UK: un sub-avatar salía el más grande y medido sin sesgo era el más chico de nueve.

## La herramienta

| | |
|---|---|
| PullPush | responde **429 casi siempre**. Descartado (16 de 33 consultas en 5 horas con `voc_enfermedad_uk.py`) |
| Reddit directo | **403** a cualquier IP que no sea navegador. Descartado |
| **Arctic Shift** | `https://arctic-shift.photon-reddit.com/api/{posts,comments}/search` · **100 registros cada 3-4 s** |

Contrato de la API (lo que hay que saber):
- **No acepta texto libre en todo Reddit**: `?q=` da `Unknown query parameter`. Exige `subreddit` o `author`.
- `subreddit=X&body=Y` (texto dentro de un sub) da `422 Timeout. Maybe slow down a bit`. No se usa.
- Volcar sí va rápido: `?subreddit=X&limit=100&sort=desc`, paginando con `before=<created_utc del último>`.
- `422` = «vas rápido»: se espera y se reintenta (el script espera 8 s × intento, techo 4 intentos).

## Paso a paso

1. **Elegir comunidades de la CONDICIÓN** (no del producto). Buscar como nombre de subreddit el nombre
   clínico y el coloquial de la condición, el fármaco de referencia y la métrica (`r/<condición>`,
   `r/<fármaco>`, `r/<síntoma>`). **Sondear cada una con `limit=10`**: si devuelve menos de 10 posts, está
   muerta. Las generalistas del país (r/AskUK, r/NHS…) rinden casi cero: 1 texto útil de 2.000 pedidos.
   No volcarlas. La comunidad del propio mecanismo o categoría (en el ajo, r/Cholesterol) va **aparte**:
   si entra a la arena, infla su capa (salió 17,8 % cuando era 2 %).
2. **Editar las constantes de `scripts/reddit/voc_reddit_arctic.py`** (marcadas `# MARCA:`):
   - `RAW` → carpeta `tiendas/<slug>/research/raw`.
   - `SUBS` → `(subreddit, tope, exige_tema)`. Tope alto en las de la condición: **30.000** (con 6.000 a ojo
     ninguna se agotó y los comentarios llegaban a dos meses y medio). `exige_tema=True` solo para
     generalistas.
   - `UK` → **el marcador de país** (renombrar; se etiqueta, no se filtra).
   - `TEMA` → léxico de la condición + fármacos (filtro de las generalistas y red de seguridad).
   - `CAPAS` → clasificación provisoria en vivo (la medición seria se hace después con `capas_final.py`).
3. **Lanzar con log** (regla de la casa: `python -u` y redirigido):
   ```
   cd <carpeta de la marca>
   python -u <plugin>\skills\tienda-research\scripts\reddit\voc_reddit_arctic.py > raw\_arctic.log 2>&1
   ```
   Reanuda solo: guarda `raw/voc_arctic.json` y el cursor por flujo en `raw/voc_arctic_estado.json` cada
   página de 100. Si se corta, se vuelve a lanzar igual.
4. **Esperar sin mirar fechas de archivo**: `python scripts/reddit/espera_arctic.py` revisa cada 60 s si el
   proceso sigue vivo (busca `voc_reddit_arctic` en la línea de comando con PowerShell/CIM), avisa si se
   atasca 12 minutos y al terminar imprime totales, % con marcador de país y reparto por capa y por sub.
   **Ojo:** tiene la ruta `S` del ajo escrita a mano; cambiarla.
5. **Medir qué % del corpus lleva marcador de país.** En el ajo UK fue **2,6 %**: sirve para lenguaje y
   objeciones, **no** para dimensionar el peso de cada capa en ese país. Decirlo así en el spine.

Salida (`raw/voc_arctic.json`), un registro por texto:
`{id, sub, tipo: posts|comments, capa, creado (created_utc), score, uk (bool marcador), tema (bool), texto}`.
Texto mínimo 60 caracteres; descarta `[deleted]`/`[removed]`; dedup por `id`.

Volumen de referencia: ajo UK = **75.919 textos** de Reddit (r/bloodpressure, r/hypertension,
r/Cholesterol, r/statins, r/highbloodpressure); primera pasada 26.851.

## Alternativa por palabra clave: `reddit_free.py` (más chico, más sesgado)

`scripts/reddit/reddit_free.py` busca **posts por keyword dentro de cada sub** y baja los comentarios de
cada post por `link_id`. Escribe el mismo formato que el actor de Apify `trudax/reddit-scraper-lite`
(`dataType`, `communityName`, `title`, `body`, `score`…), así que sirve de reemplazo gratis de ese actor.
Con él se sacó el primer corpus del ajo UK (`voc_reddit.json`: 166 posts + 907 comentarios, $0, 14-ago).

```
python reddit_free.py --subs hypertension bloodpressure --queries "aged garlic" "blood pressure supplement" ^
       --posts-per-query 15 --comments-per-post 25 --min-chars 60 --out raw\voc_reddit.json
```

Úsalo para una primera lectura o para lenguaje; **para dimensionar capas, volcado** (arriba).

## Trampas (todas pasaron, con su arreglo)

| trampa | qué costó | arreglo (ya en el script) |
|---|---|---|
| reintento sin techo ante 429 | 10 min por consulta para traer cero | techo de 4 reintentos con espera creciente (el método pide además respetar `Retry-After`; el script no lo lee) |
| no apuntar lo intentado | una consulta vacía se repetía en cada arranque | lista de intentadas / estado persistido aparte |
| lanzar sin log | 18 minutos a ciegas, dos veces | `python -u` + `> log 2>&1` |
| escritura no atómica | el corpus de decenas de MB en riesgo | escribir a `.tmp` y `os.replace` |
| `os.replace` en Windows | `WinError 5` si otro proceso tiene el destino abierto: mató el scrape a los 24 min | reintentos y, si sigue bloqueado, escribir encima (`guarda()`) |
| dos procesos leyendo el mismo JSON | el bloqueo de arriba | analizar sobre una **copia** (`capas_final.py` y `analiza_capas.py` aceptan la ruta como argumento) |
| matar `python` en bloque | se lleva los scrapes en curso | matar por línea de comando |

## Mercados que no hablan inglés

Reddit pierde peso (sondear igual las comunidades en el idioma, sin esperar decenas de miles). Sube
YouTube (comentarios), el marketplace local, TikTok y los grupos/foros locales. La arena neutral se arma
con los comentarios de YouTube de la condición (`02-apify-fuentes.md`). En Marca4 Chile: YouTube
**no** fue arena chilena (28 de 407 comentarios con marcador chileno); TikTok de ópticas y oftalmólogos
chilenos sí (230 con marcador de 3.278).

## Hueco conocido

El registro no guarda el **permalink** ni el `link_id` de los comentarios, así que la «regla de la cita»
(link exacto al hilo) no sale gratis de este volcado. POR CONFIRMAR: agregar `permalink`/`link_id` al
`todo.append(...)` en la próxima corrida.

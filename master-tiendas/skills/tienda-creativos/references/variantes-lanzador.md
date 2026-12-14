# Variantes del lanzador (cuándo usar cada una)

Todas comparten la receta de [lanzamiento-meta.md](lanzamiento-meta.md): adset de compra con píxel,
creativo con `asset_feed_spec` y mejoras OPT_OUT, todo en PAUSED, ids guardados tras cada paso y
`--activar` por API. Lo que cambia es la fuente, el destino o la cuenta. Todas leen `META_TOKEN` del
entorno. Están copiadas tal cual (ids de cuenta incluidos, ver INVENTARIO) para servir de molde.

| caso | script (en `scripts/meta/variantes/`) | qué tiene de distinto |
|---|---|---|
| videos Marca1 MX | `videos_mx_marca1/_lanza.py` + `_PLAN.json` | mismo esqueleto que `lanza_videos.py`: México sin género, flag `publico_sugerencias` en el adset (Advantage+ con edad/sexo como sugerencia, desde el #101), página sin IG, `utm_campaign` por adset (`pdp`/`adv`) y `utm_content` explícito por anuncio (`ad.utm`). Flags idénticos (`--seco/--sube/crea/--previews/--activar`, `--recrea B105`). Fue el lanzador de #78-#143 en PANDA 7 |
| estáticas a UNA CBO | `estaticas_una_cbo/_lanza_cyber.py`, `_lanza_estaticas_sep.py` | antecesores del canónico: una CBO, una página y un destino fijos en constantes. Cyber 04-oct: «todo lo Cyber directo a la PDP y a la RT» |
| **BOF con código de descuento** | `bof_descuento/_lanza.py` + `_PLAN.json` (`_codigo`, `_landing`, `_start`) | link `/discount/<CÓDIGO>?redirect=<PDP>&utm…` (utm AFUERA del redirect), `link_description` «Código X aplicado al hacer clic». Marca1 #85-#90 (AJO10) |
| RT de BOF ganadores | `bof_descuento/_lanza_rt.py` | saca los BOF que convirtieron (≥2 compras y ROAS ≥2) a una CBO RT nueva **reusando el MISMO `creative_id`** (mismo post: conserva prueba social); `--activar` enciende campaña → adsets → anuncios y apaga los de origen |
| editar la oferta de anuncios vivos | `bof_descuento/_edita_799.py` | cambia precio en imágenes (nano, ver estaticos.md) y copy, crea creativo NUEVO y se lo asigna a los MISMOS anuncios (el anuncio queda PAUSED: hay que reactivar). 25-oct, $699→$799 |
| promo con fecha (Día de Muertos) | `bof_descuento/_lanza_b142.py` | adset con `start_time` Y `end_time` (corre solo 1-2 nov CDMX), `--verifica` compara la cuenta contra lo local, `--activar` no toca nada más de la campaña |
| BOF Marca4 | `bof_descuento/marca4/_lanza_cbo_cl.py` (base) + `_lanza_bof_cl.py` | campaña One-CBO nueva calculando las 06:00 desde la cabecera `Date` de Graph + `timezone_offset_hours_utc` (el reloj local dio mal una vez), vigila el cupo, Advantage+ OFF, imagen por multipart `filename`, link con VISION10 |
| **nativos de Estratega** (Marca2) | `nativos_estratega/_arma_plan.py` → `_PLAN.json` → `_lanza_nativos.py` + `FICHAS.md` | el copy llega pegado del Notion de Estratega (4 hooks + 1 cuerpo + 3 headlines por `copy_ADNN.md`); `_arma_plan.py` arma 4 textos (hook N + cuerpo) × 3 títulos por anuncio y una imagen por anuncio; CBO propia, página «Nosotras y La Hinchazón», convención de nombres de Estratega. Ojo: Meta no interpreta markdown (los `**` se quitan) |
| nativos de foto en cuenta nueva | `nativos_dlg/_lanza_dlg.py` | arma el plan desde un BACKUP de anuncios (mismas fotos/copy/destino) para calentar una cuenta; crea campaña CBO nueva; extras `--recrea`, `--ajusta` (lleva a la cuenta presupuesto y start de las constantes) y `--verifica` (lee cada anuncio y compara con el plan y el tamaño de la foto) |
| **copiar campañas entre cuentas** | `copia_entre_cuentas/_copia_cuenta.py <TAG>` (+ `--activar`, `--presupuesto N`) | copia los anuncios ACTIVOS de una campaña a otra cuenta: re-sube videos desde el source de Meta y copia imágenes (`adimages copy_from`), rehace el creativo igual; los posts sin `object_story_spec` reusan el `object_story_id` (conservan prueba social). Copia targeting, atribución, píxel, `bid_amount` (COST_CAP de la Zombie). Trabajos en el dict `TRABAJOS`. Usado 05-nov al cerrar PANDA CL (PANDA 7 → DLG y PANDA 5) |
| arranque a una hora en otra zona | `_arranque_6am.py`, `_relanza_6am.py`, `_campanas_on_off.py` | `start_time` en adsets ya creados (Meta no lo acepta si ya entregaron → se relanza campaña nueva reusando `creative_id`); on/off a nivel campaña con log, pensado para una tarea programada de Windows |
| **batch suelto colgado de una CBO existente** | `copia_entre_cuentas/_lanza_dlg_164.py` (video), `_lanza_dlg_buenfin.py` (estáticos BOF) | el adset NUEVO copia `targeting/promoted_object/attribution_spec/optimization_goal` de un **adset de referencia** de esa CBO (`ADSET_REF`) en vez de escribirlos: así se respeta lo que la cuenta ya tiene. Es la forma de lanzar en DLG - MX desde el 07-nov. Buen Fin: página Marca1 + `--repagina` |
| misma tanda en varias cuentas | `multi_cuenta_ar/_lanza_canciones_ar.py` (base) + `_lanza_canciones_madrid.py <M4\|M2\|C4> --sube / --presupuesto N / --activar [--start ISO] [--fecha DD/MM]` + `_lanza_c4_1111.py` | importa el lanzador base como módulo `L` y le cambia `ACT`, `META`, `SALIDA`: mismos videos, copies, públicos y página en otra cuenta. Sin `--start` arranca al encender |
| campaña nueva desde cero | `campana_nueva/_lanza_presale.py` (Marca2 presale, 1 adset × 9 imágenes), `campana_nueva/lanza_one_cbo_ajo_uk.py` (16 adsets × 4 anuncios) | crean la campaña OUTCOME_SALES con `daily_budget` en la campaña, LOWEST_COST_WITHOUT_CAP, y `--activar` enciende campaña → adsets → anuncios. Ajo UK: nombre del anuncio = solo el formato |
| primera ola AR | `multi_cuenta_ar/_lanza_marca2_ar.py` | estáticas en cuenta nueva, Advantage+ OFF, mujeres 25-65 |

## Lo que NO es lanzamiento (y dónde vive)

- **Pasar a la Zombie** (mismo `creative_id`, adset COST_CAP por anuncio, pausa el origen) y bajar el
  techo de la Zombie: `D:\apify\marca1\zombie\_pasa_zombie.py`, `_baja_bid.py`,
  `D:\apify\marca2\nativos_estratega\_pasa_zombie.py`. Es operación diaria → skill `tienda-operacion`.
- Separar una CBO por género (`_separa_genero_c4.py`) y pasar de ABO a CBO (`_cbo_canciones_ar.py`):
  operación, mismo criterio.

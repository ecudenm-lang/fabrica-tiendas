# Copiar campañas activas a otra cuenta publicitaria

Para cuando una cuenta se cae o se cierra, o para calentar una cuenta nueva con lo que ya funciona.
Hecho el 05-nov-2026: activos de la ONE CBO | MX de Marca1 (PANDA 7) a PANDA 5 y a DLG - MX
(ONE, RT y Zombie top 10). Al día siguiente cerró el BM PANDA CL y DLG quedó como única cuenta.

Scripts en `scripts/copia-cuentas/` (originales `D:\apify\marca1\lanzamiento_panda5\`):

| script | qué hace |
|---|---|
| `_copia_cuenta.py <TAG>` | **el genérico** (generaliza `_copia_a_panda5.py`). Copia los anuncios ACTIVOS de una campaña a una campaña NUEVA en otra cuenta. `TRABAJOS` define cada TAG: `destino`, `origen` (campaña), `nombre`, `presupuesto` (USD/día), `bid` (`LOWEST_COST_WITHOUT_CAP` o `COST_CAP`) y opcional `solo_adsets` |
| `_copia_cuenta.py <TAG> --activar` | enciende campaña → adsets → anuncios |
| `_copia_cuenta.py <TAG> --presupuesto N` | cambia el presupuesto diario de la campaña creada |
| `_relanza_6am.py` | cuando hay que cambiar la hora de arranque de algo ya creado: pausa la campaña y crea una NUEVA con `start_time` en cada adset, reusando los `creative_id` ya creados en esa cuenta |
| `_arranque_6am.py` | intenta poner `start_time` en adsets existentes e imprime los que Meta no acepta |
| `_campanas_on_off.py --pausa / --enciende` | pausa o enciende a nivel campaña una lista de campañas; log `_log_on_off.txt`. Se usó desde una tarea programada de Windows («Marca1_enciende_6am_MX») |

## Cómo copia (lo que hay que saber)

- **Fuente congelada**: la primera corrida guarda los anuncios activos en `_FUENTE_<TAG>.json`; las
  siguientes leen eso (resumible y estable aunque la cuenta de origen cambie). Ids en `_IDS_<TAG>.json`.
- **Videos**: se re-suben a la cuenta destino desde el `source` de Meta (`advideos` con `file_url`,
  host `graph-video.facebook.com`) y se espera `video_status = ready`. **Imágenes**: `adimages` con
  `copy_from {source_account_id, hash}`.
- **Creativo**: se rehace igual (`object_story_spec` + `asset_feed_spec` + `degrees_of_freedom_spec` +
  `url_tags`). Si el anuncio no tiene `object_story_spec` (post existente), se **reusa el mismo post**
  (`object_story_id` = `effective_object_story_id`) → conserva la prueba social.
- **Adset**: mismos nombre, targeting, atribución, optimización y píxel (`PURCHASE`); `bid_amount`
  solo en COST_CAP. Se quita `age_range` y **se quitan los públicos personalizados** (son de la cuenta de origen).
- Reintentos: si el DOF completo es rechazado, va con el mínimo (`advantage_plus_creative` y `biz_ai`
  OPT_OUT); si el IG es rechazado, sin `instagram_user_id`. Fallos por anuncio quedan en `fallos`.

## Trampas (05-nov)

- **Meta no deja editar `start_time` de un adset cuya hora ya pasó** (subcode 1487057, aunque tenga
  $0). Para «que arranquen a las 6 am de México» se relanzaron como campañas nuevas (`_relanza_6am.py`)
  y las primeras quedaron pausadas (no se borran). Mejor: crear desde el principio con `start_time`.
- Una cuenta puede no salir en `me/adaccounts` y sí en `<BM>/owned_ad_accounts` (PANDA 5): el token la
  maneja igual. El MCP `meta-ads-local` no la veía hasta que el usuario le dio acceso.
- Página e IG: la página tiene que poder anunciar en la cuenta destino. En DLG los estáticos de oferta/código
  van con la página Marca1 `123456789012345`, no con Comunidad (regla del usuario).
- Zona horaria: PANDA 5 está en America/Santiago; `09:00 -0300` = 06:00 México. Escribir `start_time` con offset explícito.
- Verificar en vivo al final: campaña, adsets y anuncios ACTIVE, presupuesto y `start_time`.

## Ids escritos dentro (a parametrizar)

`ORIGEN` (cuenta origen) [meta.cuenta], `DLG` y `P5` (cuentas destino), campañas de origen y la
lista `ZOMBIE_TOP10` en `TRABAJOS`, `START` con offset de México. Ver `INVENTARIO.md`.

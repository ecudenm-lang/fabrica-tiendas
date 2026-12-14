# Cambios masivos en el tema (temporada, crisis, campaña)

Dos casos reales con su molde:

- **«Sin plazos» de Marca2 CL (12-nov-2026)**: retrasos por el paro de camioneros → sacar TODO «24/48 h» de la
  tienda sin poner otra fecha, de forma **reversible**.
- **Cyber de Marca2 CL (05-oct-2026)**: llevar el buy box, banners y sellos Cyber a las 12 PDP activas.

Scripts en `scripts/tema_backup_y_masivos/`. Fuente: `ARCHIVO_MARCA2.md`.

## 1 · Molde «sin plazos» (texto en toda la tienda)

| paso | qué | cómo |
|---|---|---|
| 0 | inventario de dónde aparece | lista de claves del tema con el texto → `archivos_con_plazo.json` (28 archivos: las PDP de anuncios y el resto de plantillas de producto, `config/settings_data.json` (barra del carrito `social_proof_text`), `header-group.json`, `templates/index.json`, secciones de garantía, snippets del carrito, páginas de plantilla). POR CONFIRMAR cómo se armó la lista: grep sobre un volcado del tema publicado |
| 1 | ensayo | `python _quita_plazos.py --seco`: recorre cada JSON PARSEADO (`camina()` sobre el árbol, no regex sobre el crudo), aplica `REEMPLAZOS` en orden, imprime cada cambio (diff corto o por frases) y lista los PLAZOS QUE QUEDARÍAN con una regex amplia |
| 2 | publicar | sin `--seco`: `assert not quedan`, respaldo de cada archivo en `backup_<fecha>\clave__con__barras`, PUT con 0,6 s entre archivos, y las páginas por `body_html` |
| 3 | fotos con el texto quemado | `fotos_sin_plazo\edita_badge.py <in> <out>` repinta solo el interior del círculo y escribe el texto nuevo (fuente Outfit) → `python _fotos.py sin_plazo` reemplaza el ARCHIVO en su lugar (`fileUpdate originalSource`): misma posición en la galería y en las páginas que la usan |
| 4 | checkout | el texto en el código de `vt-confianza` → editar `src` y `shopify app deploy --allow-updates` (respaldar el `src` antes) |
| 5 | aviso | `python _aviso_paro.py pon [--seco]`: agrega un aviso solo en la respuesta «Envíos y entrega» de las PDP y en la política de envíos (recuadro + línea), marcado con `data-aviso-paro` para poder quitarlo |
| 6 | volver | `python _restaura.py --seco` y luego sin `--seco`: quita el aviso, restaura tema + páginas (entero o campo a campo si el equipo tocó algo, ver `tema-backup-restauracion.md` §5), fotos (`_fotos.py restaura`) y recuerda el checkout |

Reglas que salieron del caso:
- **Lo que NO se toca** se declara en el docstring: la garantía «te devolvemos en 24 h» y las etiquetas «Formato
  24h» de los contadores; la regex de restos los excluye a propósito (`resto_plazos()`).
- La FAQ con plazos se reemplaza entera por un texto nuevo (`NUEVO_FAQ`), no frase a frase.
- Es TEMPORAL: dejar escrito en `ESTADO.json` cómo volver y con qué backup.
- Correo a los clientes afectados (lista de Klaviyo + estado de envío de Shipit): skill `tienda-klaviyo`;
  credenciales de Shipit solo por env (`SHIPIT_EMAIL`, `SHIPIT_TOKEN`).

## 2 · Molde Cyber (bloque nuevo en N plantillas)

| script | qué hace |
|---|---|
| `_cyber_buybox_todas.py [--seco]` | inserta un bloque `custom_liquid` (`{% render 'marca2-ea3-buybox', variant: 'cyber' %}`) en `main` JUSTO antes del bloque de agregar al carrito, en cada plantilla de la lista que no lo tenga, y cambia un texto viejo («BLACK SALE 2026» → «HASTA 60% OFF»). Respaldo por plantilla `_cyber_<plantilla>_<tema>.json` |
| `_cyber_figma_todas.py [--seco]` | copia TAL CUAL una sección «Cyber» (custom-liquid con script + CSS) desde la plantilla donde está encendida a las demás, cambiando solo el id del sello en el CSS por el de cada plantilla; la enciende si estaba apagada |
| `_cyber_col_precios.py [--seco]` | agrega un setting nuevo a una sección (`precios_cyber`: `handle \| precio \| tachado` por línea) para que la colección muestre la oferta de Kaching; reintenta si la plantilla bota el setting recién creado |
| `_ahorro_real_cyber.py` | parche del script global de `layout/theme.liquid` («Ahorra X% OFF») para que una plantilla fije el % real con `window.__kachingAhorroPct` |

Patrón común: lista explícita de plantillas (las ACTIVAS; la Early con oferta propia queda fuera), trabajar sobre
el tema PUBLICADO (`_cl.tema_main`), `--seco` primero, respaldo por plantilla con el id del tema en el nombre,
reemplazo por bloque/clave en el JSON parseado.

**Antes de una campaña:** casi todo suele existir ya en el tema (lo dejó la agencia del tema, ConvertMate, de un
Cyber anterior, apagado). Buscarlo primero (barra `marca2-ea-bar` en `header-group`, hero, banners de colección,
buy box) y encender/copiar en vez de construir.

**Al terminar la campaña:** apagar los scripts que cambian textos por mes («OFERTA DEL MES DE OCTUBRE») y revisar
los textos con fecha; el checkout con temporizador fijo se oculta solo en `termina_fija`.

## 3 · Generalizar (sprint)

Un `cambio_masivo.py --marca <slug> --plan plan.json [--seco|--publica|--restaura]` con: lista de claves,
reemplazos en orden, prohibidos, exclusiones, páginas y fotos; que escriba original + publicado + manifiesto.

# Correos sueltos y listas armadas desde Shopify

Dos procesos fuera de los 5 flows, los dos de Marca2 Chile (cuenta Klaviyo `KLV028`, la que tiene
conectada el MCP de Klaviyo), 13-nov-2026.

---

## A · Correo suelto con plantilla CODE propia (post compra «nuevo envase»)

Caso: avisar a cada comprador nuevo que su pedido llega con el envase nuevo (Ritual N°1 caramelo /
N°2 clorofila menta). Plantilla Klaviyo `KLV010` (CODE), asunto «Tu pedido fue seleccionado ✨».
**Estado al 17-nov: NO lanzado, espera aprobación** (pendiente confirmar que todo pedido nuevo
sale con el envase nuevo y la misma fórmula).

Pasos que se hicieron:

1. **Imágenes desde los PNG transparentes del envase** (`scripts/correo_suelto/_compone.py`): recorta
   cada PNG a su bbox, arma un **hero 1200×1000** (fondo degradado + elipse + cajas detrás y
   frascos delante con sombra suave) y **dos tarjetas 1200×900** (una por ritual). Todo a 2x del ancho
   del correo (600 px). Corre en la carpeta que tiene `fotos/` con los PNG.
2. **Logos** verde y blanco en PNG.
3. **Subida a Archivos de Shopify** (`scripts/correo_suelto/_sube_imgs.py`): `stagedUploadsCreate`
   → POST multipart → `fileCreate` → espera `fileStatus=READY` → guarda `urls.json` con la URL del
   CDN de Shopify y el id `MediaImage` (resumible: salta lo que ya está). Usa el helper `_cl` de la
   tienda (cambiar por el de `tienda-shopify`).
4. **HTML**: `assets/correo_suelto/email_nuevo_envase_marca2_PLANTILLA.html` con marcadores
   `{{IMG_HERO}}`, `{{IMG_R1}}`, `{{IMG_R2}}`, `{{IMG_LOGO_VERDE}}`, `{{IMG_LOGO_BLANCO}}`; se
   reemplazan con `urls.json` → `email_nuevo_envase_marca2.html` (el FINAL). Lleva franja superior,
   logo, `{% if first_name %}{{ first_name|title }}`, `{% unsubscribe %}`, `{% current_year %}`,
   responsive con clases `.pad/.h1/.col`. El reemplazo de marcadores no quedó en script (inline).
5. **Crear la plantilla** CODE en Klaviyo (`KLV010`). Cómo se creó: POR CONFIRMAR (por la cuenta,
   probablemente el MCP `create_email_template`; por API sería `POST /api/templates/` con
   `editor_type: "CODE"`).
6. **Plan de lanzamiento** (no ejecutado): flow nuevo con trigger «Placed Order» (métrica `KLV022` de
   esa cuenta) → espera 30 min → el correo, en paralelo al post compra activo «NML | Post-Purchase
   Flow» `KLV074`. Crear en draft y encender con OK (`encendido-y-auditoria.md`).

Ojo al cambiar algo temporal de la tienda (p. ej. «sin plazos de entrega» del 12-nov): los correos
de los flows también lo dicen, a veces DENTRO de una imagen (el E1 del post compra de Marca2,
plantilla `KLV047`, seguía con «ENVÍO A TODO CHILE 24/48H» en una franja de imagen, sin tocar).

---

## B · Lista de Klaviyo desde pedidos de Shopify (+ Shipit)

Caso: paro de camioneros, avisar a los clientes con pedido pagado y no enviado. Lista Klaviyo
`KLV005` «PEDIDOS NO ENVIADOS - PARO CAMIONEROS (13-nov)» en `KLV028`.

```bash
python scripts/listas/_no_enviados.py      # Shopify REST: pedidos open unshipped + partial, no cancelados
                                           #   → no_enviados.json / .csv (email, nombre, pedido, fecha, pago, región)
$env:SHIPIT_EMAIL="…"; $env:SHIPIT_TOKEN="…"   # los da el usuario; NO se guardan
python scripts/listas/_cruza_shipit.py     # Shipit API → shipit_envios.json + cruce_shipit.csv (estado por pedido)
python scripts/listas/_csv_combinado.py    # CSV para Klaviyo: Email, First Name, Last Name, estado_envio,
                                           #   pedido, fecha_pedido, courier, tracking, region (copia a ~/Downloads)
```

- Shopify: paginación REST por `since_id`, `fulfillment_status=unshipped` y luego `partial`; se
  descartan `cancelled_at`; email válido por regex.
- Shipit: `https://ejemplo.com`, cabeceras `X-Shipit-Email`,
  `X-Shipit-Access-Token`, `Accept: application/vnd.shipit.v4`. Shipit marca fulfilled en Shopify al
  crear la etiqueta → «no enviado en Shopify» = sin etiqueta. `in_preparation` = etiqueta hecha y
  sin retiro del courier.
- La referencia de Shipit trae prefijos/sufijos (`R-`, `D`, `.1L`): se limpian con regex antes de cruzar.
- `estado_envio`: `sin_etiqueta` | `etiquetado_esperando_retiro` (sirve para segmentar en Klaviyo).
- **La importación a la lista la hizo el usuario a mano** en Klaviyo (3.604 sin etiqueta + 1.026
  esperando retiro). Por MCP existe `bulk_import_profiles` / `add_profiles_to_list`, no usado aquí.
- Fechas escritas a mano en los scripts (`DESDE = '2026-11-05'`, `>= '2026-11-06'`,
  `created_at_min=2026-10-25`): cambiarlas en cada uso.

**Los CSV y JSON que salen tienen datos personales de clientes:** viven en
`tiendas/<slug>/` (o en la carpeta de trabajo), **nunca en el plugin** ni en un repo.

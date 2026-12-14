# Marca2 CL · cambio TEMPORAL «sin plazos» (12-nov-2026)

Por el paro de camioneros se sacó todo «24/48 h» de la tienda (script `D:\apify\marca2\chile\entrega_sin_plazo\_quita_plazos.py`, restauración `_restaura.py`). Tema donde se hizo: 123456789012 «Marca2 evergreen + sticky C/U (preview)». Respaldo leído: `D:/apify/marca2/chile/entrega_sin_plazo/backup_20261112_155629`.

**La PDP base usa la versión NORMAL (con plazos)**: los archivos de `_con_plazos/` reemplazan a los del árbol vivo. En la madre, el plazo es un hueco `{{MARCA_PLAZO_ENTREGA}}` (ver LEEME).

## `templates/product.marca2-pdp-2-1.json`

- `/sections/main/blocks/faq/settings/answer_5`
  - CON plazo: <h4>Envíos y Entrega</h4><p><strong>Plazo de despacho actualizado</strong></p><ul><li><strong>Preparación estándar:</strong> 24 a 48 horas hábiles.</li><li><strong>Preparación prioritaria:</strong> 12 a 24 horas hábiles.</li><li><strong>Tiempo de entrega una vez despachado:</strong> 24 a 48 horas hábiles en zonas principales.</li></ul><p>En regiones o zonas más alejadas, el tiempo de entrega puede variar entre <strong>2 a 5 días hábiles</strong>, dependiendo de la cobertura y operación del transporte.</p><p>Realizamos nuestros despachos a través de <strong>Chilexpress, Starken y FAZT</strong>,
  - SIN plazo: <h4>Envíos y Entrega</h4><p>Envío gratis a todo Chile, de Arica a Punta Arenas. Despachamos con seguimiento y te avisamos por correo cuando sale tu pedido.</p><p>Realizamos nuestros despachos a través de <strong>Chilexpress, Starken y FAZT</strong>, seleccionando la mejor opción disponible según la zona de entrega para asegurar un servicio más rápido y eficiente.</p><p>Además, todos nuestros paquetes son preparados cuidadosamente y van <strong>rotulados como “FRÁGIL”</strong>, para reforzar el cuidado durante el transporte y ayudar a que lleguen en óptimas condiciones.</p><p>Trabajamos constan

**Vivo hoy:** lo publicado el 12-nov + el aviso del PARO DE CAMIONEROS (`_aviso_paro.py pon`) en `/sections/main/blocks/faq/settings/answer_5`; nada más cambió, así que `_con_plazos` = vivo sin el cambio temporal.

## Fuera del árbol de la PDP (globales, también cambiados el 12-nov)

- `config/settings_data.json`
- `sections/cm-v3-garantia.liquid`
- `sections/header-group.json`
- `sections/header-marca2.liquid`
- `sections/pf-edb3953f.liquid`
- `snippets/cart-social_proof_bar.liquid`
- `templates/index.json`
- `templates/page.5-razones-marca2-cyber.json`
- `templates/product.avatar-menopausia.json`
- `templates/product.b12-complex.json`
- `templates/product.bp39-gotas-de-drenaje.json`
- `templates/product.clorofila-ggads.json`
- `templates/product.clorofila-inflamacion.json`
- `templates/product.clorofila-pdpv2.json`
- `templates/product.clorofila.json`
- `templates/product.cm-pdp-pauta.json`
- `templates/product.cm-pdp-v3.json`
- `templates/product.gotas-hombre.json`
- `templates/product.linfatico-ggads-celulitis.json`
- `templates/product.linfatico-ggads-retencion.json`
- `templates/product.linfatico-google-ads.json`
- `templates/product.pack-drenaje-clorofila.json`
- `templates/product.pack-reset-google-ads.json`
- `templates/product.pack-reset.json`
- `templates/product.marca2-early.json`
- `templates/product.marca2-pdp-2-0.json`
- `templates/product.marca2-pdp-2-1-early.json`

Además: 3 fotos principales con el círculo «Envio en 24/48 HRS» → «Envio a todo Chile» (`fotos_sin_plazo\`), y el bloque de checkout `vt-confianza` («Despacho en 24 a 48 horas hábiles» → «Con seguimiento…»).

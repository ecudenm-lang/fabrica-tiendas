# Rebrand completo de un tema (paleta, logo, home, políticas, footer, textos de compra)

El caso completo: **Marca4 sobre el tema de canela/ajo de Marca3 (29-31 ago 2026)**, tema
`merged-theme-6862`. Fuente: `ARCHIVO_MARCA4_CONSTRUCCION.md`. Scripts en `scripts/rebrand/`.
La PDP y su contenido NO son de esta skill: ver `tienda-contenido` y la PDP base en
`D:\FabricaTiendas\master-tiendas\biblioteca\pdp-base\LEEME.md`.

Orden en que se hizo y en que conviene hacerlo:

| # | qué | script | sale |
|---|---|---|---|
| 1 | paleta global del tema | `_rebrand.py` | 35 ajustes de `config/settings_data.json` + esquemas de color |
| 2 | logo, versión blanca y favicon | `_logo.py` → `_sube_logo.py` | 3 PNG en Files + `settings.logo` |
| 3 | home: textos, reseñas, cifras, degradados | `_home.py` | `templates/index.json` |
| 4 | home: colores e imágenes que viven en las secciones, enlace del botón | `_home_vp.py` | `templates/index.json` con aserción |
| 5 | políticas y footer | `_footer_politicas.py` (`--dominio` aparte) | `shopPolicyUpdate` + `sections/footer-group.json` |
| 6 | textos de compra (botón en 2 sitios, «Ahorras» del drawer por locale) | `_pdp_carrito.py` | plantilla + `sections/cart-drawer.liquid` |
| 7 | garantía del drawer (ajuste GLOBAL) | `_drawer_90.py` | `settings_data.json` |
| 8 | logos de pago | `_logos_pago_viejos.py` | snippet `metodos-pago-logos` + sección |
| 9 | caza de restos (color y marca) | censo + aserción (abajo) | 0 restos |

Todo con respaldo previo en `backup_tema\` y `--revertir` donde aplica (ver `tema-backup-restauracion.md`).

## 1 · Paleta (`_rebrand.py`)

- **La paleta sale del ENVASE**, no se elige: el comprador ve el envase en todos los anuncios; si el sitio va de
  otro verde, parece otra marca. Marca4: `#0E5348` principal, `#0A3F36` sombra, `#177A69` hover, `#E8901A`
  acento, tinta `#12211E`, gris `#3A524D`. En `marca.json → identidad.paleta`.
- El script tiene un dict `CAMBIOS` (clave de `settings_data.current` → color) y `ESQUEMAS` (solo los
  `color_schemes` que llevaban un color de otra marca). Imprime cada cambio y sube.
- `python _rebrand.py` / `python _rebrand.py --revertir` (lee `backup_tema\config_settings_data.json`).
- **Ojo**: es el ajuste GLOBAL del tema. Si el tema lo comparten otras marcas/mercados, se rompe lo de ellos
  (el 30-ago se hizo porque el usuario dio por muerta Marca3).

## 2 · Logo (`_logo.py`, `_sube_logo.py`)

- `_logo.py`: 3 direcciones (wordmark / símbolo+palabra / iris) con Higgsfield CLI `nano_banana_2`, sobre
  BLANCO puro (el modelo no da alfa) y sin blanco DENTRO del logo.
- `_sube_logo.py`: recorta al contenido, blanco → transparente **por umbral (244)**, no por `255 - luminancia`
  (una letra verde tiene luminancia ~90 y quedó al 63 % de opacidad, logo lavado). Saca `logo.png`,
  `logo_blanco.png` y `favicon.png` (la inicial sobre cuadrado del color). Sube por `stagedUploadsCreate` →
  POST → `fileCreate`, espera `image.url` y pone `settings.logo = shopify://shop_images/<nombre>` + `logo_width`.
- Si el PUT del `settings_data` da 422 «must be a valid shopify url», ir por `themeFilesUpsert`
  (ver `tema-backup-restauracion.md` §6).

## 3 · Home (`_home.py`, `_home_vp.py`)

- **El home vive en `templates/index.json`**, no en los settings globales: cada sección guarda sus colores,
  imágenes y enlaces. Tras el paso 1 el home seguía con el marrón `#8b4513` (31-ago).
- `pon()` de `_home.py` escribe respetando el TIPO: si el valor actual empieza por `<` es `richtext` → envolver
  en `<p>`; si no, texto plano. Un richtext sin `<p>` da 422 y el motivo está en el CUERPO del 422.
- `_home_vp.py` recorre TODO el árbol de secciones (`recolorea()`) cambiando colores viejos por nuevos (dict
  `COLORES`, en minúsculas Y mayúsculas), cambia imágenes (`IMAGENES`), enlaces (`ENLACES`) y las fotos de
  reseña, valida con `json.loads` y **se niega a publicar** si queda `#8b4513`, `#ef4a65` o `marca3-c`.
- **El fallo caro lo pilló la aserción**: el botón del hero enlazaba a `shopify://products/marca3-canela-…`;
  toda la home embudaba al producto viejo. Hero con el pouch viejo, reseñas sosteniendo el producto viejo,
  «Una softgel al día» en un spray: una foto que contradice el texto es peor que no tener foto.
- Las fotos de reseña del home NO repiten caras de la PDP (la misma cara con dos nombres se nota). Recorte
  `center center`, no `top center`.

## 4 · Políticas y footer (`_footer_politicas.py`)

- Lee `shop.shopPolicies`, respalda en `backup_tema\_politicas_antes.json`, cambia la marca por la tabla `MARCA`
  y escribe con `shopPolicyUpdate`. Footer: textos (`FOOTER_TEXTOS`, p. ej. «Follow Us» → «Síguenos»,
  newsletter en español) + la misma tabla de marca sobre el JSON del footer.
- `--dominio` cambia además correo y URLs (`DOMINIO`). Se dejó para cuando el buzón exista: el correo de las
  políticas es la ÚNICA vía para reclamar la garantía.
- Al final cuenta las menciones que quedan y muestra `shop.name`.
- **La política de privacidad imprime `{{ shop_name }}`** y el **nombre de la tienda no se cambia por API**
  (no hay `shopUpdate`; `PUT /shop.json` → 406). Va al checklist humano: Configuración → Datos de la tienda.
  También sale en la pestaña, los correos y el checkout.
- Dominio nuevo: cambiar el primario arrastra todos los mercados; Shopify deja el viejo redirigiendo, pero **hay
  que re-verificar el dominio en Meta** o la atribución iOS se degrada.

## 5 · Textos de compra (`_pdp_carrito.py`, `_drawer_90.py`)

- El texto del botón vive en **tres** sitios: sticky (`sticky_add_to_cart_*.settings.button_text`), buy box
  (`main.blocks.add_to_cart_*.settings.button_text_override`) y el drawer. Cambiar uno solo deja la página
  diciendo dos cosas.
- `sections/cart-drawer.liquid` lo comparten todos los mercados: se **gatea por locale**
  `{% if request.locale.iso_code contains 'es' %}Ahorras{% else %}You save{% endif %}`.
- La fila «Ahorras» solo existe si `cart_total_savings > 0`: para verla hace falta algo en el carrito
  (limpiar después con `/cart/change.js` de la línea propia, nunca `/cart/clear.js`).
- La garantía del drawer es GLOBAL (`cart_money_back_guarantee_*` en `settings_data.json`): si otro mercado
  tiene otra garantía, gatear por locale.

## 6 · Logos de pago (`_logos_pago_viejos.py`)

Reconstruye `snippets/metodos-pago-logos.liquid` con los SVG del propio tema (`snippets/payment-icons.liquid`)
en el orden que se pida, conservando el CSS. La etiqueta de la tarjeta en el checkout se cambia en
`locales/es.json` (ver `checkout-propio.md` §4).

## 7 · La caza de restos (método, 30-ago: 5 pasadas)

1. **Censar por COLOR, no por cadena**: el granate vivía también como `rgba(125, 40, 43, 1)`. Regla: R domina
   (R > 55 y R/G y R/B > 1,5), excluyendo a mano logos de pago (Mastercard, GPay).
2. Mayúsculas: `#ef4a65` y `#EF4A65` son dos reemplazos.
3. **Fallbacks en snippets**: `var(--button-hover-color, #D63953)` en 20+ liquids.
4. Sombras y degradados también tienen color (`box-shadow: rgba(70,15,15,…)`).
5. **Pseudo-elementos**: un `#FFF5EE` en `.value-cell.highlighted::before` no aparece en settings ni en
   `backgroundColor`; se busca con `getComputedStyle(el, '::before')`.
6. El hover/focus GLOBAL del tema puede pintar botones con el color viejo (`global-button-fix.liquid`): re-anclar
   con `html body .clase:not(#id):hover` para ganar la cascada.
7. Lo que es config de APPS (Kaching `brandColors`) no se toca desde el tema: se cambia en su panel.

Y la marca vieja por texto: `grep` del HTML servido (con cache-buster) en home, PDP, páginas, políticas y
drawer. Lo que quede va a la aserción del script siguiente.

## Listo cuando
0 colores viejos en el censo, 0 menciones de la marca/producto viejo en el HTML servido, enlaces del home al
producto nuevo, `shop.name` cambiado a mano, y capturas en móvil (`qa-movil-aserciones.md`).

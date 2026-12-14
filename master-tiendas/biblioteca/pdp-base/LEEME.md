# PDP base del sistema · `marca2-pdp-nueva` (versión arreglada)

Decisión del usuario, 17-nov-2026: *«copiar la plantilla base de la pdp nueva que hicimos para marca2 chile y argentina, pero
las arregladas, esa va a ser nuestra estructura base de pdp»*.

Todo lo de esta carpeta se bajó **solo con GET** del tema PUBLICADO de cada tienda el 17-nov-2026 (scripts en
`../_extraccion/`). Copia fiel: los liquid **no** tienen todavía los huecos `{{MARCA_*}}`; el mapa está en `MAPA_HUECOS.md`.

| carpeta / archivo | qué es |
|---|---|
| `chile/` | **LA BASE CANÓNICA.** Plantilla `templates/product.marca2-pdp-2-1.json` (producto `marca2-pdp-nueva`, tema `123456789012` «Marca2 evergreen + sticky C/U (preview)») + 14 secciones `pdp21-*` + todo el árbol que pinta (77 archivos de texto) + `_ARBOL.json` (quién pide a quién, apps, imágenes del CDN, lo que falta) |
| `chile/_con_plazos/` | la plantilla en su versión NORMAL, con los «24/48 h» (ver § Cambio temporal) |
| `chile/_global/layout/theme.liquid` | layout global: trae el script «Ahorra X% OFF» que lee `window.__kachingAhorroPct` |
| `argentina/` | la misma PDP en Argentina: `templates/product.gotas-ar-v3.json` (producto `gotas-marca2`, tema `123456789012`), secciones `va3-*` (72 archivos) |
| `DIFERENCIAS.md` | diff Chile vs Argentina: orden de secciones, bloques del buy box, CSS y textos par a par, archivos compartidos |
| `CAMBIOS_SIN_PLAZO.md` | el cambio temporal del 12-nov, texto por texto |
| `MAPA_HUECOS.md` | cada texto e imagen de Marca2 que será hueco `{{MARCA_*}}` en la madre |

## 1 · Cuál es la base y por qué

**Base = Chile (`pdp21-*`), con dos piezas opcionales de Argentina.** No es una fusión: las dos son el MISMO motor.

Linaje: Argentina calcó 1:1 la PDP de Marca5 el 21-sep (`_pdp_ar_v3.py`, secciones `va3-*` dentro de `{% raw %}`) →
Chile la adaptó al linfático chileno (`vle-*`, 26-sep) → `marca2-pdp-2-1` con secciones con nombre propio `pdp21-*` (01-oct) →
en Chile se le hicieron los arreglos (CTA a Kaching, badges, sticky, Cyber, LCP, sin plazos) → el **08-nov Argentina se igualó al
diseño de Chile** (`argentina\pdp_liviandad_fix\_diseno_cl.py` copió los `<style>` de `pdp21-*` a `va3-*`). Hoy 11 de las 14
secciones tienen el CSS idéntico (`DIFERENCIAS.md` § 3).

Por qué Chile:
1. **Es la que más datos tiene y la que vende.** 120 días: `/products/marca2-pdp-nueva` = 393.839 sesiones, 7.361 que completaron
   checkout, **1,87 %** de conversión, 7,5 % agregó al carrito. Argentina `/products/gotas-marca2` = 12.194 sesiones, 1,44 %.
2. **Tiene todos los arreglos** (lista abajo); Argentina solo recibió el diseño.
3. **Secciones con nombre legible** (`pdp21-ingredientes`) en vez de `va3-xaua9b`.
4. Reseñas con **Judge.me** (bloque de app) + slider propio; mejora de **LCP** de la galería (solo en CL).

De Argentina se rescatan como **opcionales**:
- `sections/va3-sticky-packs.liquid` = barra fija que **no** agrega al carrito: baja a los packs de Kaching y los resalta. Úsala si la
  marca vende por packs y no quiere saltarse Kaching. (En Chile el usuario decidió que la barra fija `sticky-atc-pdp21` agregue al
  carrito: «así se queda».)
- bloque `anmat_linea` del buy box = línea de sello regulatorio (ANMAT). En la madre: `{{MARCA_SELLO_REGULATORIO}}` (SEREMI, ANMAT,
  COFEPRIS…), apagado si no aplica.
- `pdp21-confianza` («¿Por qué confiar en Marca2?») y `pdp21-cierre-testimonios` están **activas en AR y apagadas en CL**. Quedan en
  la base apagadas. **Regla:** se ENCIENDEN en una marca nueva o un país nuevo, donde todavía no
  hay reconocimiento de marca, y se pueden apagar cuando la marca ya tiene volumen y reseñas (el
  caso de Chile). El Claude que monta la tienda lo decide y lo anota en `DIARIO.md`.

## 2 · Estructura sección por sección (Chile, en orden)

| # | sección | estado | qué hace | lo que es de la marca |
|---|---|---|---|---|
| 1 | `sticky-add-to-cart` (tema) | apagada | sticky del tema: su «Scroll up» hacía `scrollTo(0)` y el botón medía 0 px | — |
| 2 | `pdp21-marquee` | activa | cinta corrida arriba: «1+1 gratis · envío gratis a todo Chile · 45 días de prueba» | oferta, país, garantía |
| 3 | `shop-product-details` (`main`, tema) | activa | buy box: galería + bloques (ver tabla 2b) | casi todo el texto de los bloques |
| 4 | `scrolling-features-bar` (tema) | apagada | barra de beneficios en movimiento | — |
| 5 | `pdp21-liviandad` | activa | «Así te vas a sentir con Marca2»: foto del pack «-cut» (fondo quitado con rembg isnet SOLO sobre la línea de corte, los goteros asoman sobre franja blanca), en escritorio `<img class="tinicalm-desktop-pack">` en grid (no background) | titular, beneficios, fotos |
| 6 | `pdp21-imagen-pack` | activa | carrusel de fotos del producto/pack | fotos |
| 7 | `pdp21-testimonios` | activa | «Cambios que se notan en el día a día»: tarjetas de testimonio con foto | testimonios, fotos |
| 8 | `pdp21-confianza` | **apagada** | «¿Por qué confiar en …?»: sellos (natural, hecho en, calidad, sin diuréticos) + logo | sellos, país, logo |
| 9 | `pdp21-ingredientes` | activa | «Los 4 activos que reactivan tu drenaje»: un bloque por ingrediente con foto y beneficio | ingredientes, fotos |
| 10 | `pdp21-separador` | activa | separador visual | — |
| 11 | `pdp21-flujo-lento` | activa | el PROBLEMA: «Cuando tu drenaje se vuelve lento, tu cuerpo lo siente» (síntomas + diagrama) | mecanismo, fotos |
| 12 | `pdp21-timeline` | activa | «Tu camino a decirle adiós a la hinchazón»: semanas 1 / 2-3 / 4-6 / mes 2+, foto de la mujer en el sofá con el frasco | mecanismo, plazos de efecto, foto |
| 13 | `pdp21-porcentajes` | activa | encuesta: «Lo que dicen las clientas» 87 % / 91 % … + reseña en la fila 3 de la grilla | cifras de encuesta |
| 14 | `pdp21-razones` | activa | «Por qué miles eligen Marca2»: razones (va a la raíz, no es pastilla para ir al baño…) | razones, nombre |
| 15 | `pdp21-comparativa` | activa | «Marca2 vs otras opciones» (tabla) + CTA «QUIERO MI 1+1 GRATIS» que baja a Kaching | marca, competencia, oferta |
| 16 | `pdp21-garantia` | activa | «Prueba sin riesgo 45 días» + CTA a Kaching | garantía, oferta |
| 17 | `pdp21-cierre-testimonios` | **apagada** | «Ellas sintieron el cambio. Tú también puedes» + valoración | reseñas, país |
| 18 | `custom-liquid` `pdp21_resenas` | activa | ancla `#resenas` | — |
| 19 | `apps` | activa | **Judge.me** review widget (`review_data: real_data`) | — (las reseñas son de la app) |
| 20 | `custom-liquid` `pdp21_sticky` | activa | `{% render 'sticky-atc-pdp21' %}` = barra fija que agrega al carrito (+ `cm-sticky-extras`: valoración y badge C/U copiados del buy box) | — |

### 2b · Bloques del buy box (`main`), activos en orden

`number_one_award` («1+1 GRATIS · Compras 1 frasco, recibes 2») → `reviews` («4.7/5 · 858 reseñas · +7.000 clientas en Chile»)
→ `title` («Gotas Marca2® | Destapa el drenaje y deshincha cara, estómago y tobillos») → `divider` → `custom_text` (bajada)
→ `benefits_grid` (4 beneficios con ícono) → `pdp21_kaching_extras` (custom_liquid: ancla `#oferta`, `window.__igNewBundle`,
`{% render 'kaching-bundle-v2' %}` y un renombrador «ELIGE TU PACK / MÁS ELEGIDO») → **bloque de app Kaching Bundles**
→ `add_to_cart` («QUIERO MI 1+1 GRATIS») → `badges_una_linea` (CSS: garantía + cuotas en una línea, 13 px en móvil)
→ `guarantee_badges` («Garantía de 45 días · 6 cuotas sin interés») → `pdp21_pay_icons` (SVG de medios de pago del país)
→ `va2_aviso` (recuadro punteado verde: hoy dice el texto del Cyber «hasta 70% OFF…» + «compra solo la marca Marca2: las otras son
imitaciones chinas») → `custom_liquid_Fth9RC` (`{% render 'reviews-slider-pdp21' %}`) → 3 `carousel_default_video` → `faq`
(6 preguntas: beneficios, cómo se toma, por qué importa el linfático, ingredientes, envíos, prueba 45 días).

Apagados pero presentes (no borrar: el equipo los prende y apaga): `va2_experta` (tarjeta de la doctora), `price` (el tachado lo
muestra Kaching), `bullet_list`, `custom_liquid_P4zA8i` (Kaching web component suelto), `custom_image_FAYQLG` (banner verde),
`custom_liquid_XpnAq9` (banner Cyber del Figma), `shipping_notice`, `replica_warning`, `payment_icons`, `custom_liquid_CxXM4t`
(«¡Últimas 8 unidades!» parpadeante), `custom_money_back`, `customer_review`, `video_carousel_standalone`.

**Qué viene de `marca.json`:** todo lo listado en `MAPA_HUECOS.md` (nombre, mecanismo, país, ingredientes, oferta, garantía,
cuotas, reseñas, plazo, couriers, autoridad, dosis, imágenes) + colores (#12382C verde, #199B62 acento, #f2fffa fondo, en el CSS
de cada sección) + fuentes (Montserrat títulos / Poppins cuerpo, cargadas por Google Fonts dentro de cada sección).

## 3 · Arreglos aplicados (con fecha y fuente)

| fecha | arreglo | dónde | fuente |
|---|---|---|---|
| 21-sep | Calco 1:1 de Marca5; el tema impone `font-family/weight/color` con `!important` vía variables → prefijo `.va3.va3`, `!important` en tipografía y cada regla con `font-family` redefine la variable del tema | todas las secciones | `argentina\scripts\_pdp_ar_v3.py`, `_blinda_css.py` |
| 22-sep | Todas las fotos propias (anti-DMCA): escenas distintas al original, mismo sentido | imágenes | `argentina\scripts\_spec_propio.py`, `_gen_kie.py` |
| 29-sep | Sticky del tema apagado (scroll a 0, botón de 0 px); CTA «Probalo sin riesgo» buscaban `[id*=kaching_bundles_app_block]` (no existe) → bajan a `kaching-bundles-block` | AR | `argentina\scripts\_sticky_packs.py` |
| 30-sep | Estrellas centradas en móvil (el tracking .9px del tema partía la fila) | testimonios | `_pdp_ar_v3.py` |
| 01-oct | Nace `marca2-pdp-2-1` en Chile; galería compartida con el producto principal (mismos archivos, mismo orden) | producto 1234567890123 | `chile\scripts\_copia_imgs_pdp_nueva.py` |
| 01-oct | Reseñas Judge.me en grupo estático (129 publicadas, 4,86) | bloque de app | ARCHIVO_MARCA2 § PDP 2-1 |
| 02-oct | «Ahorra X% OFF» global acepta `window.__kachingAhorroPct = N` desde la plantilla | `layout/theme.liquid` | `chile\scripts\_ahorro_real_cyber.py` |
| 05-oct | Badges garantía + cuotas en UNA línea, 13 px en móvil, 12 px de aire | `badges_una_linea` | ARCHIVO_MARCA2 |
| 05-oct | CTA de comparativa y garantía bajan a `kaching-bundles-block` (−100 px); un listener del tema sobre `href="#…"` cancelaba el scroll → `stopImmediatePropagation` | `pdp21-comparativa`, `pdp21-garantia` | `chile\scripts\_ctas_kaching.py` |
| 05-oct | Barra fija `sticky-atc-pdp21` agrega al carrito: **decisión del usuario, así se queda** | `snippets/sticky-atc-pdp21` | ARCHIVO_MARCA2 |
| 05-oct | Aviso bajo el botón = texto fijo (sin contador de lotes que subía a «7 días hábiles»); acordeón Envíos sin «plazo extraordinario» | `va2_aviso`, `faq` | `chile\scripts\_pdp21_aviso_cyber.py` |
| 05-oct | Cyber del Figma (banners, buy box azul); luego el banner verde se apagó («se duplicó… va el azul») | bloques apagados | `_cyber_banner_figma.py`, `_kaching_como_pack.py` |
| oct (sin fecha exacta, POR CONFIRMAR) | Fotos «-cut» de «Así te vas a sentir»: rembg isnet solo sobre la línea de corte (23,3 % escritorio / 18,8 % celular), `<img>` en grid en escritorio | `pdp21-liviandad` | calcado en AR el 08-nov (`argentina\pdp_liviandad_fix\_aplica.py`) |
| oct (ConvertMate, «CM perf 2026-10») | LCP: la 1.ª imagen de la galería `eager` + `fetchpriority="high"`, el resto `low` (solo en plantillas de producto) | `shop-product-details`, `product-gallary` | diff CL vs AR (comentario en el código) |
| oct (ConvertMate, «CM 2026-10») | Barra fija con valoración y badge C/U copiados del buy box; `kaching-bundle-v2` entiende packs «COMPRE N PACK(S)» | `cm-sticky-extras`, `kaching-bundle-v2` | comentarios en el código |
| 08-nov | Argentina igualada al diseño de Chile (CSS de `pdp21-*` → `va3-*`, verificado con capturas 390/1440) | AR | `argentina\pdp_liviandad_fix\_diseno_cl.py` |
| 12-nov | **TEMPORAL** sin plazos + aviso del paro de camioneros | FAQ «Envíos» | `chile\entrega_sin_plazo\` (§ 4) |

**Estado vivo distinto de lo documentado (POR CONFIRMAR con el usuario):** el ARCHIVO dice que el 05-oct la PDP nueva quedó con
el MISMO Kaching que `pack-marca2` (solo `<kaching-bundle product-id>` y SIN `kaching-bundle-v2`/`__igNewBundle` de Intelligems,
bloque de app y `pdp21_kaching_extras` apagados). Lo que hay hoy en el tema publicado es lo contrario: bloque de app Kaching
**encendido**, `pdp21_kaching_extras` **encendido** (con `__igNewBundle` y el renombrador) y `custom_liquid_P4zA8i` apagado. El tema
lo publicó el equipo después («sticky C/U»).

**Regla para la tienda nueva (la aplica el Claude que la monta):**
- **Kaching**: va UNA sola forma de pintar los packs. Por defecto, el **bloque de app Kaching**
  encendido y el web component suelto (`custom_liquid_P4zA8i`) apagado, como está vivo en Chile.
  Verificar en móvil que los packs salgan una sola vez y que `/cart.js` reciba el pack correcto.
- **Intelligems**: solo si la tienda nueva tiene la app instalada y hay una prueba de precios
  definida. Si no, `pdp21_kaching_extras` va sin `window.__igNewBundle` ni `kaching-bundle-v2`
  (se deja solo el ancla `#oferta` y el renombrador «ELIGE TU PACK / MÁS ELEGIDO»).
- **`va2_aviso`**: nunca hereda el texto del Cyber ni de otra campaña. Lleva el aviso de la
  marca (`{{MARCA_AVISO_BAJO_BOTON}}`) o va apagado.

## 4 · Cambio TEMPORAL «sin plazos» (Chile, 12-nov-2026)

Por el paro de camioneros se sacaron los «24/48 h» de toda la tienda. En el árbol de esta PDP solo cambió UNA cosa:
`templates/product.marca2-pdp-2-1.json` → `sections.main.blocks.faq.settings.answer_5` («Envíos y Entrega»). Lo vivo = versión sin
plazos + el aviso del paro (`_aviso_paro.py`); nada más cambió (comprobado contra el respaldo del 12-nov).

- **Versión normal (la que va a la madre):** `chile/_con_plazos/templates/product.marca2-pdp-2-1.json` (preparación estándar 24 a
  48 h hábiles, prioritaria 12 a 24 h, entrega 24 a 48 h en zonas principales…).
- Texto exacto antes/después: `CAMBIOS_SIN_PLAZO.md`.
- Fuera de la PDP también cambiaron: las 3 fotos principales (círculo «Envio en 24/48 HRS» → «Envio a todo Chile»), el checkout
  `vt-confianza`, header, home, carrito y otras plantillas. Restauración completa: `D:\apify\marca2\chile\entrega_sin_plazo\_restaura.py`.
- En la madre el plazo es `{{MARCA_PLAZO_ENTREGA}}` + `{{MARCA_COURIERS}}`.

## 5 · Dependencias

| qué | para qué | nota |
|---|---|---|
| **Tema de la familia Marca2/ConvertMate** | `shop-product-details` (325 KB) y ~50 snippets/assets del buy box | el tema de Marca1 ya trae 58 de los 77 archivos (54 idénticos byte a byte): **la capa propia de la PDP son 19 archivos** (14 `pdp21-*`, `kaching-bundle-v2`, `reviews-slider-pdp21`, `sticky-atc-pdp21`, `cm-sticky-extras` y la plantilla) |
| **Kaching Bundles** (app) | packs y precios (bloque de app + `<kaching-bundle>`), «ELIGE TU PACK» | los CTA bajan a `kaching-bundles-block`; los colores se ponen EN la app |
| **Judge.me** (app) | reseñas (bloque `review_widget`, metafields `judgeme.widget/badge`) | grupo estático para compartir reseñas entre productos; la página pinta desde metafields que Judge.me sincroniza después |
| **Intelligems** (app, POR CONFIRMAR si sigue) | prueba de precios/bundle (`window.__igNewBundle`, `kaching-bundle-v2`) | — |
| `layout/theme.liquid` global | rótulo rojo «Ahorra X% OFF» calculado contra el tachado; `window.__kachingAhorroPct` lo fija | copia en `chile/_global/` |
| Google Fonts | Montserrat + Poppins (+ Inter en el slider de reseñas) | cargadas dentro de cada sección |
| Files de Shopify | todas las imágenes (URLs del CDN en `_ARBOL.json` → `imagenes_cdn`) | se suben a Files de la tienda nueva y se cambian las URL |
| No encontrados en el tema (referencias muertas, inofensivas) | `assets/product-details.js`, `snippets/sticky-atc-bar.liquid`, `snippets/video-carousel.liquid` | `_ARBOL.json` → `faltan` |

## 6 · Cómo se instala en una tienda nueva

Orden (de abajo hacia arriba, para que nada apunte a algo que todavía no existe):

1. **Tema base:** clonar el tema madre de la familia Marca2 (si la tienda ya tiene un tema de esta familia, comparar checksums: solo
   faltan los 19 archivos propios). Trabajar siempre contra un `theme_id` explícito: **el equipo publica temas sin avisar**.
2. **Imágenes:** subir a Files las de `_ARBOL.json` (`imagenes_cdn`) con el nombre de la marca y reemplazar URLs (`{{MARCA_IMG_*}}`).
3. **Assets** (`assets/*.css|js`) que falten.
4. **Snippets** (`kaching-bundle-v2`, `reviews-slider-pdp21`, `sticky-atc-pdp21`, `cm-sticky-extras` y los del tema que falten).
5. **Secciones** `pdp21-*` (con los textos de `marca.json` ya puestos; los textos van DENTRO del liquid, entre `{% raw %}`).
6. **Plantilla** `templates/product.<sufijo>.json` (la de `_con_plazos/`, con los huecos llenos). Si se sube justo después de una
   sección nueva, Shopify puede botar sin error un ajuste nuevo: releer y reintentar.
7. **Asignar** `template_suffix` al producto; apps: bloque de Kaching con la oferta, Judge.me con el grupo de reseñas.
8. **Aserción** antes de publicar: el script se niega si queda «Marca2», «Chile», «SEREMI», «linf», «45 días» (si la garantía es otra),
   «1+1» (si la oferta es otra) o una URL del CDN de Marca2 (`/0643/7227/7319/`).
9. **Verificar en móvil de verdad** (`scripts\_mide_movil.py`, CDP) a 390 y 1440, y con **cache-buster** (`?cb=<epoch>`) dos veces.

Trampas (todas mordieron antes):
- `richtext` → 422 si no va envuelto en `<p>` (leer el CUERPO del 422).
- checkbox con booleanos de Python, no `'True'`; nada de `re.sub` sobre el JSON crudo de la plantilla (parsear).
- `disabled: true` no se quita escribiendo settings.
- Secciones en `opacity:0` por el scroll-trigger del tema: nada adentro se ve hasta que se dispara.
- `loading="lazy"` + `height:100%` deja la imagen en 0 y nunca carga.
- Un `transform` en un ancestro rompe `position:fixed` (la barra fija cuelga del body).
- El tema impone tipografía con `!important` vía variables: `inherit` no pasa por `var()` → prefijo `.va3.va3` y redefinir la variable.
- Los CTA tienen que buscar `kaching-bundles-block` (no `[id*=kaching_bundles_app_block]`) y cortar el listener del tema con
  `stopImmediatePropagation`.
- Sticky del tema: `"scrollup"` no es opción válida; un valor inválido cae en «agregar al carrito» y **se salta Kaching** (lección ajo UK).
- `image_picker` en `settings_data.json` por REST da 422 «must be a valid shopify url»: por GraphQL `themeFilesUpsert` y con un
  filename de Files sin sufijo uuid.
- Cache de Shopify: releer dos veces con cache-buster antes de concluir que un PUT no entró.

## 7 · Huecos `{{MARCA_*}}`

`MAPA_HUECOS.md` lista, bloque por bloque y sección por sección, cada texto de Marca2 con su hueco y cada imagen del CDN.
Resumen: 42 imágenes, 33 textos de mecanismo («drenaje», «hinchazón», «linfático»), 12 del nombre, 11 de oferta, 9 de país,
7 de reseñas, 7 de garantía, 7 de ingredientes, 3 de plazo, 2 de dosis, 1 de cuotas, 1 de couriers. El resto del copy (titulares,
bajadas, testimonios) es copy de producto: lo reescribe el copywriter en la fase 3 con el spine de la marca.

## 8 · Cómo se regenera esta carpeta

```
cd biblioteca/_extraccion
python baja_plantilla.py --tienda cl --plantilla templates/product.marca2-pdp-2-1.json --dest ../pdp-base/chile
python baja_plantilla.py --tienda ar --plantilla templates/product.gotas-ar-v3.json --dest ../pdp-base/argentina
python sin_plazo_pdp.py --backup "D:\apify\marca2\chile\entrega_sin_plazo\backup_20261112_155629" --pdp ../pdp-base/chile
python compara_pdp.py --base ../pdp-base
python mapa_huecos_pdp.py --pdp ../pdp-base/chile --plantilla templates/product.marca2-pdp-2-1.json
```

# PDP base · diferencias Chile vs Argentina

Generado por `_extraccion/compara_pdp.py` sobre las copias bajadas el 17-nov-2026 del tema publicado de cada tienda.

- **Chile**: tema 123456789012, plantilla `templates/product.marca2-pdp-2-1.json` (producto `marca2-pdp-nueva`), secciones `pdp21-*`.
- **Argentina**: tema 123456789012, plantilla `templates/product.gotas-ar-v3.json` (producto `gotas-marca2`), secciones `va3-*` (nombres aleatorios del calco de Marca5).

## 1 · Orden de secciones de la plantilla

| # | Chile | estado CL | Argentina | estado AR | qué es |
|---|---|---|---|---|---|
| 1 | `sticky-add-to-cart` | APAGADA | `sticky-add-to-cart` | APAGADA |  |
| 2 | `pdp21-marquee` | activa | `va3-xv4deg` | activa | cinta corrida (marquee) |
| 3 | `shop-product-details` | activa | `shop-product-details` | activa |  |
| 4 | `scrolling-features-bar` (scrolling_features_bar_etU6Rt) | APAGADA | — | — | solo Chile |
| 5 | `pdp21-liviandad` | activa | `va3-pfewht` | activa | «Así te vas a sentir» / «Sentí la liviandad» (fotos -cut) |
| 6 | `pdp21-imagen-pack` | activa | `va3-9cji63` | activa | imagen del pack / carrusel |
| 7 | `pdp21-testimonios` | activa | `va3-hkdngf` | activa | testimonios «Cambios que se notan» |
| 8 | `pdp21-confianza` | APAGADA | `va3-dedcpx` | activa | «¿Por qué confiar en Marca2?» |
| 9 | `pdp21-ingredientes` | activa | `va3-xaua9b` | activa | ingredientes |
| 10 | `pdp21-separador` | activa | `va3-qlgfww` | activa | separador |
| 11 | `pdp21-flujo-lento` | activa | `va3-u7qqxf` | activa | problema: flujo lento |
| 12 | `pdp21-timeline` | activa | `va3-cugery` | activa | línea de tiempo |
| 13 | `pdp21-porcentajes` | activa | `va3-p9akdz` | activa | porcentajes de la encuesta |
| 14 | `pdp21-razones` | activa | `va3-yflp44` | activa | razones «Por qué miles eligen» |
| 15 | `pdp21-comparativa` | activa | `va3-wf8itp` | activa | comparativa vs otras opciones |
| 16 | `pdp21-garantia` | activa | `va3-ppfjyn` | activa | garantía 45 días |
| 17 | `pdp21-cierre-testimonios` | APAGADA | `va3-xgqwvr` | activa | cierre de testimonios |
| 18 | `custom-liquid` (pdp21_resenas) | activa | — | — | solo Chile |
| 19 | `apps` | activa | `apps` | activa |  |
| 20 | `custom-liquid` (pdp21_sticky) | activa | — | — | solo Chile |
| — | — | — | `va3-sticky-packs` (va3_sticky_packs) | activa | solo Argentina |

Orden distinto: en Chile «porcentajes» va DESPUÉS de la línea de tiempo; en Argentina va antes del separador.

## 2 · Bloques del buy box (`main`, sección `shop-product-details`)

| bloque | tipo | Chile | Argentina |
|---|---|---|---|
| `va2_experta` | custom_liquid | APAGADO | APAGADO (settings distintos: custom_liquid) |
| `number_one_award_WjQV6e` | number_one_award | activo | activo (settings distintos: subtitle_text, title_text) |
| `reviews_R4dtXw` | reviews | activo | activo (settings distintos: rating_text_content) |
| `title` | title | activo | activo (settings distintos: custom_title, font_size) |
| `price` | price | APAGADO | APAGADO |
| `divider_yp8EHi` | divider | activo | activo |
| `custom_text_VEHNzL` | custom_text | activo | activo (settings distintos: description) |
| `bullet_list_F69nYi` | bullet_list | APAGADO | APAGADO |
| `benefits_grid_hLcRqr` | benefits_grid | activo | activo (settings distintos: benefit_1_text, benefit_2_text, benefit_3_text, benefit_4_text) |
| `pdp21_kaching_extras` | custom_liquid | activo | — |
| `kaching_bundles_app_block_cC3Pgw` | app Kaching | activo | — |
| `custom_liquid_P4zA8i` | custom_liquid | APAGADO | activo (settings distintos: custom_liquid) |
| `custom_image_FAYQLG` | custom_image | APAGADO | APAGADO |
| `custom_liquid_XpnAq9` | custom_liquid | APAGADO | APAGADO |
| `shipping_notice_WqbthK` | shipping_notice | APAGADO | activo (settings distintos: notice_text_before) |
| `replica_warning_Gjgh6b` | replica_warning | APAGADO | APAGADO |
| `add_to_cart_Kr8rKx` | add_to_cart | activo | activo (settings distintos: button_text_override) |
| `badges_una_linea` | custom_liquid | activo | — |
| `guarantee_badges_aiFhMW` | guarantee_badges | activo | activo (settings distintos: badge_1_text, badge_2_text) |
| `pdp21_pay_icons` | custom_liquid | activo | — |
| `va2_aviso` | custom_liquid | activo | activo (settings distintos: custom_liquid) |
| `payment_icons_JDygLJ` | payment_icons | APAGADO | APAGADO |
| `custom_liquid_CxXM4t` | custom_liquid | APAGADO | APAGADO |
| `custom_money_back_YfeApU` | custom_money_back | APAGADO | APAGADO |
| `custom_liquid_Fth9RC` | custom_liquid | activo | activo (settings distintos: custom_liquid) |
| `customer_review_XcjYbg` | customer_review | APAGADO | APAGADO |
| `carousel_default_video_akUGBF` | carousel_default_video | activo | activo |
| `carousel_default_video_6k7bGt` | carousel_default_video | activo | activo |
| `carousel_default_video_DX3XK4` | carousel_default_video | APAGADO | APAGADO |
| `carousel_default_video_eH4e7V` | carousel_default_video | activo | activo |
| `faq` | product_faq | activo | activo (settings distintos: answer_1, answer_3, answer_4, answer_5, answer_6, question_1, question_3) |
| `video_carousel_standalone_xw3T8p` | video_carousel_standalone | APAGADO | APAGADO |
| `anmat_linea` | custom_liquid | — | activo |

## 3 · Secciones par a par (CSS y textos)

CSS normalizado (ids de sección quitados). «CSS igual» confirma que el 08-nov Argentina quedó con el diseño de Chile (`pdp_liviandad_fix\_diseno_cl.py`).

| Chile | Argentina | CSS | textos distintos | ejemplo |
|---|---|---|---|---|
| `pdp21-marquee` | `va3-xv4deg` | igual | 1 | CL «1+1 gratis Envío gratis a todo Chile 45 días de prueba 1+1 gratis Envío gratis a» → AR «Reduce la Hinchazón Menos Retención de Líquidos 100% Natural Sin Efectos Secunda» |
| `pdp21-liviandad` | `va3-pfewht` | igual | 1 | CL «Así te vas a sentir con Marca2 Desde la primera semana vas a despertar más livia» → AR «Sentí la Liviandad en Tu Cuerpo Destapa el drenaje natural de líquidos para que » |
| `pdp21-imagen-pack` | `va3-9cji63` | igual | 0 |  |
| `pdp21-testimonios` | `va3-hkdngf` | igual | 2 | CL «"Trabajo todo el día de pie y en la tarde se me hinchaban los tobillos. Ahora ll» → AR «"Laburo todo el día parada y a la tarde se me hinchaban los tobillos. Ahora lleg» |
| `pdp21-confianza` | `va3-dedcpx` | distinto (96 % parecido) | 1 | CL «100 % natural Hecho en Chile 4 plantas, nada más Calidad Controlada Sin diurétic» → AR «Fórmula Natural Industria Argentina Ingredientes Limpios Aprobado por ANMAT Sin » |
| `pdp21-ingredientes` | `va3-xaua9b` | igual | 1 | CL «Los 4 activos que reactivan tu drenaje Cuatro plantas del sur de Chile, concentr» → AR «4 Ingredientes Naturales para Resultados Visibles Cola de Caballo Saca el líquid» |
| `pdp21-separador` | `va3-qlgfww` | igual | 0 |  |
| `pdp21-flujo-lento` | `va3-u7qqxf` | igual | 2 | CL «Cuando tu drenaje se vuelve lento, tu cuerpo lo siente La hinchazón de todos los» → AR «Cuando el Flujo se Vuelve Lento, Tu Cuerpo lo Siente La hinchazón de todos los d» |
| `pdp21-timeline` | `va3-cugery` | igual | 7 | CL «Tu camino a decirle adiós a la hinchazón» → AR «Tu Camino Hacia la Liviandad» |
| `pdp21-porcentajes` | `va3-p9akdz` | distinto (100 % parecido) | 2 | CL «Lo que dicen las clientas de Marca2 87 % notaron menos hinchazón en tobillos y p» → AR «Beneficios Comprobados. Respaldados por Resultados. 94% notaron la cara deshinch» |
| `pdp21-razones` | `va3-yflp44` | igual | 3 | CL «No es una pastilla para ir al baño No te deshidrata ni te tiene todo el día busc» → AR «No es una Pastilla de Agua Agresiva No te deshidrata ni te tiene todo el día en » |
| `pdp21-comparativa` | `va3-wf8itp` | igual | 2 | CL «Ingredientes 100 % Naturales» → AR «Ingredientes 100% Naturales» |
| `pdp21-garantia` | `va3-ppfjyn` | igual | 2 | CL «SIENTE LA LIGEREZA» → AR «SENTÍ LA LIVIANDAD» |
| `pdp21-cierre-testimonios` | `va3-xgqwvr` | distinto (97 % parecido) | 6 | CL «4.7/5 · 858 reseñas · +7.000 clientas en Chile Ellas Sintieron el Cambio. Tú Tam» → AR «Valoración 4.7 / 5 / +858 Reseñas Ellas Sintieron el Cambio. Vos También Podés.» |

## 4 · Archivos del tema compartidos (snippets, assets, secciones del tema)

- **Idénticos** (51): `assets/component-pickup-availability.css`, `assets/pickup-availability.js`, `assets/premium-attachment-kit.css`, `assets/product-form.js`, `assets/product-gallery.js`, `assets/product-info.js`, `assets/recipient-form.js`, `assets/shop-product-details.css`, `assets/shop-product-details.js`, `assets/sticky-add-to-cart.css`, `assets/sticky-add-to-cart.js`, `assets/variant-selector.css`, `assets/variant-selector.js`, `assets/video-carousel.js`, `sections/apps.liquid`, `sections/sticky-add-to-cart.liquid`, `snippets/award-badge.liquid`, `snippets/benefits-grid.liquid`, `snippets/buy-buttons.liquid`, `snippets/custom-money-back.liquid`, `snippets/customer-review-card.liquid`, `snippets/divider.liquid`, `snippets/emoji-benefits-list.liquid`, `snippets/facebook-comment-block.liquid`, `snippets/facebook-review.liquid`, `snippets/free-shipping-notice.liquid`, `snippets/gift-card-recipient-form.liquid`, `snippets/guarantee-badges.liquid`, `snippets/image-rating.liquid`, `snippets/instagram-comment-block.liquid`, `snippets/limited-inventory-alert.liquid`, `snippets/modern-quantity-selector.liquid`, `snippets/money-back-guarantee-badge.liquid`, `snippets/premium-attachment-kit.liquid`, `snippets/product-bullet-list.liquid`, `snippets/product-faq.liquid`, `snippets/product-info.liquid`, `snippets/product-labels.liquid`, `snippets/product-upsell-block.liquid`, `snippets/quantity-break.liquid`, `snippets/quantity-break_style.liquid`, `snippets/quantity-bundle-block.liquid`, `snippets/selling-out-fast.liquid`, `snippets/simple-variant-picker.liquid`, `snippets/size-chart-block.liquid`, `snippets/tiktok-comment-block.liquid`, `snippets/trustpilot-rating-block.liquid`, `snippets/unique-rating-component.liquid`, `snippets/variant-selector.liquid`, `snippets/video-carousel-standalone.liquid`, `snippets/viewer-notice.liquid`

- **Distintos** (4):
  - `sections/shop-product-details.liquid`: 12 líneas cambian (CL 325166 B / AR 324866 B)
  - `snippets/kaching-bundle-v2.liquid`: 14 líneas cambian (CL 6104 B / AR 5783 B)
  - `snippets/payment-icons.liquid`: 3 líneas cambian (CL 33915 B / AR 41422 B)
  - `snippets/product-gallary.liquid`: 7 líneas cambian (CL 20727 B / AR 20327 B)

- **Solo en Chile** (7): `assets/scrolling-features-bar.css`, `assets/scrolling-features-bar.js`, `sections/custom-liquid.liquid`, `sections/scrolling-features-bar.liquid`, `snippets/cm-sticky-extras.liquid`, `snippets/reviews-slider-pdp21.liquid`, `snippets/sticky-atc-pdp21.liquid`
- **Solo en Argentina** (1): `snippets/reviews-slider-pdp.liquid`

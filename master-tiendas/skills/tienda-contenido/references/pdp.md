# Armar una PDP nueva

**La PDP base del sistema es la plantilla `marca2-pdp-nueva` (Marca2 Chile/Argentina) arreglada**
(decisión del usuario, 17-nov). Vive en `../../../biblioteca/pdp-base/` con su `LEEME.md` (lo
escribe otro agente; consultarlo antes de empezar). Esta referencia es el PROCESO; las piezas
y builders de página están en `../../../biblioteca/CATALOGO.md`.

## Entra
Spine aprobado (ángulos, frases del cliente, objeciones), envase congelado, oferta de `marca.json`
(Kaching), tema clonado (fase 2), `voz.prohibidos`.

## Paso a paso
1. **Clonar la plantilla base** a `templates/product.<slug>.json` y asignarla por `template_suffix`
   (o probar sin asignar con `?view=<sufijo>`). Respaldo del template antes de cada PUT.
2. **Decidir qué secciones se quitan** (las que son de otra enfermedad: la animación de mmHg no se
   adapta a un spray ocular) y cuáles se reescriben. Ojo: el **sticky apunta a la sección por
   NÚMERO**: quitar una corre todo un puesto.
3. **Copy por sección** (agente `copywriter`, reglas en `copy.md`): barra de features, dolor,
   solución, fórmula (activos reales), qué esperar por semanas (momentos), comparativa, FAQ (7, con
   la objeción de formato), reseñas. Un dict de textos en Python, aplicado por clave.
4. **Imágenes por hueco** (agente `disenador`): galería (`galeria.md`), escena del dolor y macros de
   activo documentales, UGC del carrusel y avatares (`fotos-realistas.md`), recorte del producto para
   la comparativa (`recorte-fondo.md`), iconos del ticker (blancos con alfa sobre banda de color).
   Spec + runner kie como en `scripts/pdp/pdp_v3_marca1/_spec.py` + `_gen.py`; subida a Archivos
   con `_sube_imgs.py` (stagedUploadsCreate → POST → fileCreate → esperar `READY`).
5. **Color**: la paleta vieja se caza por COLOR, no por cadena (abajo).
6. **Aserción y publicación**: `--seco` arma y revisa sin subir; se niega si queda texto de la marca
   anterior, voseo, la oferta vieja o un enlace a otro producto. Luego sube.
7. ✋ **Capturas de móvil por sección** (`verificacion-movil.md`) en un artifact → OK → asignar.
8. Medir: si tras asignar cae el ATC con tráfico comparable, **volver a la plantilla anterior**
   (24-oct: `ajo-v3` asignada → 1 ATC en 265 sesiones; se volvió a `tienda-xx` el mismo día).

## Trampas del tema que muerden en la PDP
- `richtext` → **422** si no va envuelto en `<p>`/`<ul>`/`<h*>`; los `text` se rompen con HTML. Si
  el valor actual empieza por `<` es richtext (`pon()` en `_home.py`). **Leer el CUERPO del 422.**
- `disabled: true` en una sección no se quita escribiendo settings: hay que quitar la clave.
- Checkbox con **booleanos de Python**: `'True'` como cadena Shopify lo normaliza a `false` (los SVG
  de los bullets «se reiniciaron solos»).
- Nada de `re.sub` sobre el JSON serializado del template: reemplazo literal y `json.loads` antes de subir.
- Reemplazo por fragmento pisa pregunta Y respuesta si ambas lo contienen.
- El bloque `ingredient` de science-behind **sí** admite `image` (Shopify omite del JSON los settings en default).
- Texto de compra en **tres sitios**: sticky (`button_text`), buy box (`button_text_override`) y el
  drawer (`sections/cart-drawer.liquid`, compartido por todos los mercados: gateado por locale).
- Iconos de bullets = SVG embebido en `benefit_N_custom_icon`, con `currentColor`.
- Foto que en móvil sale angosta: una sección trae `--mobile`/`--desktop` y la otra solo desktop → igualar por CSS.
- Cache de Shopify: releer dos veces con cache-buster.

## La caza de los rojos (5 pasadas, 30-ago)
1. El color vive también como `rgba(125, 40, 43, 1)`: censar por COLOR (R domina sobre G y B, R>55
   con ratio 1,5; excluir logos de pago), no por hex.
2. Reemplazo sensible a mayúsculas (`#ef4a65` vs `#EF4A65`).
3. Fallbacks `var(--x, #hex)` en 20+ snippets.
4. Sombras con color; degradados de widgets.
5. Pseudo-elementos (`::before`) que no salen en ningún setting: `getComputedStyle(el,'::before')`.
6. Lo de las apps (Kaching `brandColors`) se cambia en su panel.

## Scripts de ejemplo (copiados aquí; los builders vivos de página están en la biblioteca)
`scripts/pdp/` (Marca4: `_pdp.py` clona y reescribe, `_pdp_copy.py`, `_pdp_v2.py --publicar /
--revertir`, `_pdp_fix4.py`, `_pdp_subtitulo_movil.py`, `_iconos_bullets.py`, `_sube_fotos_pdp.py`,
`_lee_copies.py`) y `scripts/pdp/pdp_v3_marca1/` (calco AR de 14 bloques con la narrativa del ajo).

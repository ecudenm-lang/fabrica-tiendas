# Galería de la PDP (8 a 10 piezas)

La galería de una PDP de Shopify **no está en el HTML**: sale de `/products/<handle>.json`,
campo `images`. Se sube por REST (`products/<id>/images.json` con `attachment` base64) o GraphQL.

## Qué piezas (molde de la casa, el del ajo)
`G1_hero` · `G2_beneficios` · `G3_calidad` (sellos) · `G4_uso` (cómo se usa) · `G5_activo` ·
`G6_formula` · `G7_ficha` · `G8_comparativa`. Cada pieza con UN trabajo, el envase siempre
protagonista, tipografía con peso y un color de marca que manda. Un molde bueno de otra marca se
porta entero: **el formato es andamio, no mobiliario** (bulbos de ajo → pétalos de caléndula,
granate → color del envase, cápsulas → spray). Lo que NO se porta son las verdades del otro
producto (meses, mg, dosis, días de garantía) ni sellos de organismos reales (FDA).

## Paso a paso (Marca4, 30-ago → 8-sep)

1. **Referencias**: bajar las piezas del molde (`assets/ref_<molde>/`) y tener el envase congelado
   (ver `envase-y-packaging.md`). Toda referencia JPG → PNG.
2. **Primera tanda con JSON estructurado**: `scripts/galeria/_galeria_json.py` (Higgsfield
   `nano_banana_2`, 2K, dos refs: pieza del molde + envase). `PIEZAS[nombre] = (ref, envase, prompt)`;
   `BASE` común con `canvas/brand/product/finish/forbidden`. El primer intento en prosa
   (`_galeria_vp.py`) queda como ejemplo de lo que falla.
   ```
   python -u _galeria_json.py G1_hero G3_calidad      # o sin argumentos: todas
   ```
3. **Revisión**: hoja de contacto (`contact_sheet.py <carpeta> <salida.jpg> [cols]`) y visor móvil
   (`_visor.py`, imágenes embebidas en data URI) → **artifact** → OK del usuario. Zoom de etiqueta
   con `envase/_zoom_etiqueta.py`.
4. **Arreglos puntuales** sin re-tirar: `TIRAR=1 python -u _arregla_galeria.py G5_activo G8_comparativa`
   (pieza terminada + envase, prompt que prohíbe tocar lo demás; crudo en `_raw_fix/`). Casos:
   «DE LUTEINA» sin tilde, «LUTEİNA» con punto turco.
5. **Versión final con Codex** (0 créditos, letra perfecta): `python -u _galeria_codex.py G1_hero ...`
   con DOS `-i`: la pieza aprobada (layout y contenido) + el envase (etiqueta), y la orden `MEJORA`
   (profundidad, brillo en el vidrio, sombra de contacto, sellos rellenos, tipografía pesada).
   Si una pieza no mejora, se queda la anterior (G4 se quedó).
6. **Publicar en el mismo orden**: `_galeria_publica_codex.py` sube cada nueva EN LA POSICIÓN de la
   vieja (Shopify desplaza la vieja una plaza), borra la vieja y verifica el orden final; 1600×1600
   JPG q92; respaldo previo de `images.json`. Reintenta 429.
7. Verificar en vivo con cache-buster que la galería sirve las nuevas.

Variante Marca2 AR (`_spec_galeria_ar.py`): GPT Image 2.5 en kie a 2K, dos refs (la pieza de la
galería chilena + el frasco), etiqueta descrita banda por banda, «There is NO box in this product:
never draw a carton or box», todo el texto dictado en español con voseo.

## Lo que costó una tanda cada uno (30-ago)
1. Los **iconos del producto viejo sobreviven** (GMO del ajo junto a «SIN ESTEROIDES», una señora
   tragando una cápsula en un spray). Nombrar lo que la referencia no arregla.
2. **MAYÚSCULAS + dos puntos se imprime** («EXACTLY: Marca3», «VisiorPure»).
3. **Prohibir un hueco no lo vacía**: la fila de sellos volvió con diez. Dictar «cinco sellos, estas palabras».
4. **Declarar la escala** del envase respecto a manos, caras y mesas.
5. Dirección de arte (usuario, dos veces): «menos flores, más cosas modernas» y «muy plano, le
   falta premium» → profundidad (ver `prompts-imagen.md` §5).
6. El fondo es UN color continuo: nunca un panel de color detrás del producto que corte la imagen.

## Infografías de la PDP del competidor
Adaptarlas o traducirlas es otro proceso: `traduccion.md`.

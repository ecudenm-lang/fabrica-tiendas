# Envase, packaging y logo

Todo sale de **un envase maestro congelado** (`marca.json → producto.envase_ref`, más
`producto.texto_envase`). Las demás piezas lo usan como referencia; nunca se describe con palabras.

## 1 · Congelar el envase maestro

Script modelo: `scripts/envase/_mockup_marca4.py` (botella), `_caja_marca4.py` (caja),
`_packshot_duo.py` (las dos juntas). Higgsfield `nano_banana_2` a 2K; crudos en `_raw/`.

1. Si el envase es genérico re-marcado (caso Marca4: el mismo frasco corría como PEMIERA), se
   pasa **el frasco real por referencia y se cambia SOLO la etiqueta** (técnica `_arregla_pouch`).
2. Prompt con **DELETREOS** de cada palabra que el modelo tuerce + 2K. Resultado 30-ago: 5 de 5
   piezas perfectas a la primera.
3. Varias variantes (`VARIANTES` en el script) → artifact → el usuario elige → se congela como
   `MOCKUP.png` / `CAJA.png` / packshot.
4. La caja se genera con **dos referencias**: la caja original (forma) + la botella ya congelada
   (identidad). Describir cada pieza por separado da dos marcas distintas.
5. **El envase maestro es el que enseñan los videos** que ya corren (30-ago: los 53 videos de MX
   mostraban otro frasco y no se pueden reetiquetar → la galería se adapta al envase, nunca al
   revés). Confirmar la dirección ANTES de gastar (100 créditos perdidos ese día).
6. Packs de oferta (1/3/5): **componer en código** desde la foto real
   (`scripts/envase/_packs_caja.py`): escala decreciente, giro de 1,6° alterno, solape, sombra de
   grupo y velo leve; todas apoyadas en la misma línea (subirlas las deja flotando); frente al
   100/88/78 %. Solo se compone cuando el generador falla de forma sistemática y cara.

## 2 · Arreglar un envase roto dentro de una pieza terminada

`scripts/envase/_arregla_envase.py` (y `galeria/_arregla_galeria.py` para piezas de galería).

- **Editar, no re-tirar**: re-tirar la pieza entera vuelve a tirar los dados con todo lo que estaba bien.
- **Tres referencias**: la pieza terminada (lo que se conserva) + el FRASCO + la CAJA por separado.
- Deletreos en el prompt. El crudo se guarda en `_raw/` **antes** de sobrescribir.
- Cambiar el envase de piezas ajenas por el nuestro: `_adapta_envase_mx.py` (camino inverso).
- Re-etiquetar un lote aprobado a otra marca sin créditos: `_reetiqueta_livoria.py` (Codex, acolcha
  al lienzo de Codex y recorta la misma ventana; origen SIEMPRE el backup, nunca un intento previo;
  `--componer` pega solo las cajas desde un crudo; `--restaurar`). El rebranding Livoria se revirtió
  al día siguiente (22-sep): los generadores se niegan a publicar si queda «Livoria».

## 3 · Un carácter que sobrevive a dos pasadas: trasplante de glifos

`scripts/envase/_arregla_ccular.py` (31-ago). «PROTECCIÓN CCULAR» sobrevivió a dos pasadas,
incluida una que nombraba el error letra por letra. Ahí se para de gastar.

La letra correcta ya estaba en la imagen (la O de PROTECCIÓN, misma fuente, cuerpo y ángulo):
localizar glifos por **componentes conexas**, separar líneas corrigiendo la inclinación medida
(pendiente 0,34 ≈ 19°), borrar la letra interpolando en horizontal entre los dos lados con borde
difuminado, y componer la buena con **alfa por luminancia** (umbral 130; en 95 entra el fondo y
deja halo; relleno difuminado 3 px).

## 4 · Revisión con zoom

`scripts/envase/_zoom_etiqueta.py`: recorta la zona del envase de cada foto. A tamaño de hoja de
contacto el error de un carácter no se ve, y un lote «verificado a la ligera» se lo lleva a
producción. Contrapartida aceptada: a escala real (10 mL) la etiqueta no se lee en fotos pequeñas.

## 5 · Logo

`scripts/envase/_logo.py` (tres direcciones: wordmark / símbolo + palabra / iris) y `_sube_logo.py`
(procesa y pone en la cabecera). Identidad desde el envase. Se genera sobre **blanco puro** y se
hace transparente **por umbral** (todo lo que no es casi blanco es letra y va opaco; solo la franja
del borde se suaviza). **No** `alfa = 255 − luminancia`: la letra verde (luminancia ~90) quedó al
63 % y el logo lavado. Por eso el logo no puede llevar blanco dentro. Versión blanca + favicon.
Visor para elegir desde el móvil: `galeria/_visor.py` (imágenes embebidas en data URI).

## 6 · Recolorear en vez de regenerar

Si solo falla el color (piezas heredadas de otra marca), rotación de tono HSV conservando V:
`scripts/regalos/_recolorea_regalos.py`. Detalle en `regalos.md`.

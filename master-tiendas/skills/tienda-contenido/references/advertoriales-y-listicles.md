# Armar un advertorial o un listicle nuevo

La **biblioteca** de advertoriales y listicles (varias versiones, ordenadas por rendimiento, cada
una con su builder) vive en `../../../biblioteca/` — ver `../../../biblioteca/CATALOGO.md` (lo
escribe otro agente). Se parte SIEMPRE de la pieza que mejor convierte del catálogo. Aquí va el
proceso para escribir y armar una nueva. Copy: `copy.md`. Imágenes: `fotos-realistas.md`.

## A · Advertorial por calco (el método vigente desde el 21-sep)

No se maqueta a ojo: se **trasplanta el HTML renderizado + el CSS compilado** de un original que
convierte y solo se cambian textos (nodo por nodo), imágenes y enlaces. Así quedó `adv-pared`, el
advertorial que más vende de Marca1 (calco del de Marca5 vía Marca2 AR).

1. **Capturar el original**: HTML renderizado del contenedor raíz y su CSS compilado. Se parte en
   una lista alterna etiqueta/texto (`adv_parts.json`, 2.981 nodos; los textos en índices pares).
   POR CONFIRMAR: el script que partió `adv_root.html` no quedó en disco; la estructura es la de
   `re.split(r'(<[^>]+>)', html)`. Capturas de referencia: `scripts/calco/_captura.py`.
2. **Mapa de textos** (`_mapa_<angulo>.py`): `M = {índice: 'texto nuevo'}`, más `FAQ` (respuestas
   del acordeón, en orden), `IMG` (trozo de la URL original → clave de nuestra imagen) y `ALT`. Lo
   que no está en el mapa queda como el original (estrellas, likes). Una variante se hace
   **encima** de otro mapa con `M = dict(M); M.update({...})` (así nació `adv-edad` sobre `adv-pared`).
   Cambios de copy del usuario = bloque `M.update` al final, con respaldo del mapa anterior.
3. **Builder** (`build_adv_<x>.py`): sustituye nodos (aserción: el índice no puede ser una etiqueta),
   imágenes, `data-pdp` en los enlaces al producto, contadores (un solo reloj), acordeón, barra fija
   móvil y fecha en JS plano (el React del original no viene); los parámetros del anuncio pasan a
   la PDP. Comentarios: el bloque estilo Facebook (`plantilla_ar/fb_comments.html` + `.css`).
   Color de marca: lista `COLORES` (variables del CSS) y `CAJAS` (estilos en línea); cada literal
   tiene que existir o aborta.
4. **Oferta**: lista `OFERTA` de reemplazos exactos y después `ESCASEZ`; `PROHIBIDOS` incluye la
   oferta vieja, restos del original, otro país, voseo, `{{IMG`. Si queda uno, **no publica**.
5. **Tema**: archivos NUEVOS, no pisa nada: `layout/<x>.liquid` (sin CSS ni header del tema, con
   `content_for_header` para píxeles y `noindex`), `assets/<x>.css`, `sections/<x>-body.liquid`
   (`{{ page.content }}`) y `templates/page.<x>.json`. Página con `template_suffix`.
6. **Publicar**: sin flag = HTML local para revisar; `--push` = borrador en un handle propio sin
   enlazar; `--final` (**solo con OK del usuario**) sobreescribe la página viva, con un respaldo
   fechado por publicación (nunca pisar el anterior).
7. Verificar en vivo dos veces (Shopify tardó ~30 s) y con `calco/_compara.py` si es un calco nuevo.

Motor de referencia copiado aquí: `scripts/advertorial/` (`build_adv_ar_ajo.py`, `_mapa_ajo.py`,
`_escasez.py`, `_advertorial_ar_v2.py` + `_adv_mapa.py` el original AR, `plantilla_ar/`) y
`variantes/` (`adv_edad`, `adv_monos`). **Duplicado de la biblioteca**: la versión mantenida es la
de `biblioteca/advertoriales/`.

### Imágenes de un advertorial (una por hueco del calco)
Spec real: `scripts/advertorial/_spec.py` (13 piezas, ~111 cr en kie) y `variantes/adv_monos/_spec.py` (19).
- **Hero** partido villano/héroe (rojo / dorado, lupas de la arteria), **animado con Grok** en bucle
  ida-vuelta (`advertorial/grok_kie.mjs`; ver `fabrica-videos`) + póster.
- **Autor/a**: la MISMA cara del video que manda tráfico (pasada como referencia). Médico nuevo si el
  ángulo lo pide (internista retirado, urólogo).
- Mecanismo (ilustración médica con dos etiquetas dictadas), «el aparato» con la lectura legible,
  cliente con el envase usado (UGC), ingrediente, **pack de la oferta** (si la oferta cambia, se
  edita la foto: `advertorial/_pack3.py`), **6 UGC para el collage** (un error de cámara distinto
  cada una) y avatares de comentarios.
- Pedidos del usuario que se repiten: imágenes NUEVAS para un advertorial nuevo (nada reusado si
  lo pide), y sin elementos del video que no quiere ver (20-oct: «NADA de monos», ni en la URL).
- Subida: `advertorial/_sube.py` (imágenes y video a Archivos, resumible, `_urls.json`).

## B · Advertorial por cascarón propio (Marca4, sep)
`scripts/advertorial_cascaron/`: `_advertorial_cl.py` monta el chileno desde el que corría en
México conservando la arquitectura (confesión del especialista → paciente → síntomas → por qué lo
de siempre no alcanza → producto → uso → semanas → activos → preguntas → testimonios → oferta);
`_adv_base.py` = CSS + barra fija compartidos; un archivo por capa con su copy y sus aserciones
(`_advertorial_quirofano.py`); `_advertorial_mx.py` clona a otro país por sustituciones.
Lecciones: garantía y cifras iguales a la PDP (contradecirla a un clic es caro); un hero que
apunta a una miniatura de 279×181 se reescala; el `alt` dice lo que de verdad se ve.

## C · Listicle
Patrón (`scripts/listicle/build_lp_dudas.py` + `contenido_dudas.py`, Marca1 09-oct):
1. Cascarón = un listicle que ya funciona en el tema (`plantilla_lp_esceptico.html`: clases `mb-*`,
   oferta `pmoffer`, comentarios `fbc`, 5 capas de estilo). Se conservan cascarón, estilos y widget
   de reseñas; **solo se sustituye contenido**.
2. Contenido en su módulo: `TITULO`, `HANDLE`, `UTM`, `H1`, `INTRO`, 7 `BENEFICIOS` (uno por
   objeción, `copy.md` §5), 6 reseñas con frases reales y fotos UGC propias, 7 comentarios con
   selfies propias (distintas de las reseñas).
3. Imágenes `vt-lp-<x>-*` (hero 1600 px, reseñas 700, avatares 240) subidas a Archivos.
4. `comprueba()`: secciones presentes, 7 beneficios, 4 cifras, sin restos de la plantilla, todos
   los enlaces a la PDP de lanzamiento con su utm, datos obligatorios presentes, sin rayas largas.
   `--push` crea o actualiza la página solo si todo pasa.
Trampas de tema en listicles (Marca3): el sticky de páginas vivía en `layout/theme.liquid` por
lista de handles (hay que agregar el nuevo); `.btn` choca con el tema (usar clase propia);
`!important` al final del style; envolver todo en `max-width:680px;margin:0 auto`; barras de
rating con clases CSS (Shopify borra `width` en línea); nada de `loading=lazy`.

## Compuerta y medición
✋ Capturas de móvil en un artifact → OK → `--final`. La página se enlaza a anuncios solo cuando el
usuario lo dice. Se lee contra la página anterior cortando por hora del cambio (misma URL y utm) o
con otra URL; métricas: paso a PDP, ATC, compras por sesión (adv-pared 52 % pasa a PDP, 18 compras
en 4 días vs adv-arterias-tapadas 35 % y 0, 20-23 oct).

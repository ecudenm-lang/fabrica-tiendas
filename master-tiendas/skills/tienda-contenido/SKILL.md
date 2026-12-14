---
name: tienda-contenido
description: Fase 3 de Master Tiendas. Llena la tienda con contenido a partir del spine: copy de la PDP, galería del producto, packaging, avatares y reseñas, advertoriales, listicle y página de dudas, generados con builders y verificados en móvil. Úsala cuando digan «escribe la PDP», «arma la galería», «haz un advertorial», «crea el listicle», «faltan reseñas», «necesito fotos del producto», o cuando la directora master-tiendas mande la fase 3.
---

# Fase 3 · Contenido de la tienda

**Estado: v0.2 · COSECHADO (17-nov-2026).** Los procesos están documentados en `references/` y
los scripts reales copiados en `scripts/` (todavía con ids de Marca1, Marca2 y Marca4
escritos a mano: la lista de lo que hay que parametrizar con `marca.json` está en
`references/INVENTARIO.md`). Los **builders de páginas** (PDP base, advertoriales, listicles) y su
catálogo por rendimiento viven en `../../biblioteca/` (`CATALOGO.md`, `pdp-base/LEEME.md`); esta
skill es dueña de **las imágenes, el copy y el proceso**.

## Entra
`SPINE.md` y `ANGULOS.json` aprobados, tema clonado (fase 2), `marca.json → oferta`, `identidad`,
`voz.prohibidos`, `producto.envase_ref` (foto limpia del envase) y `producto.texto_envase`.

## Sale (en `tiendas/<slug>/contenido/`)
- `pdp/`: copy por sección + galería (8 a 10 piezas) subida al producto.
- `advertoriales/<handle>/`: mapa de copy, imágenes, HTML generado y URL publicada (2 para arrancar).
- `listicle/`, `dudas/`, `regalos/`, `fanpages/`.
- `envase/`: envase maestro congelado (+ caja, packshot, packs de oferta) y logo.
- `resenas/`: UGC y avatares (no repetir caras con nombres distintos).

## Pasos

0. **Herramientas**: elegir runner según la pieza → `references/runners-imagen.md` (kie
   `scripts/runners/kie_gen_spec.py`, Codex `batch_fotos_codex.py`, Higgsfield). Reglas de prompt
   con ejemplos reales → `references/prompts-imagen.md` (+ `anexos/SISTEMA_PROMPTS_MAESTROS_MARCA3.md`,
   `anexos/BANCO_ESTILOS_MARCA3.md`).
1. **Envase maestro** (agente `disenador`) → `references/envase-y-packaging.md`
   (`scripts/envase/`). Deletreos + 2K, frasco y caja como referencias separadas, packs compuestos en
   código, logo. ✋ Variantes en un artifact; el usuario elige y se congela. **Confirmar la
   dirección antes de gastar** (el envase maestro es el que enseñan los videos que ya corren).
2. **Copy** (agente `copywriter`) → `references/copy.md`. Beneficio primero, el ingrediente es la
   razón, sin hedging; leer antes las aperturas de lo que corre (`scripts/pdp/_lee_copies.py`);
   subtítulo en tres tramos; línea de tiempo de momentos; FAQ con la objeción de formato.
3. **PDP** → `references/pdp.md`. Partir de `../../biblioteca/pdp-base/`; copy por sección,
   imágenes por hueco, caza de la paleta vieja por color, aserción, trampas del tema.
4. **Galería** → `references/galeria.md` (`scripts/galeria/`). JSON estructurado con dos refs (molde
   + envase) → hoja de contacto y visor → ✋ OK → arreglos puntuales sin re-tirar → versión final con
   Codex → publicar en el mismo orden.
5. **Fotos realistas, reseñas y avatares** → `references/fotos-realistas.md`
   (`scripts/fotos_realistas/`, anexos de método y guía UGC). Documental (STYLE + 4 capas) y UGC
   imperfecto (persona limpia + foto mal tomada) **no se mezclan**. Un agente genera, otro verifica.
6. **Recortes y comparativas** → `references/recorte-fondo.md` (`scripts/recorte/`): rembg para lo
   que existe, croma magenta para lo que se genera, misma escala y línea de base.
7. **Advertoriales y listicles** → `references/advertoriales-y-listicles.md`. Partir de la pieza que
   mejor convierte de `../../biblioteca/CATALOGO.md`; calco nodo por nodo, entrada en el idioma del
   anuncio, `OFERTA`/`ESCASEZ`/`PROHIBIDOS`, imágenes por hueco, borrador → ✋ OK → `--final`.
8. **Regalos de la oferta** (camión, caja, giftcard, ebook, cuponera, piezas de Kaching) →
   `references/regalos.md` (`scripts/regalos/`).
9. **Otros mercados o idiomas** → `references/traduccion.md` (`scripts/traduccion/`): adaptar vs
   traducir fiel; envase traducido primero; personas del mercado.
10. **Fan pages** (perfil y portada de páginas nativas) → `references/fanpages.md` (`scripts/fanpage/`).
11. ✋ **Compuerta final** → `references/verificacion-movil.md` (`scripts/movil/_mide_movil.py`,
    capturas por sección, comparadores del calco, aserciones). PDP y advertorial en un artifact
    con capturas de móvil reales; se espera el OK.

## Reglas que más muerden aquí
- Envase siempre desde la referencia limpia; prompt que empiece por `{` = HTTP 500; MAYÚSCULAS con
  dos puntos se imprimen; prohibir un hueco no lo vacía; premium = profundidad.
- Lo verificado se verifica en vivo, con cache-buster, dos veces.
- Cada lote entregado lleva su costo (créditos de `gen/_log.json`).
- El compliance lo maneja el usuario: material en bruto. Versiones «fieles» con claims ajenos no se publican sin su pase.
- Lo que se publica sobre una página viva lleva respaldo fechado; nunca se pisa el anterior.

## Listo cuando
PDP y 2 advertoriales publicados, aserción de prohibidos y de huecos limpia, capturas de móvil
aprobadas, galería y regalos subidos, y las URLs escritas en `marca.json → destinos`.

## Qué hay adentro
| carpeta | contenido |
|---|---|
| `references/` | 13 procesos: `runners-imagen`, `prompts-imagen`, `envase-y-packaging`, `galeria`, `fotos-realistas`, `recorte-fondo`, `copy`, `pdp`, `advertoriales-y-listicles`, `regalos`, `traduccion`, `fanpages`, `verificacion-movil` + `INVENTARIO.md` |
| `references/anexos/` | sistema de prompts maestros, banco de 34 estilos, método de fotos realistas, guía de fotos nativas, guía de prompts UGC de reseña |
| `scripts/runners/` | kie (spec, refs locales, mjs nano y GPT 2.5), Codex, Higgsfield (lote y cola de 8) |
| `scripts/envase/`, `galeria/`, `recorte/`, `fotos_realistas/`, `regalos/`, `traduccion/`, `fanpage/` | generadores y arreglos de imagen de Marca4, Marca1 y Marca2 AR |
| `scripts/pdp/`, `scripts/calco/`, `scripts/movil/` | ejemplos de PDP, calco 1:1 y comparadores, medición móvil por CDP |
| `scripts/advertorial/`, `advertorial_cascaron/`, `listicle/` | **duplicados** de la biblioteca (copiados antes del cambio de alcance): ejemplo del proceso, la versión mantenida está en `../../biblioteca/` |
| `scripts/prompts_maestros/` | `gen_matrix.py`: matriz formato × ángulo con el bloque `ANTITYPO` |

Llaves: `KIE_API_KEY` por variable de entorno; Shopify por `creds.json` (`marca.json → shopify.creds`);
Codex y Higgsfield con su sesión de CLI. Ningún secreto en el plugin.

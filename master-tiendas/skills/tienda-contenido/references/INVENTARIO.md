# Inventario · tienda-contenido (cosecha del 17-nov-2026)

Todo se **copió** (los originales siguen sirviendo a marcas vivas). Rutas de origen:
`VP` = `D:\apify\marca4\scripts\` · `VT` = `D:\apify\marca1\` · `AR` = `D:\apify\marca2\argentina\`.

## Secretos
**Ningún secreto inline** en lo copiado (escaneo de EAA…, shpat_/shpss_, sk_/pk_, eyJ…, Bearer, api keys):
- kie: todos leen `os.environ['KIE_API_KEY']` / `process.env.KIE_API_KEY`. No hubo que reemplazar nada.
- Shopify: leen `client_id`/`client_secret` de un `creds.json` en disco (`~/shopify_data/creds.json`
  Marca4-Marca3, `~/shopify_data/marca1/creds.json`, `~/shopify_data/marca2_ar/creds.json`)
  → clave `shopify.creds` de `marca.json`.
- Codex y Higgsfield: sesión logueada de la CLI (sin llave en el código).
- No se copió nada que lea `growth-marca3\secrets\meta-*-token.txt` ni `_tok.txt` (p. ej.
  `adv_monos\_cambia_a_arterias.py`, que es de Meta).

## Ids y rutas escritos a mano (a parametrizar con `marca.json`)
| valor | dónde aparece | clave de `plantillas/marca.example.json` |
|---|---|---|
| tema `123456789012` (Marca3/Marca4) | `pdp/_pdp*.py`, `pdp/_iconos_bullets.py`, `pdp/_sube_fotos_pdp.py`, `envase/_sube_logo.py` | `shopify.tema_id` |
| tema `123456789012` (Marca1) | `pdp/pdp_v3_marca1/_vs.py` | `shopify.tema_id` |
| tema `123456789012` (Marca2 AR) | `calco/_ar.py` | `shopify.tema_id` |
| producto `12345678901234` (Marca4) | `pdp/_pdp.py`, `galeria/_galeria_publica_codex.py` | `shopify.producto_id` |
| página `123456789012` (adv-pared), `123456789012` (adv-arterias-tapadas) | `advertorial/build_adv_ar_ajo.py`, `advertorial/_escasez.py` | `destinos.advertoriales[].page_id` (clave nueva) |
| dominios `ejemplo.com`, `ejemplo.com`, `ejemplo.com`, `ejemplo.com` y handles de PDP (`extracto-de-ajo-japones`, `gotas-marca2`) | builders de advertorial, listicle, PDP, `movil/_mide_movil.py` (URL por defecto) | `marca.dominio`, `shopify.handle`, `destinos.pdp` |
| logo en CDN, URLs `vt-*` en `_urls.json` | builders | `identidad.logo` + `_urls.json` de la marca |
| texto de etiqueta (POUCH, DELETREOS) y paleta (`COLORES`, `#0E5348`, `#7d282b`) | `_spec.py`, `envase/*`, `galeria/*`, `advertorial/build_adv_ar_ajo.py` | `producto.texto_envase`, `identidad.paleta` |
| `OFERTA`, `ESCASEZ`, `PROHIBIDOS`, garantía, precios | `advertorial/*`, `listicle/contenido_dudas.py`, `advertorial_cascaron/*` | `oferta.*`, `voz.prohibidos` |
| rutas absolutas `D:\apify\...`, `D:\videos\...`, `D:\CarpetaAnterior\FOTOS_HF` en `sys.path` y constantes (`REF`, `SHELL`, `U_PDP`, `BASE`, `NUEVAS`) | casi todos | ruta de la marca `tiendas/<slug>/contenido/` + `MASTER_TIENDAS_HOME` |
| rutas de CLI `~/AppData/Roaming/npm/codex.cmd`, `higgsfield.cmd`, Chrome en `C:\Program Files` | runners, `movil/_mide_movil.py` | config de la máquina (no de marca) |

No se añadieron comentarios `# MARCA:` ni se tocó la lógica: esta tabla es la lista de lo que hay que parametrizar.

## Scripts copiados
| copia (`scripts/…`) | origen | para qué |
|---|---|---|
| `runners/kie_gen_spec.py` | `VT\adv_ar_ajo\_gen.py` | **runner kie canónico** de un `_spec.py` (nano-banana-2-1 y GPT 2.5), versiona `_vN`, log de créditos. Elegido sobre `pdp_v3\_gen.py` (solo nano) |
| `runners/kie_gen_spec_refs_locales.py` | `VT\adv_monos\_gen.py` | igual, sube refs locales a kie (`_refs.json`) |
| `runners/batch_keyframes_nb2_kie.mjs` | `D:\videos\` | lote JSON en kie (nano-banana-2) |
| `runners/kf_gpt25.mjs` | `D:\apify\marca2\fanpages\perfil\` | lote GPT Image 2.5 en kie (hay ~10 copias iguales en `D:\videos\VP_*`; se tomó la de fan pages) |
| `runners/_gen_kie_ar.py` | `AR\scripts\_gen_kie.py` | runner kie del funnel AR |
| `runners/batch_fotos_codex.py` | `D:\videos\` | lotes por Codex CLI (STYLE + detección por diferencia) |
| `runners/higgsfield_run_batch.py` | `D:\CarpetaAnterior\FOTOS_HF\run_batch.py` | lote Higgsfield en paralelo |
| `runners/higgsfield_run_cola8.py` | `VT\nativos\imgs_adv\run.py` | submit/poll/status con tope de 8 |
| `prompts_maestros/gen_matrix.py` | `D:\CarpetaAnterior\FOTOS_HF\` | matriz 9 formatos × 6 ángulos con `ANTITYPO` corregido (ejemplo de prompts de estático) |
| `galeria/_galeria_json.py`, `_galeria_vp.py`, `_galeria_codex.py`, `_galeria_publica_codex.py`, `_arregla_galeria.py`, `_visor.py`, `contact_sheet.py` | `VP` | galería PDP: JSON, prosa (ejemplo de lo que falla), mejora Codex, publicar en orden, arreglo de etiqueta, visor móvil, hoja de contacto |
| `galeria/_spec_galeria_ar.py` | `AR\scripts\` | galería AR con GPT 2.5 y dos refs |
| `envase/_mockup_marca4.py`, `_caja_marca4.py`, `_packshot_duo.py`, `_packs_caja.py`, `_arregla_envase.py`, `_adapta_envase_mx.py`, `_arregla_ccular.py`, `_zoom_etiqueta.py`, `_logo.py`, `_sube_logo.py` | `VP` | envase maestro, caja, packshot, packs compuestos, arreglos, trasplante de glifos, zoom, logo |
| `envase/_reetiqueta_livoria.py` | `AR\scripts\` | re-etiquetar un lote con Codex |
| `recorte/_quita_fondo.py`, `_alinea_comparativa.py`, `_recorta_capsulas.py` | `VP` | rembg, escala y línea de base |
| `recorte/chroma.py` | `VT\nativos\imgs_adv\` | croma magenta + spill + sombra |
| `fotos_realistas/prompts_documental_uk.py` | `VT\nativos\imgs_adv\prompts.py` | prompts documentales reales (STYLE + 4 capas) |
| `fotos_realistas/_fotos_marca4.py`, `_escenas.py`, `_fotos_mecanismo.py`, `_ugc.py`, `_ugc_v2_sube.py` | `VP` | set documental, escena del dolor + iconos, macros, UGC, subida y enganche |
| `fotos_realistas/_spec_ugc_pdp.py`, `_spec_realista.py` | `AR\scripts\` | specs UGC y realistas AR |
| `fotos_realistas/kie_ugc_guia.json` | `D:\videos\` | lote UGC de referencia (prompts) |
| `regalos/*` (9) | `VP` | recolor, giftcard, Kaching, ebook y cuponera (contenido + PDF + portada), subida |
| `traduccion/_adapta_pdp.py`, `_traduce_pdp.py` | `VP` | adaptar vs traducir fiel |
| `fanpage/_fp_observatorio.py`, `_fp_genera2.py`, `_fp_compone2.py` | `VP` | identidad de fan page (las v1 `_fp_genera.py`/`_fp_compone.py` no se copiaron: dirección descartada) |
| `fanpage/tomas_perfil_marca2.py` | `D:\apify\marca2\fanpages\perfil\tomas.py` | fotos de perfil de fan pages |
| `movil/_mide_movil.py` | `VP` | Chrome CDP a 390 px (lo importan los de captura) |
| `pdp/_pdp.py`, `_pdp_copy.py`, `_pdp_v2.py`, `_pdp_fix4.py`, `_pdp_subtitulo_movil.py`, `_lee_copies.py`, `_iconos_bullets.py`, `_sube_fotos_pdp.py` | `VP` | ejemplos de PDP sobre plantilla, copy, fixes, subida de fotos |
| `pdp/pdp_v3_marca1/*` (7) | `VT\pdp_v3\` | PDP calco AR del ajo + spec/gen/subida/capturas + helper `_vs.py` (importa `calco/_ar.py`) |
| `calco/_captura.py`, `_capta_bloques.py`, `_compara.py`, `_compara_pdp.py`, `_blinda_css.py`, `_pdp_ar_v3.py`, `_pdp_mapa.py`, `_ar.py` | `AR\scripts\` | captura, comparación de estilos, blindaje CSS, calco de PDP, helper Shopify |

### Duplicados de la biblioteca (copiados antes del cambio de alcance del 17-nov)
La versión mantenida de estos vive en `D:\FabricaTiendas\master-tiendas\biblioteca\` (otro agente).
Aquí quedan como ejemplo del proceso; **no editarlos aquí**:
`advertorial/` (`build_adv_ar_ajo.py`, `_mapa_ajo.py`, `_escasez.py`, `_spec.py`, `_gen.py`, `_sube.py`,
`_pack3.py`, `grok_kie.mjs`, `_advertorial_ar_v2.py`, `_adv_mapa.py`, `plantilla_ar/adv_parts.json`,
`adv.css`, `fb_comments.*`, `variantes/adv_edad/*`, `variantes/adv_monos/*`),
`advertorial_cascaron/*` (5), `listicle/build_lp_dudas.py`, `contenido_dudas.py`,
`plantilla_lp_esceptico.html`, y en parte `calco/_pdp_ar_v3.py` + `_pdp_mapa.py` y `pdp/pdp_v3_marca1/`.

## Anexos copiados (`references/anexos/`)
`SISTEMA_PROMPTS_MAESTROS_MARCA3.md`, `BANCO_ESTILOS_MARCA3.md` (de `D:\CarpetaAnterior\`),
`METODO_FOTOS_REALISTAS.md`, `GUIA_FOTOS_NATIVOS.md` (de `VT\nativos\`),
`guia_prompts_review_realistas.md` (de Descargas, la versión `(1)` de 25 KB, más completa).

## Lo que NO se copió, y por qué
- Parches de un solo uso (ejemplos del proceso, quedan en origen): `VP\_pdp_fix.py`, `_pdp_fix2.py`,
  `_pdp_fix3.py`, `_fix_comparativa*.py` (4), `_fp_genera.py`,
  `_fp_compone.py`, `VT\nativos\imgs_adv\fix_*.py` (8), `fix108.py`, `prompts2.py`, `prompts108.py` (134 KB).
- Tienda/tema (son de `tienda-shopify`): `_rebrand.py`, `_home.py`, `_home_vp.py`, `_footer_politicas.py`,
  `_crea_producto.py`, `_bundles.py`, `_drawer_90.py`, `_widget_93_sube.py`, `_banner_vp.py`,
  `pdp_v3\_etiqueta_tarjeta.py` (etiqueta del checkout).
- Anuncios y lanzamiento (son de `tienda-creativos`): `_hf_2fmt_VP.py` (HERO/EDITORIAL estáticos),
  `gen_mpo.py`, `_lanza_*`, `adv_monos\_cambia_a_arterias.py` (cambia creativos en Meta, lee token),
  `MAPA_CREATIVOS_MARCA3.md` (mapa de campañas de campana1).
- Builders de `adv_pared`, `potencia\adv\`, `nativos\build_adv_*.py`, `nativos\contenido_adv_v2.py`:
  van a la biblioteca de advertoriales.
- Imágenes, PDFs, HTML generados (`build\`, `_LIVE\`, `GALERIA_*.html`), logs, `_urls.json`, `__pycache__`.
- `kf_gpt25.mjs` de `D:\videos\VP_*` (copias iguales) y los keyframes de video: `fabrica-videos`.

## Huecos / POR CONFIRMAR
- El script que partió el HTML del original en `adv_parts.json` no quedó en disco (receta inferida).
- Higgsfield: muchos generadores de Marca4 lo llaman por CLI y hoy no hay créditos; portar a kie
  (mismas refs e inputs) o confirmar saldo.
- La guía UGC original vive en Descargas: no hay copia «oficial» en el repo.

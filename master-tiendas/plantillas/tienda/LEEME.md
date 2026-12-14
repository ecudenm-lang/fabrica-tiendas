# {{NOMBRE}} · `{{SLUG}}` · mapa de la carpeta

Todo lo de esta tienda vive aquí adentro. La única excepción son las llaves: las credenciales de Shopify van en
`~/shopify_data/{{SLUG}}/creds.json` y las de Meta, kie y ElevenLabs donde dice el `CLAUDE.md` de la fábrica.
Nunca se copian a esta carpeta.

| archivo / carpeta | qué va | fase |
|---|---|---|
| `FICHA.md` | **la hoja de una página**: tienda, dominio, ids de Shopify y Meta, links de artifacts, costos, pendientes. Lo primero que se lee | todas |
| `DIARIO.md` | la crónica con fecha: qué se hizo, ids, costos, lecciones | todas |
| `ESTADO.json` | fase actual, compuertas, tareas humanas (lo lee la directora) | todas |
| `marca.json` | el contrato de datos de la marca (lo leen los scripts) | todas |
| `CHECKLIST_HUMANO.md` | lo que tiene que hacer una persona: pagar, OAuth, BM, dominio | 0 |
| `ref/` | la tienda de referencia bajada: JSON de productos y páginas, DOM, assets de su tema | 1 · tienda |
| `shopify/` | scripts y mapas de la tienda propia: `_sh.py`, `crea_productos.py`, `construye_tema.py`, `idmap.json`, `filemap.json` | 1 · tienda |
| `marca/` | logo, favicon, tipografías, `logo.py` · `marca/redes/` perfil, portada y logo de checkout | 2 · marca |
| `research/` | `competencia.md` + `ads/` (corpus, clasificación, análisis, página de medios) | 3 · research |
| `creativos/olaN/` | la ola de videos: `_comun/`, un `BN_<angulo>/` por batch, `refs/`, puertas | 4 · videos |
| `lanzamientos/olaN/` | el script de carga a Meta, `config.json`, `_ids.json` (campaña, adsets, anuncios) | 5 · lanzamiento |
| `entregables/` | **lo terminado, listo para usar**: `videos/olaN/` (los que se subieron), `marca/`, `fotos/` | — |

Regla: lo que está en `entregables/` es lo que salió a la calle. Los borradores y versiones descartadas se quedan
en `creativos/`.

# Edición masiva de anuncios vivos (cambio de oferta, precio o utm)

Cuando cambia la oferta (precio en la imagen o en el copy) o falta algo en el link, se **editan los
mismos anuncios** (no se crean adsets nuevos): se crea un creativo nuevo y se le asigna al anuncio.

## Caso real: BOFU a la oferta nueva (25-oct-2026)

`scripts/edicion-masiva/_edita_799.py` (original `D:\apify\marca1\lanzamiento_bofu\_edita_799.py`):
los 7 BOFU de «RT | BOFU AJO10 | MX» pasan de 1+1 $699 a 1+1 $799 y la campaña se prende a $40/día.

```bash
export META_TOKEN=EAA...
python _edita_799.py             # sube imágenes nuevas, crea creativos y los asigna (resumible, _RT_799_IDS.json)
python _edita_799.py --previews  # un link de preview por anuncio (_PREVIEWS_799.txt)
python _edita_799.py --activar   # campaña ACTIVE con presupuesto → adsets → anuncios
```

- Copy: reemplazo literal de cifras (`precio()`: $699→$799, $350→$400) en textos y títulos.
- Imágenes: las que muestran precio se regeneraron (nano, solo cambian las cifras) y se suben
  convertidas a JPG con ffmpeg; las que no dicen precio conservan su hash.
- El creativo se arma con el mismo lanzador que creó los anuncios: **depende de `_lanza.py`**
  (copiado al lado) y de sus archivos `_PLAN.json`, `_META_IDS.json`, `_LANZAMIENTO_IDS.json`,
  `_RT_IDS.json` y de la carpeta `D:\apify\marca1\bofu\gen799` (no copiados: datos del lanzamiento).
- Mismo link (`/discount/AJO10?redirect=…` con utm AFUERA), misma página.

## Reglas

- **Cambiar el creativo deja el anuncio PAUSED** y en revisión: al final hay que activar y verificar.
- `(#613)`: una escritura cada 30 s por anuncio; dejar `time.sleep` entre anuncios.
- Si el cambio es solo de link/utm, **reusar el mismo post** (`object_story_id`) para conservar likes y
  comentarios: ese es el método de `tienda-medicion/scripts/utm/_pone_utm.py`.
- Resumible siempre: ids y estado por anuncio en un JSON (`creative_id`, `asignado`), para retomar sin duplicar.
- Antes de editar a mano en masa, preview y aviso al usuario si cambia el precio que ve el cliente.

## Otros cambios masivos documentados

- Utm a todos los encendidos de una cuenta (27-oct): `tienda-medicion/references/pixel-y-utm.md`.
- Techo de puja de toda la Zombie: `scripts/zombie/_baja_bid.py` (`paso-a-zombie.md`).
- Encender/pausar varias campañas a la vez: `scripts/copia-cuentas/_campanas_on_off.py`.

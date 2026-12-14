# Quitar el fondo: rembg para lo que existe, croma magenta para lo que se genera

## Regla
- Imagen que **ya existe** → `rembg` (U2Net), siempre (aprobado por el usuario 30-ago: «que siempre uses ese»).
- Imagen que se **genera** para recortar → generarla sobre **magenta puro #FF00FF** y hacer croma con supresión de spill.
- Nunca umbral de luminancia (agujerea etiquetas blancas) ni inundación desde los bordes (se cuela por tapas blancas). Nunca recortar sobre negro (halo).

## rembg
```
pip install rembg onnxruntime
python scripts/recorte/_quita_fondo.py      # recorta y normaliza a la misma altura
```
`from rembg import remove; remove(Image.open(x).convert('RGB'))` → PNG con alfa; luego recortar
al `getbbox()` del canal A. Excepción conocida: rembg se comía una bolsa blanca de Marca1 →
se rehízo con GPT 2.5 con fondo transparente (CLAUDE.md, pizarras).

## Croma magenta
`scripts/recorte/chroma.py` (`submit` / `poll` / `montar`). Fondo dictado así:
> The background is a completely flat, uniform, solid pure magenta, hex #FF00FF, filling the whole frame edge to edge. No gradient, no vignette, no texture, no shadow cast onto the background...

1. Alfa por distancia al croma con rampa ~60-150 en el borde.
2. **Quitar el spill**: en el borde, si `(R+B)/2 > G`, bajar R y B (el tinte magenta delata el recorte).
3. Montar sobre el fondo final **con sombra suave** debajo.
Elegir el croma por producto: verde no sirve si hay perejil o vegetales. Si el producto tiene
zonas del color del fondo final (pouch granate sobre tarjeta granate), se funde aunque el recorte
sea perfecto: se arregla con la sombra.

## Escala y línea de base (comparativas, filas de Kaching)
`scripts/recorte/_alinea_comparativa.py` (31-ago):
1. Igualar la caja envolvente **no** es igualar la escala: separar objetos por los valles del
   perfil de columnas y escalar cada lado por **su objeto más alto**.
2. Todos los objetos, de los dos lados, sobre **una única línea de base**.
3. Los dos PNG con **el mismo lienzo** (1180×900): con anchos distintos el navegador los escala distinto.
`_recorta_capsulas.py`: recortar productos reales de la competencia de una foto real antes que generarlos.

Piezas que se ven en fila (regalos de Kaching): 500×500, lado mayor al 88 %, sin fondo; rembg solo
donde hay fondo plano, respetar el alfa que ya traen (`scripts/regalos/_regalos_kaching.py`).

En la tienda: hueco de imagen de la comparativa con **alto fijo + `object-fit:contain`**, y nada de
`loading="lazy"` con `height:100%` (queda en 0×0 y nunca carga; `despierta()` en accent_fix).

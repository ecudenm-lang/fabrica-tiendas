# Regalos de la oferta: camión, caja, giftcard, ebook y cuponera

Los regalos se ven en el widget de Kaching y en la PDP. Marca4 (31-ago) portó las cuatro
piezas del ajo y escribió el ebook de cero. URLs en un `_urls.json` de la carpeta de regalos.

| pieza | cómo | script |
|---|---|---|
| camión de envío gratis, caja de regalo | **recolorear** al color de la marca | `scripts/regalos/_recolorea_regalos.py` |
| giftcard | editar la pieza: lazo al color + wordmark + cifra | `_giftcard_vp.py` |
| portada del ebook | generada sobre el molde de la anterior (dos refs) | `_ebook_portada.py` |
| ebook entero | texto aparte + maqueta HTML → PDF con Chrome | `_ebook_contenido.py` + `_ebook_pdf.py` |
| cuponera (ebook-regalo de cupones reales del país) | idem | `_cuponera_contenido.py` + `_cuponera_pdf.py` |
| versiones para Kaching | 500×500, sin fondo, misma escala | `_regalos_kaching.py` |
| subida | Archivos de Shopify + PDF | `_sube_regalos.py` |

## Recolorear es mejor que regenerar cuando solo falla el color
Rotación de tono en HSV sobre la familia del color viejo (rojo: tono >330 o <25 con saturación
≥0,12), **conservando V** (ahí vive el sombreado, el brillo del raso, el contorno). Grises y
blancos quedan fuera solos. Comprimir saturación (0,88) si el color nuevo es más apagado. El verde
a igual V se ve más claro que el rojo: **comparar las variantes sobre el fondo real** (V×1,00 /
×0,84 / ×0,72; la más oscura desaparecía sobre las secciones del tema).

## Parchear un fondo con degradado (borrar un wordmark viejo)
Coser por **las dos costuras**: rampa lineal entre la fila justo encima y la justo debajo del
hueco. Un factor único de una ventana falla si la ventana pilla otro elemento; copiar en vertical
conserva el degradado horizontal. Donde una costura toca un filete, usar solo la otra.

## Ebook / cuponera a PDF
- El texto vive separado de la maqueta (`*_contenido.py`), igual que los builders.
- HTML + Chrome headless: `chrome --headless=new --print-to-pdf=<salida.pdf> --user-data-dir=<temp> <archivo.html>`.
  Respeta `@page` (A5 real, saltos limpios). `--user-data-dir` temporal para no tocar el perfil del usuario.
- A5, paleta del envase, serif para cuerpo largo, cada capítulo en página nueva (`break-before`),
  portada a página entera sin texto encima.
- Cuponera: cada cupón es un ticket (talón con la cifra, perforado, condición, cómo cobrarlo,
  **fecha de verificación en cada cupón**); ofertas reales del país, verificadas.
- Un carácter roto en la portada → `_arregla_envase.py` y, si sobrevive, trasplante de glifos
  (`envase-y-packaging.md`).

## Piezas de Kaching
Mismo lienzo y misma proporción de ocupación: si una lleva fondo y otra no, o una ocupa el 95 % y
otra el 60 %, la fila se ve torcida. rembg solo donde hay fondo plano. Engancharlas en Kaching es
manual (panel de la app; ver memoria `kaching-por-chrome-computer`).

## Abierto conocido (31-ago)
Elegir giftcard con la cifra en dólares o en moneda local; el ebook subido como PDF pero no creado
como producto (la cuponera sí: `_sube_cuponera.py` calca el producto del ebook creado a mano). POR CONFIRMAR estado actual.

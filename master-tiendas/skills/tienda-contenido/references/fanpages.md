# Imágenes para fan pages (páginas nativas de Facebook)

Las páginas que publican los anuncios de advertorial son **páginas nativas** (divulgación, comunidad),
no la marca: «Observatorio de Salud Visual» (Marca4), «Mi Camino al Bienestar», «Nosotras y La
Hinchazón», «El Camino del Hombre Sano» (Marca2), «Comunidad de apoyo a la presión arterial»
(Marca1). Crear la página y su BM es humano; aquí solo van foto de perfil y portada.

## Reglas (Marca4, sep-2026)
1. **No puede parecer la marca**: paleta propia, sin el color del envase (si no, el lector ata las
   dos cosas y cae el camuflaje). Observatorio = azul petróleo + oro apagado (registro académico).
2. **El texto se COMPONE en código, no se genera** (Pillow, dibujado a 4× y reducido para el
   antialiasing). El generador solo puede estropear letras.
3. **Perfil**: se ve a **40 px** en el feed → nada de palabras ni detalles finos. Monograma de 2-3
   letras sobre color plano (lo que hacen las revistas), o una foto con el sujeto al centro.
   1024×1024, nada importante fuera del círculo. Fondo «tinta» (claro sobre oscuro) recorta mejor
   contra el feed blanco que «papel»: generar las dos y comparar a tamaño real.
4. **Portada**: 1640×624, lo importante en la banda central (móvil recorta a los lados, escritorio
   abajo). Sujeto a la derecha, dos tercios izquierdos limpios para componer el título.
5. Dirección: **fotografía** editorial, no ilustración. Las dos primeras (oro sobre azul con latón
   y polvo en el haz → cartel de cine; lámina anatómica → dibujo) las cortó el usuario.

Scripts: `scripts/fanpage/_fp_observatorio.py` (identidad y medidas), `_fp_genera2.py` (foto de
portada, opciones `instrumento` / `escritorio`, Higgsfield 2K), `_fp_compone2.py` (compone título y
monogramas sobre la foto).

## Fotos de perfil de páginas de comunidad (Marca2, 26-oct)
`scripts/fanpage/tomas_perfil_marca2.py` arma `tomas.json` (6 por página) y se generan con
`runners/kf_gpt25.mjs tomas.json 1K` (GPT Image 2.5, ~6 cr c/u). STYLE documental + «The main
subject sits in the center of the square frame and fills the middle, because it will be cropped
to a small circle» + «no brand labels». Sin caras (manos, de espaldas, objetos): manos de mujeres
con tazas de té (Nosotras), botas de trekking en los Andes, termo sobre una roca (Hombre Sano).
Detalles del país dictados (oilcloth floral, valle de Santiago, cordillera).

Compuerta: opciones en un artifact a tamaño real (40 px y 1640 px) antes de que el humano las suba.

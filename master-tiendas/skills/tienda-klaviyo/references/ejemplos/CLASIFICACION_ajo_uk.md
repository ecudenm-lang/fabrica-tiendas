# Las 21 imágenes de los correos, vistas una por una

Vistas el 25-ago antes de generar nada. **La conclusión cambia la herramienta**: no son 21
fotos. Son tres cosas distintas y cada una se produce de forma distinta.

## Lo que descubrí mirándolas

**El mensaje del producto vive DENTRO de las imágenes, no en el HTML.** Mi auditoría del
HTML no encontró la palabra «cinnamon» ni una vez — porque *"YOUR BLOOD SUGAR IN BALANCE ·
True Ceylon Cinnamon"* está rasterizado en un JPEG. Por eso los correos parecían no vender
nada y sí venden.

**Casi todas son composiciones foto + tipografía.** Muchas llevan 8, 12 y hasta 20 elementos
de texto. Generarlas con un modelo de imagen es la decisión equivocada: ya sabemos que el
techo legible es **nueve** elementos, y aquí hay una con veinte.

## Tres grupos

### A · Tipografía pura, contenido de MARCA (6) → solo recolorear
No dicen nada de canela. Se rehacen igual, en granate, con el mismo texto.

| archivo | qué dice | dónde |
|---|---|---|
| `02_79171a9e` | ANY QUESTIONS? · We're here to help | CART-E1, E2 |
| `02_3aa91bdb` | DID YOU LEAVE SOMETHING IN YOUR BASKET? | CART-E2, E4 |
| `01_b7920e7f` | STILL AVAILABLE · caja de marca | CART-E4 |
| `01_94372bb6` | THANK YOU FOR YOUR ORDER · bolsa de marca | POSTPURCHASE-E1 |
| `01_2c08ebd9` | WANT TO CONTINUE YOUR ROUTINE? · THANKS5 | POSTPURCHASE-E8 |
| `01_f934a572` | YOUR 10% WELCOME EXPIRES TOMORROW | WELCOME-E7 |

### B · Foto + tipografía, contenido de MARCA (6) → foto nueva + tipo recompuesto
La foto se cambia por gente británica en contexto de presión; el texto se conserva.

| archivo | qué dice | dónde |
|---|---|---|
| `03_d118e022` | YOUR MARCA3 IS ON ITS WAY · camión | PP-E4, E5, E6 |
| `03_7dbbe6a6` | 12,400 PEOPLE LIKE YOU · mujer con taza | PP-E7, WB-E1, E2 |
| `01_70300d51` | GOOD TO SEE YOU AGAIN · mujer con taza | POSTPURCHASE-E2 |
| `01_4f5521f8` | VIP CIRCLE · 10% forever · avión de marca | POSTPURCHASE-E3 |
| `01_302b32bf` | A little something... · THANKS5 · pareja | POSTPURCHASE-E7 |
| `03_11a4118b` | OVER 12.400 · **★ 4.8 out of 5** | PP-E3, WEL-E2, E6 |

### C · Producto y/o mensaje de CANELA (9) → rehacer de cero para el ajo
Aquí está el trabajo de verdad: pouch del ajo, y el mensaje pasa de azúcar a presión.

| archivo | qué dice hoy | dónde |
|---|---|---|
| `08_6a8b8a63` | FREE SHIPPING **ON PACKS OF TWO BOTTLES OR MORE** | 8 correos |
| `06_223eadf8` | YOUR BLOOD SUGAR IN BALANCE · *True Ceylon Cinnamon* | 6 correos |
| `04_ae299bb2` | WHAT MOST ARE CHOOSING · 2 pouches de canela | 4 correos |
| `03_11a14206` | 5 THINGS WORTH KNOWING · Ceylon/cassia, MCT, 12:1 | PP-E4, E5, E6 |
| `02_ed510446` | IT'S STILL HERE WAITING FOR YOU · pouch + ramas | BROWSE-E1, CART-E1 |
| `02_7a691efc` | FAQ · 4 tarjetas · contacto@ | PP-E1, E2 |
| `01_9703468a` | 10% OFF YOUR FIRST ORDER · mujer con pouch | WELCOME-E1 |
| `01_1b7f4801` | YOUR BASKET IS ABOUT TO CLOSE · pouch + té | CART-E3 |
| `01_34f2657e` | WE ARE ADDING FREE DELIVERY · 2 pouches canela | WINBACK-E2 |

## Errores que arrastran y NO se copian

1. **`FREE SHIPPING ON PACKS OF TWO BOTTLES OR MORE`** — falso para el ajo: el envío UK es
   gratis en **todos** los pedidos, y es tierra virgen (0,4% de la competencia lo menciona).
   Igual en `WINBACK-E2`, que lo presenta como un extra de 48 h.
2. **`★ 4.8 out of 5`** — el nuestro es **4,7**. Contradice la PDP.
3. **`OVER 12.400`** con punto europeo. En UK va con coma: **12,400**.
4. **`60 SOFTGELS`** en el pouch de canela. Hay que confirmar el número del pouch del ajo
   antes de dibujarlo, no heredarlo.
5. Todo el `MCT`, `Ceylon`, `cassia`, `12:1`, `cinnamaldehyde` y `blood sugar` se va: en el
   ajo el MCT y los mg de SAC están **prohibidos**.

## Cómo se produce cada grupo

- **La capa de TIPO se compone en código** (HTML/CSS renderizado), no se genera. Así el texto
  sale nítido, el copy es exacto, la paleta es exacta y se puede corregir sin gastar créditos.
  Es lo mismo que ya hacemos con las listicles.
- **La capa de FOTO** sí se genera (gente británica, contexto de presión) o se toma de la
  biblioteca del ajo que ya está en el CDN.
- **El pouch del ajo va por referencia**, con `reproduce the pouch label EXACTLY, do not
  rewrite pouch text`. Si sale mal la etiqueta, se regenera esa pieza y nada más.

## Los 5 de cromo que se reutilizan tal cual

`1ae51d6c` pie de página · `7af4a499` logo · `af9f4d66` y `fabced42` separadores en blanco ·
`instagram_96`. El icono se queda; lo que hay que arreglar es su **enlace**, que apunta a
`instagram.com/marca2.core`.

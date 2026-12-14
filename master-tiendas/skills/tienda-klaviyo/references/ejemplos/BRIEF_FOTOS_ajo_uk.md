# Brief de las fotos de los correos del ajo UK

## El registro: STOCK FELIZ — y va al CONTRARIO del método de los anuncios

Decisión del usuario, y hay que dejarla escrita porque colisiona de frente con
`METODO_FOTOS_REALISTAS.md`: ahí la constante `STYLE` **prohíbe explícitamente** parecer foto
de banco (nada de professional, cinematic, studio lighting, DSLR). **Aquí es lo que se
quiere.** No es un descuido: son dos trabajos distintos.

| | anuncios nativos | correos |
|---|---|---|
| a quién | desconocido en frío, escéptico | ya hizo clic, o ya compró |
| qué tiene que hacer la foto | no parecer un anuncio | dar calidez y confianza de marca |
| registro | documental, móvil, luz disponible, defectos | **luminoso, limpio, gente sonriendo** |

**Si alguien "corrige" estas fotos aplicando el `STYLE` documental, las rompe.**

## Constante de estilo para ESTOS prompts

```
bright airy commercial photography, soft diffused daylight, clean uncluttered background,
warm and optimistic, genuine relaxed smile, shallow depth of field, high key,
professional lifestyle photography, sharp and polished
```

Y la gente: **británica, 50-70 años**, ropa neutra en tonos crema/blanco/azul suave, casas
luminosas de aspecto británico. Nada de tensiómetros ni cajas de pastillas: eso es del mundo
de los anuncios y en el correo mete miedo donde toca tranquilidad.

## Reglas que no cambian

- **El pouch SIEMPRE por referencia**, con `reproduce the pouch label EXACTLY, do not rewrite
  pouch text`. Referencia: `D:\videos\assets\pouch_uk\_ref_solo_pouch.png`.
  La etiqueta dice: MARCA3 · **Odourless Aged Garlic Extract** · Aged 24 Months ·
  Natural Daily Immune Support · 24-Month Aged Fermentation Process · Cardiovascular Health
  Support · Gluten Free · GMO Free · LAB Tested · High Potency · **Food Supplement · 30
  SOFTGELS**.
- **Sin texto en la imagen generada.** La capa de tipo se compone después en código. Si el
  modelo mete letras, hay que re-tirar: es lo que ensucia la composición.
- Si sale mal la etiqueta, se regenera **esa** pieza y nada más. Son 2 créditos.

## Las 12 fotos

### Objetos de marca (3)

| id | qué | va en |
|---|---|---|
| `F01` | Bolsa de papel crema con asas de cordón, logo MARCA3 **en granate** grabado, sobre fondo blanco con sombra suave, producto de estudio | A4, A5 |
| `F02` | Caja de regalo crema con tapa deslizante, logo MARCA3 en granate en relieve, tirador de cinta, tres cuartos, fondo blanco | A3 |
| `F03` | Furgoneta de reparto blanca en movimiento, fondo desenfocado de calle británica, luz de día, lateral limpio sin rótulos | B1, C1 |

### Personas (5)

| id | qué | va en |
|---|---|---|
| `F04` | Mujer británica ~55, pelo canoso rizado, camisa vaquera, sentada en butaca clara con taza entre las manos, sonriendo a cámara, salón luminoso | B2 |
| `F05` | Mujer británica ~58, pelo corto, camisa blanca, taza en la mano, mirando por la ventana, cocina luminosa, sonrisa serena | B3 |
| `F06` | Pareja británica ~62, abrazados en un sofá claro, los dos sonriendo a cámara, salón cálido y ordenado | B5 |
| `F07` | Cuatro británicos de 55-70, dos hombres y dos mujeres, abrazados, riendo, al aire libre con cielo claro, ropa crema y beige | B6 |
| `F08` | Mujer británica ~52, jersey crema, **sosteniendo el pouch del ajo con las dos manos** a la altura del pecho, sonriendo, fondo granate liso de estudio | C7 |

### Producto (4)

| id | qué | va en |
|---|---|---|
| `F09` | **Dos pouches** del ajo, uno delante y otro detrás desenfocado, sobre fondo degradado crema, luz de estudio suave | C3, C9 |
| `F10` | Pouch del ajo de pie sobre una mesa de madera clara, con **dos o tres cabezas de ajo enteras y unas hojas de perejil** al lado como bodegón, luz de ventana | C5 |
| `F11` | Pouch del ajo junto a **una taza de té inglés** en platillo de porcelana, mesa clara, luz suave de mañana | C8 |
| `F12` | Avión privado blanco sobre un mar de nubes, luz dorada suave, lateral limpio | B4 |

### Y una que NO se genera

`F13` era el hero de C2 (*"YOUR BLOOD SUGAR IN BALANCE"* con mujer y taza). Se resuelve con
**F04** más la capa de tipo nueva, que en el ajo dirá algo sobre la presión y la pared, no
sobre el azúcar. No hace falta una foto más.

## Verificación de cada pieza (esto lo hace el agente, a ojo)

1. ¿Se lee la etiqueta del pouch **exacta**, con «Odourless Aged Garlic Extract», «Aged 24
   Months» y «30 SOFTGELS»? Si hay una letra inventada, se re-tira.
2. ¿Hay **texto** que el modelo haya metido por su cuenta? Si sí, se re-tira.
3. ¿La persona es británica, de la edad pedida, y **sonríe de verdad**? Si sale seria o
   demasiado joven, se re-tira.
4. ¿El fondo está limpio y luminoso, sin cosas de más?
5. ¿Hay manos con dedos raros o el producto deformado?

Tabla de salida: `id · OK / re-tirar · por qué`.

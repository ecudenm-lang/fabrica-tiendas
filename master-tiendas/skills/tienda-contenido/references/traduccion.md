# Traducir o adaptar envase y fotos a otro idioma o mercado

## Dos productos distintos: ADAPTAR vs TRADUCIR FIEL
| | adaptar | traducir fiel |
|---|---|---|
| script | `scripts/traduccion/_adapta_pdp.py` → `assets/pdp_es/` | `scripts/traduccion/_traduce_pdp.py` → `assets/pdp_es_fiel/` |
| qué hace | reescribe lo que no podemos sostener; cada pieza anota qué claim cayó y por qué; lo que quedó fuera va en `FUERA` con el motivo | palabra por palabra, claims incluidos |
| para qué | publicar | material EN BRUTO para que el equipo de compliance del usuario estudie y edite |

Las dos conviven a propósito (decisión del usuario, 30-ago). Lo de la versión fiel no se publica
sin ese pase. Lo único que no se traduce nunca: sellos de organismos reales (FDA Registered Facility).

**Cómo** (las dos): dos referencias por pieza — el ORIGINAL (composición, retícula, ritmo ya
probados) + NUESTRO packshot congelado (el envase no se vuelve a tirar). 2K siempre (todas llevan
texto). JPG → PNG antes de subir (`a_png()`, cachea en `_png/`).
```
python -u _adapta_pdp.py A1_beneficios A3_ficha     # o todas
```

## Envase y fotos de producto a otro idioma (Marca3 UK/FR, jul-2026)
Modelo: **solo gpt_image** (`gpt_image_2` quality high). Nano garabatea y deja títulos sin traducir.
1. **El envase canónico primero**: traducir el mockup maestro al idioma destino (3:4) y
   congelarlo (`POUCH_ingles.png`). Regla de marca por mercado: en FR todo en francés menos
   «CEYLON CINNAMON» («lo único en inglés es Ceylon Cinnamon»).
2. Cada foto: `--image <foto_original> --image <envase_traducido> --aspect_ratio 1:1 --resolution 2k --quality high`
   con «recreate identical layout, translate ALL text to <idioma>, use 2nd ref as the correct pouch».
3. **Personas del mercado**: en fotos con gente o manos, «the person/hands must be WHITE/Caucasian,
   fair skin, European» (las originales eran latinas).
4. Cola de gpt_image_2 lenta: sin `--wait`, guardar uuid, `generate get <id>`.
5. Reemplazar las fotos del producto del mercado por Graph API (DELETE images + POST attachment).
   La tienda multi-idioma (Markets, subcarpeta `/en-uk`, `translationsRegister`) es de `tienda-shopify`.

Ojo de locale: `/pages/*` sirve el idioma primario; solo la subcarpeta del mercado sirve el otro idioma.

## Adaptar el envase de piezas ajenas a otro país
`scripts/envase/_adapta_envase_mx.py` + `_arregla_envase.py` (tres refs: pieza + frasco + caja).
Los videos que ya enseñan un envase **no** se pueden adaptar así: se relanzan asumiéndolo o se rehacen.

## Copy a otro país (mismo idioma)
Patrón de `scripts/advertorial_cascaron/_advertorial_mx.py`: NO reescribir el copy que convierte;
montar el documento completo y pasar sustituciones de país sobre el HTML final (precio, enlace,
ciudades de las reseñas, léxico: pabellón→quirófano, control→revisión, marido→esposo, pedir
hora→pedir cita, letra chica→letra chiquita), y listar las sobras antes de publicar.
Chilenismos inversos: gafas→lentes, móvil→celular, conducir→manejar, coste→costo.

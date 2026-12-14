# Paso a la Zombie (COST_CAP con el mismo post)

**Solo lo que pide el usuario.** Se manda a la Zombie un anuncio probado que en la CBO quedó caro
(CPA alto) o que se quiere seguir explotando con techo de costo. Se usa el **MISMO `creative_id`**:
mismo post, mismo copy y enlace, **prueba social intacta**.

Dos variantes reales:

| | Marca1 (`scripts/zombie/_pasa_zombie_marca1.py`) | Marca2 (`scripts/zombie/_pasa_zombie_marca2.py`) |
|---|---|---|
| unidad | **un adset por ANUNCIO** activo del adset de origen | **un adset por ADSET** de origen, con todos sus anuncios activos |
| nombre | `BATCH #NN \| ZOMBIE \| <PREFIJO> \| <HOOK>` (hook = 3er tramo del nombre del anuncio) | nombre del adset + « · Z» |
| configuración | copiada de un adset **MOLDE** de la Zombie (bid_strategy, `bid_amount`, optimización, píxel, targeting, atribución) | copiada del adset de ORIGEN + `bid_amount = TOPE` (950) |
| origen | **se pausa** en la CBO al activar | **no se toca** (la CBO de origen ya estaba apagada) |
| se salta | anuncios no ACTIVE | anuncios no ACTIVE, DISAPPROVED o WITH_ISSUES (los lista como «fuera») |
| campaña | «Marca1 · ZOMBIE · MX» `123456789012345678`, techo $15 por adset | `CBO_Zombie_BidCap_04.10` `123456789012345678`. **NUNCA la Zombie vieja `123456789012345678` (pausada)** |

## Uso

```bash
export META_TOKEN=EAA...
# 1) editar en el script: ORIGEN (adset → prefijo en Marca1; campaña en Marca2), ZOMBIE, MOLDE/TOPE
python _pasa_zombie_marca1.py            # crea en PAUSED, resumible (_ZOMBIE_IDS.json)
python _pasa_zombie_marca1.py --activar  # enciende adset y anuncio en la Zombie y pausa el origen
```

En el script de Marca1 se dejan comentadas las tandas anteriores dentro de `ORIGEN` (historial:
12-oct #82 y #58; 19-oct #95, #97, #84, #101; 20-oct #72). `--activar` solo toca los de la tanda actual.

## Cambiar el techo de todos los adsets de la Zombie

`scripts/zombie/_baja_bid.py <centavos>` → pone `bid_amount` a todos los adsets de la Zombie y verifica
que quedó (13-oct: `python _baja_bid.py 1500` = $15). El techo sale de la ficha: **0,8 × M**.

## Elegir qué pasa (cuando el usuario pide «los mejores»)

Ejemplo del 05-nov (Zombie top 10 en DLG): **top por gasto de vida con ROAS ≥ ROAS de equilibrio**
(1,37). Se anotan los que quedaron fuera por poco y por qué.

## Trampas

- El público «RT - 30 DÍAS / -PUR» de PANDA 7 usaba un píxel VIEJO y tenía 20 personas: no se usa;
  la Zombie y la RT van con público abierto.
- `(#613)`: una escritura cada 30 s sobre el mismo anuncio; el script espera 60 s y reintenta.
- Verificar al final en la cuenta (adsets y anuncios ACTIVE, origen PAUSED), no en la salida del script.
- Registrar los ids (`_ZOMBIE_IDS.json`) y anotar en el diario de la marca.

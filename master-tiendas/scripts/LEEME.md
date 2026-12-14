# scripts/ (comunes)

Aquí van SOLO las herramientas que usan todas las fases. Los scripts de cada proceso viven
dentro de su skill (`skills/tienda-<fase>/scripts/`), junto a las instrucciones de cómo se usan.

## Previsto (sprint 1)

| script | qué hace |
|---|---|
| `comun/marca.py` | carga `tiendas/<slug>/marca.json`, valida que estén las claves que pide cada fase y avisa de las que están en `null` |
| `comun/conexiones.py` | entrega clientes listos por marca: `shopify(slug)`, `meta(slug)`, `klaviyo(slug)`, `clickup(slug)`, `kie()`; llaves desde el entorno |
| `comun/estado.py` | lee y escribe `ESTADO.json` (paso hecho, ids, compuerta), siempre después de cada paso |

## Regla para volver genérico un script de fase

Hoy los scripts de las skills son copias fieles de las marcas, con sus ids adentro. Pasa a
«genérico» cuando:
- recibe `--marca <slug>` y lee todo de `marca.json` (cero ids escritos a mano);
- tiene `--seco` si escribe en algo externo;
- es resumible (ids guardados después de cada paso);
- deja backup antes de pisar algo;
- se probó en `--seco` contra una marca viva y hace lo mismo que el original.

## nueva_tienda.py
Crea `tiendas/<slug>/` desde `plantillas/tienda/` (FICHA, LEEME, DIARIO, ESTADO, marca.json, checklist y carpetas por fase). No pisa una carpeta existente.
`python nueva_tienda.py <slug> --nombre "Mi Marca" --ref <url de la referencia>`

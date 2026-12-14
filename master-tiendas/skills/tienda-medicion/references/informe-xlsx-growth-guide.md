# Informe XLSX «Growth Guide» (plantilla de Marca2)

Reporte en Excel de la cuenta de Meta con el formato de la plantilla
`MARCA2 CHILE - Growth Guide '26.xlsx` (una fila por anuncio o adset: Status · Avatar · Mass Desire ·
Awareness · bloque de métricas ROAS/CPA/CPM/CVR/AOV/CTR/Hook/Hold · Learnings · Copy). Se usó con
Marca3 (jul-2026). Hoy el hub y la Growth Guide web lo reemplazan en el día a día; el XLSX sirve
cuando alguien pide «el Excel».

Scripts en `scripts/reporte-xlsx/` (originales `D:\CarpetaAnterior\reporte_meta\`):

| script | qué hace |
|---|---|
| `_transform_7d.py` | convierte la salida de `ads_get_ad_entities` (MCP `meta-ads-local`, guardada como tool-result) en `_mx_ads_7d.json`. La ruta `SRC` es la de un tool-result concreto: cambiarla |
| `build_xml_mx7d.py` | **el canónico (10-jul)**: arma el XLSX POR ADSET por cirugía XML. Lee `_mx_ads_7d.json` y `_mx_adsets_7d.json`; master en `SRC` (Descargas); salida en `GG_OUT` o junto al script |
| `build_xml.py` | el original por anuncio (04-jul), mismo método |
| `bz_knowledge.py` | helpers de clasificación (avatar, awareness, batch, formato) con fallbacks por nombre. Es conocimiento de Marca3 (canela): **para otra marca se reescriben los mapas** |

## El método que funciona: cirugía XML, NO openpyxl

Se descomprime el master, se reemplazan SOLO las filas de datos en los `sheetN.xml` y se vuelve a
comprimir el resto byte-idéntico → estilos, formatos y desplegables intactos. openpyxl reescribe el
libro entero y degrada la plantilla (nació en Google Sheets).

Mapa hojas → XML del master: Overview=sheet1, CRO=sheet2, CRO Roadmap=sheet3, VT1/ES=sheet5,
VT2/MX=sheet6, Avatars=sheet7, Mass Desires=sheet8, Awareness=sheet9, Features=sheet10, Creators=sheet11.

## Dos bugs de la plantilla (arreglar SIEMPRE)

1. Los desplegables de **Avatar (col E) y Mass Desire (col F)** usan referencias cross-hoja directas
   (`Avatars!$B$1:$F$1`), que Excel prohíbe en `dataValidation` y descarta EN SILENCIO. Arreglo: crear
   `<definedNames>` en `workbook.xml` (AvatarsList, DesiresList) y apuntar los `<formula1>` a esos
   nombres en las 4 hojas afectadas (sheet2/5/6/10). Verificar 0 refs cross-hoja restantes.
2. `Avatars!F1` traía una URL de Google Drive basura → limpiar y usar el rango B1:E1.

No-bug: si «los desplegables no salen» pero el XML está bien, es formato (wrap + filas altas los tapan).

## Datos

El master `.xlsx` no se copia al plugin (es un archivo de datos, no plantilla de texto): pedirlo al
usuario o tomarlo de `C:\Users\<usuario>\Downloads\MARCA2 CHILE - Growth Guide '26.xlsx`. Última corrida:
MX 7 días (3-9 jul), 45 adsets, gasto $2.088, ROAS 1,41.

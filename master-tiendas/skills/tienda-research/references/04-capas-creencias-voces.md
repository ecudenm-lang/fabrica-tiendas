# 04 · Medir capas (sub-avatares), creencias y voces

Fuentes: `metodo-research-a-spine.md` FASES 4-6, `ARCHIVO_AJO_CANELA.md` (20-21 ago), salidas reales en
`D:\apify\marca1\reports\` (`CAPAS_FINAL.md`, `voces_capas.md`, `ANGULOS_VOC.md`). Scripts: `scripts/capas/`.
Todos leen el volcado de Arctic Shift (`raw/voc_arctic.json`, formato de `01`). Para otra fuente hay que
adaptar la lectura (campos `sub`, `texto`).

## Qué es una «capa»

Una capa = un sub-avatar candidato: misma condición, distinta situación, creencia o nivel de conciencia
(definido por **comportamiento**, no por edad). Se escribe como un regex de 10-14 alternativas. En el
ajo UK hubo nueve (A «otra pastilla más», B «hago todo bien y no baja», C «miedo a lo que hace donde no se
ve», D «probé de todo», E «colesterol y estatinas», F «lo compro para él/ella», G «no entiendo mi lectura»,
H «el fármaco me hace algo», núcleo «recién diagnosticado»). G y H **no existían** en la hipótesis: salieron
de destripar el cajón de los no clasificados (punto 5) y resultaron la 4ª y la 2ª más grandes.

## Paso a paso

1. **Escribir `CAPAS` en `capas_final.py`** (bloque `# MARCA:`) y el `PRESION` → la lista de comunidades
   que forman la **arena neutral** (las de la CONDICIÓN; nunca la del mecanismo/categoría propia).
2. **Medir:**
   ```
   python scripts\capas\capas_final.py [ruta_a_COPIA.json]     → reports\CAPAS_FINAL.md
   ```
   Las tres correcciones que hacen que el número valga, ya aplicadas en el script:
   - **arena neutral**: medir solo en las comunidades de la condición (con r/Cholesterol adentro, la capa E
     daba 17,8 %; en la arena real, 2 %);
   - **amplitud pareja**: cada capa con un léxico de tamaño parecido (~10-14 términos); una palabra suelta
     contra frases exactas gana siempre;
   - **etiquetado múltiple**: un texto puede ser de varias capas; las columnas suman más de 100.
   Además cuenta el «cajón» (qué suplementos menciona el que «probó de todo») y la sofisticación de la
   categoría (cuántos conocen el término del mecanismo). Reporta arena y «solo con marcador de país».
3. **Convergencia:** correr la medición con la mitad del corpus y con todo. Si el orden cambia, es ruido;
   si no, autoriza a usar los números. Se hace pasando una copia recortada como argumento (no hay
   script dedicado; POR CONFIRMAR si se automatiza).
4. **Comparar fuentes antes de juntarlas:** `python scripts\capas\analiza_capas.py [copia.json]` lee el
   volcado de Arctic, el barrido viejo por frases (`voc_enfermedad.json`, marcado como sesgado: sirve
   para lenguaje, no para dimensionar) y el corpus canónico, y reporta cada fuente por separado.
5. **Destripar el cajón «otro»:** `python scripts\capas\analiza_capas.py --otro` saca los términos más
   frecuentes de los textos sin capa. Era el **52 %** del corpus y ahí estaban dos capas nuevas.
6. **Leer cinco citas antes de creer un %.** Una capa daba 3,4 % y eran menciones de pasada: con patrón
   estricto quedaba en **0,05 %**.
7. **Ángulos dentro de cada capa:** `python scripts\capas\angulos_voc.py` → `reports\ANGULOS_VOC.md`.
   El denominador de un ángulo es **su capa**, no el corpus; cada ángulo con 6-9 alternativas (amplitud
   pareja); etiquetado múltiple. Sirve para elegir 4 de 6 ángulos por sub-avatar por **orden relativo**.
   `angulos_voc_c2.py` es la segunda pasada del 25-ago con la lección: **el eje lo fija el spine, no el
   contador**. Los seis ángulos de C se habían elegido por volumen nombrado y metieron tres de medición en
   la capa del miedo, dejando fuera el único que ataca el deseo núcleo. Un número bajo no descalifica un
   ángulo (dice que se habla poco con esas palabras); uno alto confirma.

### Los dos avisos que acompañan SIEMPRE a la tabla

- **Mide volumen de conversación, no intención de compra.** El canal tiene sesgo demográfico: en el ajo,
  el 71 % de quienes declaraban edad tenía menos de 40 y el comprador 55-75. No invalida el corpus: sirve
  para lenguaje, objeciones y orden relativo. La demografía va al final del Core 5 y sale de Meta.
- **Una capa que no aparece puede no existir en ese canal**, no en el mercado. Si quien compra no es quien
  sufre (F, «lo compro para él»), la conversación no está donde se mira: esa capa se dimensiona con datos
  de la plataforma de anuncios.

Referencia de resultado (ajo UK, 21-ago): 87.992 textos, 75.919 en la arena, 2.301 con marcador
británico; C 31,8 % · H 12,7 % · B 12,2 % · G 8,1 % · D 6,7 % · núcleo 6,2 % · F 3,4 % · E 2,0 % · A 1,5 %;
sin capa 45,7 %. «white coat» fue la creencia más nombrada.

## Creencias (FASE 5): dos capas que no se mezclan

- **Creencias de la CONDICIÓN → deciden el ángulo** (qué da por hecho sobre su problema, su tratamiento,
  su cuerpo y quien lo atiende).
- **Creencias del PRODUCTO → son objeciones del momento de compra.** Si se llaman «creencias del avatar»,
  se tiene un banco de objeciones disfrazado (error cometido en el ajo).

Categorías estables en cualquier condición: causa · inevitabilidad · tratamiento actual · autoridad ·
medición · salida. Se miden en **frases de primera persona**, no en menciones:

```
para cada creencia candidata:
  patrón de FRASES (no de palabras) → filtrar a 45-185 caracteres
  → exigir marca de primera persona en el idioma del mercado
  → contar, y LEER cinco ejemplos antes de aceptar el número
```

Depurar: el patrón «el tratamiento solo tapa el síntoma» cazaba `mask` de CPAP. Depurado, esa creencia casi
no existía y era el marco central del funnel del competidor → no era una creencia en la que apoyarse sino
información nueva que **ellos instalan**, y eso exige autoridad.

Cada una se escribe **«esta persona está segura de que ___»** y se etiqueta: **APOYAR** (viene de su
experiencia; negarla es perderla; un ángulo que la contradiga se descarta o reescribe) o **ROMPER**
(adoptada o intuida; se rompe con autoridad). Las más baratas son las que **ya vienen agrietadas**: no hay
que contradecir, hay que dar permiso. No hay script de creencias: se hacía con patrones ad hoc sobre la
copia del volcado (POR CONFIRMAR si conviene un `creencias.py` genérico).

## Voces (FASE 6): la munición

```
python scripts\capas\voces_capas.py [copia.json]        → reports\voces_capas.md
python scripts\capas\voces_capas.py --ver C             → además imprime las de esa capa
```

Primera persona (`YO`), 40-190 caracteres, una capa por frase, sin «edit/thanks/http», dedup por 45 letras,
hasta 40 por capa, primero las que llevan marcador de país. **Reescribir para otro idioma:** `YO`, `FUERA`,
el marcador y la lista de comunidades de la arena (escrita adentro de `main()`).

**La regla de la cita** — cada frase del banco arrastra seis cosas, ninguna opcional: (1) la frase textual
en el idioma del mercado, (2) qué significa, (3) el canal, (4) **el link exacto** (el hilo), (5) **la fecha**,
(6) **el conteo** (empieza en 1 y sube; no se crean filas nuevas). El script guarda 1, 2 (implícito) y 3:
**le faltan link, fecha y conteo** (pendiente desde el 20-ago; ver el hueco del permalink en `01`). Conteo
alto en lo que la gente quiere = deseo confirmado; alto en cómo lo dice el mercado = **palabra quemada**.
Lo que no se anota: «a la gente le gusta que sea cómodo».

## Catálogo de errores de esta etapa

| error | qué costó | arreglo |
|---|---|---|
| medir la capa en la arena que uno sesgó | 17,8 % que era 2 % | arena = comunidades de la condición |
| léxicos de amplitud distinta | la capa de una palabra gana siempre | ~10-14 términos por capa |
| una capa por texto, en orden | la primera se come el resto | etiquetado múltiple |
| creer un % sin leer las citas | 3,4 % que era 0,05 % | leer cinco frases siempre |
| concluir «no existe» cuando el canal no la ve | casi descartar un comprador real | esa capa se mide en la plataforma de ads |
| creencias del producto en el lugar de las del mercado | banco de objeciones disfrazado | dos capas separadas |
| elegir ángulos solo por volumen nombrado | tres ángulos de medición en la capa del miedo | el eje lo fija el spine; el contador ordena dentro |

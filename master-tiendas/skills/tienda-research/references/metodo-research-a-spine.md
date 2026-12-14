> **Copia del plugin (17-nov-2026).** Original: `D:\apify\marca1\METODO_RESEARCH_A_SPINE.md` (20-ago-2026, hecho con el ajo UK). Las rutas `scripts\...` de abajo apuntan al original; en el plugin esos scripts viven en `skills/tienda-research/scripts/` (ver `INVENTARIO.md`). El curso completo que cita (`growth-marca3\redesign\curso_full\`) NO va en el plugin.
edesign\curso_full\`) NO va en el plugin.

# De cero a Master Spine · el método, para otro Claude

> Escrito el 20-ago-2026 después de hacerlo con el ajo envejecido en Reino Unido.
> Es un **runbook**, no un resumen: si lo sigues en orden, sales con un Master Spine
> defendible **para cualquier producto y cualquier país**.
>
> El método es neutral. Todo lo que sea del caso concreto va marcado como
> `EJEMPLO (ajo UK)` — eso es ilustración, **no es la regla**. Lo que manda son los
> parámetros que rellenes en §0.1.
>
> Los hallazgos del ajo UK están en su Master Spine y en `D:\CarpetaAnterior\CLAUDE.md`,
> no aquí. Aquí está solo el cómo.

---

## 0 · Antes de tocar nada

**Lee `D:\CarpetaAnterior\CLAUDE.md` primero.** Es el estado vivo y se carga solo.
Manda sobre cualquier memoria.

**El reparto, y respetarlo evita el 90% de los líos:**

| dónde | qué es |
|---|---|
| `CLAUDE.md` | lo que es verdad HOY: qué está en vivo, qué está decidido, qué está abierto |
| `memory/*.md` | archivo histórico. **Fotos del día que se escribieron.** Un "pendiente" ahí es arqueología |
| este archivo | el método |
| el Master Spine del frente | el research consolidado de ESE producto en ESE país |

**Un Master Spine por frente. Un frente = un producto × un deseo × un país.** No se
comparten entre frentes, y mezclarlos es la causa número uno de que aparezcan
hallazgos que no aplican. Antes de empezar, escribe qué frentes existen ya y qué
vocabulario es de cada uno, para poder descartar por palabra clave.

> `EJEMPLO (Marca3)` conviven dos: **ajo / presión alta** y **canela / azúcar en
> sangre**. Todo lo que diga *GLP-1, Ozempic, metformina, cassia, 12:1 + MCT* es del
> segundo. Etiqueta cada hallazgo con su frente y descarta el otro.

**El marco teórico es Evolve.** Curso completo — 15 módulos, 244 lecciones,
302.303 palabras — en `D:\CarpetaAnterior\growth-marca3\redesign\curso_full\`. Los
resúmenes de `D:\CarpetaAnterior\EVOLVE_CURSO\` son **el 10%** y el M15 de CRO entero
no está en ellos: **usa el volcado completo.**

Cada lección es `<hash>__<numero sin punto>__<titulo>.md` con una ficha que trae su
campo `ID`. Cuidado: `__111__` puede ser 1.11 o 11.1 — **abre y comprueba el `ID`.**

---

## 0.1 · La ficha de parámetros — rellénala antes de empezar

Todo lo que sigue depende de estos doce campos. Si alguno está vacío, la fase
correspondiente no se puede ejecutar bien.

```
PRODUCTO            ..............  qué es, físicamente
MECANISMO           ..............  el "cómo funciona" propio (NO es el deseo)
DESEO HIPÓTESIS     ..............  empieza con "quiere…". Se verifica en la fase 4-5
CONDICIÓN / PROBLEMA ..............  la enfermedad o situación vivida. ES la arena
PAÍS                ..............  código ISO. Decide TODO lo de abajo
IDIOMA DEL MERCADO  ..............  en el que se captura, sin traducir
MONEDA / TICKET     ..............  para leer los tramos de precio
MARKETPLACE DOMINANTE ............  dónde compra reviews este país (§2)
PLATAFORMA DE VOZ   ..............  dónde habla esta gente (§1)
MARCADOR DE PAÍS    ..............  el léxico que delata al nativo (§1.4)
COMUNIDADES DE LA CONDICIÓN ......  la arena neutral (§1.3)
COMPETIDORES CONOCIDOS ...........  5-10 dominios, para el barrido de funnels (§7)
```

> `EJEMPLO (ajo UK)` producto = extracto de ajo envejecido 24 meses · mecanismo =
> SAC estable que sobrevive al ácido gástrico · condición = hipertensión · país = GB ·
> idioma = inglés británico · marketplace = Amazon.co.uk · voz = Reddit ·
> marcador = `gp|nhs|surgery|chemist|stone|mmol|A&E|consultant`.

---

## FASE 1 · El corpus de la condición

### 1.1 · La decisión que lo cambia todo

**No busques frases. Vuelca comunidades.**

Si buscas una frase que tú escribiste, encuentras exactamente eso y luego lo cuentas
como si fuera un dato. **Estás midiendo tu propia hipótesis y devolviéndotela con
aspecto de evidencia.** Me pasó: un sub-avatar salía como el más grande y al medirlo
sin sesgo era el más pequeño de nueve.

Volcar la comunidad entera y clasificar en local invierte eso: las capas dejan de
depender de cómo preguntas y pasan a depender de lo que la gente escribe sola.

### 1.2 · La herramienta, si el mercado habla inglés

| | |
|---|---|
| **PullPush** | responde **429 casi siempre**. Descartado |
| **Reddit directo** | **403** a cualquier IP que no sea navegador real. Descartado |
| **Arctic Shift** | `https://arctic-shift.photon-reddit.com/api/{posts,comments}/search` — **100 registros cada 3-4 s** |

**El contrato de la API, que es lo que hay que entender:**

- **No acepta texto libre en todo Reddit.** `?q=` devuelve `Unknown query parameter`.
  Exige acotar por `subreddit` o `author`.
- Filtrar texto **dentro** de un subreddit (`subreddit=X&body=Y`) da
  `422 Timeout. Maybe slow down a bit`. No lo uses.
- Volcar la comunidad sí va rápido: `?subreddit=X&limit=100&sort=desc`.
- Paginación con `before=<created_utc del último>`. Sin solapamiento.
- `422` no es un error de la petición: es *"vas rápido"*. Se espera y se reintenta.

Script: `scripts\voc_reddit_arctic.py`. **Tres constantes arriba son lo único que se
cambia entre frentes:** `SUBS` (las comunidades y su tope), `UK` (renómbralo:
es el marcador de país) y `TEMA` (el filtro de que la línea hable de la condición).

```
cd D:\apify\marca1
python -u scripts\voc_reddit_arctic.py > raw\_arctic.log 2>&1
```

Reanuda solo: guarda cursor cada página de 100.

### 1.3 · Cómo se eligen las comunidades, en cualquier condición

**Dos clases, y el rendimiento es abismalmente distinto:**

- **De la condición** — donde la gente va *porque tiene el problema*. Se barren a
  fondo. Son el 90-95% del rendimiento.
- **Generalistas del país** — se filtran por tema en local. Medido: una comunidad
  generalista dio **1 texto útil de 2.000 pedidos**; cuatro juntas dieron 62 de
  1.075. **No las vuelvas a volcar**: es tirar horas.

**Cómo encontrar las de la condición si no las sabes:** busca el nombre clínico y el
coloquial de la condición como nombre de subreddit, más el fármaco de referencia,
más la métrica ("r/<condición>", "r/<fármaco>", "r/<síntoma>"). Sonda cada una con
`limit=10` antes de volcarla: si devuelve menos de 10 posts, es una comunidad muerta
y no vale el tope.

**Ojo con incluir la comunidad de tu propia categoría.** Si volcas la comunidad del
mecanismo o del producto, esa capa te va a salir enorme — porque tú metiste la
muestra. Va aparte, no en la arena. Ver §4.1.

**Sube el tope.** El límite por comunidad lo pones tú. Yo lo puse a 6.000 a ojo y
ninguna estaba agotada: los comentarios llegaban a dos meses y medio de historia.
**Los comentarios son donde están las voces.** 30.000 y a correr.

### 1.4 · El marcador de país, y cómo se construye para cualquiera

No se filtra por país: **se etiqueta**, para poder medir el corpus con y sin filtro.
El marcador es un léxico que solo usa un nativo. Se construye con cinco categorías:

| categoría | qué buscar |
|---|---|
| sistema de salud | cómo se llama al médico de cabecera y a urgencias |
| dónde se compra | la cadena de farmacia o de suplementos dominante |
| unidades | peso, glucemia, colesterol, distancia |
| moneda y precio | símbolo y forma de escribirlo |
| jerga clínica local | el fármaco genérico más prescrito con su nombre local |

> `EJEMPLO (GB)` `gp · nhs · surgery · chemist · boots · holland & barrett · stone ·
> mmol · a&e · consultant · paracetamol`
> `EJEMPLO (MX)` `imss · issste · seguro social · farmacia del ahorro · similares ·
> mg/dl · pesos · doctor de cabecera`
> `EJEMPLO (ES)` `seguridad social · centro de salud · médico de cabecera · farmacia ·
> mg/dl · euros · ambulatorio`

**Y mide qué proporción del corpus lleva marcador.** En un mercado anglosajón no
británico salió el **2,6%**. Eso decide para qué sirve la muestra: **lenguaje y
objeciones sí, dimensionar el peso de cada capa en ese país no.** Dilo así en el
spine en vez de dar un porcentaje que aparente más solidez de la que tiene.

### 1.5 · Si el mercado NO habla inglés

Reddit es mayoritariamente anglosajón. Para mercados en español, portugués, alemán o
francés el volumen cae mucho y **el mix cambia**:

- **Reddit baja de peso.** Sondea igual las comunidades en el idioma, pero no
  esperes decenas de miles de textos.
- **Sube YouTube.** Es donde alguien explica en voz alta, durante ocho minutos, por
  qué quiere lo que quiere — y funciona igual en cualquier idioma. Los comentarios
  son donde la audiencia contradice al que habla.
- **Sube el marketplace local.** Ver §2.
- **Suben los foros y grupos locales**, aunque scrapearlos sea más caro.
- **TikTok** da el lenguaje del momento y el formato, en cualquier idioma.

En estos mercados **la arena de la fase 4 puede no existir en Reddit**. Entonces la
arena se construye con los comentarios de YouTube de la condición, que cumplen la
misma función: gente hablando del problema sin que tú hayas elegido las palabras.

### 1.6 · Las cinco trampas de esta fase, todas mías

1. **Reintento sin techo.** Mi primera versión esperaba 20+40+60+80+100 s ante un
   429 y luego devolvía vacío: **diez minutos por consulta para no traer nada.**
   Techo siempre, y respeta el `Retry-After`.
2. **No apuntar lo intentado.** Deducía el "ya hecho" de los textos guardados, así
   que una consulta que devolvía cero **se repetía entera en cada arranque.**
   Persiste la lista de intentadas aparte.
3. **Lanzar sin log.** `python -u` **y** redirigido a archivo. Sin eso trabajas a
   ciegas mirando la fecha de un fichero. Me pasó dos veces.
4. **Escritura no atómica.** Truncar y reescribir decenas de MB en cada página deja
   una ventana en la que el corpus está a medias en disco. Si la máquina se cae ahí,
   **lo pierdes todo.** Escribe a `.tmp` y `os.replace`.
5. **Y el arreglo de la 4 me rompió el scrape**: en Windows `os.replace` da
   `WinError 5` si **otro proceso tiene el destino abierto**. Reintentos, y si sigue
   bloqueado escribe encima: perder una página es mejor que morirse.

**Y no pongas dos procesos leyendo el mismo JSON.** Si necesitas analizar mientras
corre, **trabaja sobre una copia.**

---

## FASE 2 · Apify, para lo que el volcado no cubre

```
python D:\apify\marca3\scripts\apify_run.py ^
       D:\apify\config\apify_token.txt <actor user/name> <input.json> <out.json> [timeoutMin]
```

POST + poll + descarga con urllib, así que aguanta en background.

**Qué se saca de dónde, y qué NO pedirle a cada fuente:**

| fuente | lo único que da | no le pidas |
|---|---|---|
| Marketplace del país | el **precio real** que se paga, el detalle técnico que se pregunta, las objeciones | contexto de vida del comprador |
| Meta Ad Library del país | qué mensajes están vivos **ahora** y hace cuánto | voz de cliente: es voz de marca, editada |
| YouTube | la cadena feature → beneficio → deseo **dicha en voz alta** | rapidez: hay que ver los videos |
| TikTok | el lenguaje del momento y el formato | profundidad: los comentarios son cortos |
| Trustpilot / reseñas de tienda | reseñas malas del competidor = **tu oferta** | cobertura: muchas búsquedas vuelven vacías |
| Foros de la condición | conversación larga y sin algoritmo | fiabilidad de acceso: muchos tienen captcha |

**El marketplace depende del país, y esto no se hereda:**

> `EJEMPLO` GB/DE/FR/ES/IT → Amazon del dominio local · MX/AR/CL/CO →
> **MercadoLibre** manda sobre Amazon · US → Amazon + iHerb en suplementos.
> Si el país no tiene marketplace dominante, el equivalente son **las reseñas de las
> PDP de los competidores**.

**Reglas duras de esta fase, y son de cualquier país:**

- **Las objeciones viven en las reseñas de 1 a 3 estrellas.** Quedarse en las de 5
  es no haber hecho el trabajo. Y dentro del rango, las de **2-3 rinden más**: el de
  1 estrella está enojado y describe un evento ("llegó roto"); el de 2-3 está
  decepcionado y describe **una expectativa** — y la expectativa es lo que tu anuncio
  puede manejar.
- **Excluye las reseñas incentivadas** de las citas (Amazon Vine y equivalentes):
  recibieron el producto gratis y escriben prosa de catador, no de usuario.
- **Google con VPN del país y sin historial.** Investigar desde otra IP devuelve un
  ranking que el comprador de ese mercado nunca ve.
- **Todo se captura en el idioma del mercado.** Traducir destruye el único insumo
  que el copywriter no puede fabricar. Se añade una glosa al lado, no un reemplazo.
- **Los tres tramos de precio.** Por cada tramo se anota: qué problemas tiene ese
  producto, sus pros, sus contras, la motivación de compra y los escenarios de uso.
  Es lo que te dice si "buen precio" es un beneficio o un insulto en ese mercado.

---

## FASE 3 · Contar el corpus sin inflarlo

**Un texto = un registro.**

Mi extractor recorría estructuras anidadas y contaba **cada campo de texto**:
reportó **23.235 donde había 5.565**. Todos los porcentajes derivados estuvieron mal
durante días.

Extractor canónico: `scripts\corpus_canonico.py`. Deduplica por los primeros 160
caracteres.

**Comprobación obligatoria antes de citar cualquier porcentaje:** cuenta los
registros de la fuente cruda y compáralos con lo que reporta tu extractor. Si no
cuadran, el extractor está multiplicando voces.

---

## FASE 4 · Medir el tamaño de las capas

Aquí es donde se cometen los errores caros. Los tres, y cómo se corrigen:

### 4.1 · La arena

**No midas sobre todo el volcado.** Si volcaste la comunidad de una categoría
concreta, esa capa te va a salir enorme — porque tú metiste la muestra. Me salió una
capa al 17,8% que en la arena real era el 2%.

**La arena neutral son las comunidades de la CONDICIÓN**, donde todas las capas
pueden aparecer. Fuera las comunidades de un mecanismo, de una categoría de producto
o de un solo síntoma: esas se miden aparte y se leen aparte.

### 4.2 · Amplitud pareja

Mi patrón de una capa era una palabra suelta y el de otra exigía frases exactas.
**Con eso la de la palabra suelta gana siempre.** Dale a cada capa un léxico de
tamaño parecido: unos 10-14 términos.

### 4.3 · Etiquetado múltiple, no prioridad

Asignar una sola capa por texto y en orden significa que la primera evaluada se come
los textos que también son de otra. **Un texto puede pertenecer a varias capas**,
como en la vida. Las columnas suman más de 100 y está bien.

### 4.4 · La comprobación de convergencia

Corre la medición con la mitad del corpus y con el corpus entero. **Si el orden
cambia, estás leyendo ruido.** Si no cambia, eso es lo que autoriza a usar los
números.

### 4.5 · El paso que produjo el mejor hallazgo

**Destripa el cajón de los que no encajan en ninguna capa.** Era el 52% del corpus y
ahí estaban dos capas que no habíamos imaginado — y una era la segunda más grande.
Saca los términos más frecuentes de ese cajón y míralos.

Scripts: `capas_final.py` (con las tres correcciones aplicadas) y `analiza_capas.py`
(acepta una ruta como argumento, para trabajar sobre copia).

### 4.6 · Los dos avisos que van con la tabla, siempre

- **Mide volumen de conversación, no intención de compra.** El canal tiene su propio
  sesgo demográfico: mide la edad declarada en tu corpus y dilo. En el mío, el 71%
  de quienes declaraban edad tenía menos de 40 y el comprador tenía 55-75. Eso **no
  invalida el corpus** — en el Core 5 la demografía va al final y sale de la
  plataforma de ads. Sirve para **lenguaje, objeciones y orden relativo**.
- **Lee las citas antes de creerte un porcentaje.** Una capa daba 3,4% hasta que leí
  las frases: eran menciones incidentales. Con patrón estricto quedaban **0,05%**.
  Si no lees, publicas el 3,4%.

**Y el corolario que te ahorra una mala decisión:** si una capa no aparece en el
corpus, puede ser que **no exista en ese canal**, no que no exista. Si la persona que
compra no es la que sufre el problema, la conversación no está donde miras. Esa capa
se dimensiona con datos de la plataforma de ads, no con el corpus.

---

## FASE 5 · Creencias, y el error conceptual que más importa

**Hay dos capas de creencia y no son lo mismo.** El curso lo separa en 2.16 con dos
preguntas: *"¿cuáles son las creencias actuales del mercado?"* y *"¿cuáles son las
creencias específicas sobre MI producto?"*.

- **Creencias de la CONDICIÓN → deciden el ángulo.** Qué da por hecho esta persona
  sobre su problema, su tratamiento actual, su cuerpo y quien la atiende.
- **Creencias del PRODUCTO → son objeciones del momento de compra.** Solo aparecen
  cuando ya te está escuchando.

**Yo las colapsé y cargué el peso en la del producto.** El resultado fue un banco que
hablaba del producto cuando el producto es **el mecanismo**, no la conversación. Si
escribes creencias sobre tu producto y las llamas "las creencias del avatar", tienes
un banco de objeciones disfrazado.

### 5.1 · Qué creencias buscar, en cualquier condición

Las categorías son estables aunque cambie la enfermedad y el país:

| categoría | la pregunta |
|---|---|
| **causa** | a qué le echa la culpa de su problema |
| **inevitabilidad** | ¿cree que se puede cambiar, o que es genético / de la edad / de por vida? |
| **el tratamiento actual** | ¿qué cree que hace y qué cree que no hace? |
| **la autoridad** | ¿qué cree que sabe y qué cree que le esconden quien lo atiende? |
| **la medición** | ¿cree su propio dato? ¿lo entiende? |
| **la salida** | ¿cree que puede salir de esto, y a cambio de qué? |

### 5.2 · Cómo se miden

En **frases de primera persona**, no en menciones de documento. Un texto que contiene
la palabra "genético" no es una creencia; *"esto viene de familia"* sí lo es.

```
para cada creencia candidata:
  patrón de FRASES (no de palabras) → filtrar a 45-185 caracteres
  → exigir marca de primera persona en el idioma del mercado
  → contar, y LEER cinco ejemplos antes de aceptar el número
```

**Y depura.** Mi patrón de "el tratamiento solo tapa el síntoma" cazaba `mask` de
mascarilla de CPAP y de oxígeno. Depurado, esa creencia casi no existía — y era el
marco central del funnel del competidor. **Eso cambió la lectura entera:** no era una
creencia del mercado sobre la que apoyarse, era información nueva que ellos están
*instalando*, y eso exige autoridad, no un titular.

### 5.3 · La etiqueta que decide todo

Escribe cada una como **"esta persona está segura de que ___"** y etiquétala:

- Reforzada por **experiencia propia** → **APOYAR**. Negarla es perder a la persona.
- Solo **adoptada o intuitiva**, sin experiencia detrás → **ROMPER**, y ahí hace
  falta autoridad.

**Chequeo final:** si un ángulo contradice una creencia marcada APOYAR, el ángulo se
descarta o se reescribe. Da igual lo bueno que suene.

Busca las que **ya vienen agrietadas** — donde la persona duda sola de lo que le
dijeron. Son las más baratas de romper: no hay que contradecir, hay que dar permiso.

---

## FASE 6 · Voces: la munición

`scripts\voces_capas.py`. Extrae frases por capa: primera persona, 40-190
caracteres, una capa por frase, marcador de país marcado.

**La regla de la cita, y las seis cosas que arrastra cada una — ninguna es opcional:**

1. la frase, **textual y en el idioma del mercado**
2. qué significa, en pocas palabras
3. el canal
4. **el link exacto** — el hilo, no la home
5. **la fecha** de la fuente
6. **el conteo** — cuántas veces la has visto. Empieza en 1 y sube; **no se crean
   filas nuevas**

Mi extractor guarda 1, 2 y 3. **Le faltan link, fecha y conteo** — pendiente, y es lo
que separa un banco de frases de un documento de opiniones.

**El conteo tiene dos lecturas:** alto en lo que la gente *quiere* = deseo
confirmado. Alto en *cómo lo dice el mercado* = **palabra quemada**.

**Lo que no se anota:** *"a la gente le gusta que sea cómodo"*. Es verdad y es inútil.

---

## FASE 7 · Competencia, por funnel

### 7.1 · La pregunta correcta

No es "qué anuncios corren" sino **"a qué páginas mandan el tráfico y a quién le
habla cada página"**. Eso te da la arquitectura de su embudo y su mapa de
sub-avatares.

**La herramienta exacta** (TrendTrack MCP):

```
lookup_filter_ids  type=landing_pages  scope_domain=<dominio>  limit=60
```

Devuelve las landing pages con **usageCount** y **activeAdsCount**. Eso es el funnel;
`search_ads` te da el anuncio.

**Si el dominio no está en el feed de trending** la llamada vuelve vacía. Fallback
que funcionó: **saca los destinos del corpus local de la Ad Library** recorriendo el
JSON en busca de campos con `link|url|destination` y agrupando por dominio + ruta.

**Y lee los slugs.** Los competidores serios ponen el sub-avatar en la URL. Es su
mapa de avatares, publicado.

**Mide el solapamiento entre sus páginas.** Extrae las frases largas de cada una y
cruza los conjuntos: te dice si segmentan de verdad o solo cambian el titular. En mi
caso solo el 30-35% era común: reescribían dos tercios.

### 7.2 · Validar un ganador ajeno

**Shares, no antigüedad.** El curso es explícito: *"tenemos anuncios activos hace más
de un año y no son nuestros mejores"*. La antigüedad mide **supervivencia**, no
rendimiento. Yo argumenté con "lleva 109 días corriendo" y estaba mal.

- Ventana **3 a 6 meses**, no más.
- Se recorren **5 a 10 marcas enteras**, no se busca por palabra clave.
- Se ordena por shares o engagement. Si no está arriba, se sigue bajando.
- Para un anuncio **propio**: mínimo **8 semanas de spend**, sumando duplicados.

### 7.3 · Y el consejo que casi nadie aplica

**Guarda formatos de FUERA de tu nicho.** El curso lo dice con este ejemplo: *"si
vendes suplementos en polvo, el anuncio de café te sirve más que el de tu competidor
directo"*. Dentro del nicho todos se copiaron ya entre sí; ahí no queda
diferenciación que robar.

---

## FASE 8 · Verificar el producto en vivo

**Antes de escribir una línea, descarga la página de producto y lee lo que afirma
hoy.** No lo que recuerdas, no lo que dice la memoria.

Extrae y anota: ingrediente o componente, proceso, dosis o uso, número de estudios
si los reclama, garantía **con sus condiciones exactas**, envío, nota, número de
reseñas, precio y SKU.

**Lo que buscas son las contradicciones**, y siempre hay:

- Afirmaciones del copy que la página no respalda → son **claims huérfanos**, y eso
  rompe belief, que es el mecanismo por el que la página vende.
- La misma promesa contada de dos maneras entre el puente y la PDP.
- Datos nuevos que no estaban en tus notas.
- Urgencia o descuentos inyectados por el tema de la tienda, no por el copy.

**Y verifica cada estadística hasta la fuente original.** Sin fuente localizada, el
dato no se usa. Vale también, y sobre todo, para lo que diga una IA.

---

## FASE 9 · Ensamblar el spine

**Las ocho capas del documento, en este orden, y el orden es obligatorio** — *"si
empiezas por los avatares, inventas gente; si empiezas por el copy, escribes lo que
a ti te suena bien"*:

```
1 Producto        2 Core research   3 Avatares        4 Objeciones y FAQs
5 Ad copy         6 Phrase bank     7 Visual ideas    8 Competidores
```

Más una sección que el curso pide y **casi nadie tiene**: **posibles desventajas
competitivas** — por dónde te van a atacar, escrito, para poder contestarlo dentro
del anuncio.

**Los campos que cada módulo exige, sin los cuales no se puede escribir un brief:**

| campo | formato |
|---|---|
| Awareness | `NIVEL: [x] — porque [evidencia del research]` |
| Sofisticación | `NIVEL: [1-5] — porque [evidencia]`, con la jugada que corresponde |
| Deseo core | empieza con *"quiere…"*, bajado por la escalera del "¿por qué?" hasta un instinto |
| Sub-avatar | deseo heredado **+ 1 capa mínimo** de las Core 5. Definido por **comportamiento**, no por demografía |
| Mecanismo | 4 campos: qué es · qué hace en 6º básico · **¿lo usa un competidor? (sí/no + evidencia)** · cómo iría en titular |
| Autoridad | nivel (1/2/3) + tipo + **la frase exacta** |
| Creencia | *"está segura de que ___"* + origen + APOYAR/ROMPER |
| Objeción | textual + reescrita como *"¿cómo hacemos para ___?"* + solución o `pendiente` |
| Mensajes quemados | las frases que ya dicen los competidores, con su % |

**Filtros que decantan lo demás:**

- **Mecanismo nuevo:** si aparece en los anuncios activos de **dos o más
  competidores**, no es nuevo — es el estándar de la categoría, y la jugada es
  **amplificarlo**, no inventar otro.
- **Prueba de contraste del sub-avatar:** escribe un titular para A y otro para B con
  el mismo producto. **Si el titular no cambia, no tienes dos sub-avatares.**
- **Marca las suposiciones.** *"Una suposición marcada es una hipótesis; una
  suposición sin marcar se convierte en un hecho falso dentro de tres semanas."*
  Tres etiquetas: verificado / hipótesis / falta.
- **Declara los huecos.** Un hueco escrito es información. Un hueco tapado con una
  suposición es una bomba de tiempo.

### El test de aceptación

> *"¿alguien más puede escribir tres ideas de anuncio leyendo esto, sin preguntarte
> nada?"*

Si la respuesta es no, el spine no está terminado: está en tu cabeza.

---

## Catálogo de errores, para no repetirlos

| error | qué costó | el arreglo |
|---|---|---|
| Buscar frases en vez de volcar comunidades | el dimensionado entero, invertido | volcar y clasificar en local |
| Medir la capa en la arena que tú sesgaste | una capa al 17,8% que era el 2% | arena = comunidades de la condición |
| Léxicos de amplitud distinta | la capa de una palabra gana siempre | ~10-14 términos por capa |
| Una capa por texto, en orden | la primera evaluada se come el resto | etiquetado múltiple |
| Contar campos en vez de textos | 23.235 donde había 5.565 | un texto = un registro |
| Creer un % sin leer las citas | 3,4% que eran 0,05% | leer cinco frases siempre |
| Concluir "no existe" cuando el canal no la ve | casi descartar un comprador real | esa capa se mide en la plataforma de ads |
| Creencias del producto en el sitio de las del mercado | un banco de objeciones disfrazado | dos capas separadas |
| Patrón de creencia sin depurar | `mask` de CPAP contado como creencia | leer y depurar |
| Antigüedad como proxy de ganador | un arquetipo elegido por el motivo equivocado | shares, ventana 3-6 meses |
| Heredar el marketplace de otro país | reviews donde el país no compra | el dominante de ESE país |
| Traducir las citas | se pierde el único insumo irremplazable | idioma del mercado + glosa |
| Reintento sin techo ante un 429 | 10 min por consulta para traer cero | techo + `Retry-After` |
| Lanzar sin log | 18 minutos a ciegas, dos veces | `python -u` + redirección |
| Escritura no atómica | el corpus entero en riesgo | tmp + `os.replace` |
| `os.replace` sin reintentos en Windows | el scrape muerto a los 24 min | reintentos + fallback |
| Dos procesos leyendo el mismo JSON | el bloqueo que mató lo anterior | trabajar sobre copia |
| Matar `python` en bloque | se lleva los scrapes en curso | matar por línea de comando |
| Heredocs de bash para parchear archivos | rutas hechas papilla, `\n` en saltos reales | escribir un `.py` y ejecutarlo |
| Citar una cifra sin respaldo en disco | un dato que no existía | si no está en disco, no se repite |

---

## Orden de ejecución, resumido

```
0  leer CLAUDE.md · rellenar la ficha de parámetros · separar frentes
   · abrir el volcado completo del curso
1  sondear y volcar las comunidades de la CONDICIÓN  (python -u + log)
   · construir el marcador de país y medir qué % del corpus lo lleva
   · si el mercado no es anglosajón, reponderar hacia YouTube y marketplace local
2  Apify: marketplace del país · Ad Library del país · YouTube · TikTok · reseñas
3  contar canónico: un texto = un registro
4  medir capas: arena neutral + léxicos parejos + etiquetado múltiple
   → convergencia con la mitad del corpus
   → destripar el cajón de los no clasificados
5  creencias en DOS capas, en frases de primera persona, depuradas y etiquetadas
6  extraer voces con las seis columnas de la regla de la cita
7  competencia por funnel (landing_pages por dominio) + solapamiento entre páginas
   + formatos robados de FUERA del nicho
8  descargar la página de producto y cazar contradicciones
9  ensamblar en las 8 capas, con los campos obligatorios y las 3 etiquetas de estado
   → pasar el test de aceptación
```

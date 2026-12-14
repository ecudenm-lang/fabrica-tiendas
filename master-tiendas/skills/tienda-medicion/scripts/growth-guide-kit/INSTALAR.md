# Growth Guide · kit de instalación

**Para Claude (Claude Code):** este documento es tu orden de trabajo. Vas a instalar una Growth Guide para la tienda de la persona con la que hablas. Es un dashboard de anuncios de Meta con las reglas de la metodología Evolve: etiquetas Breakthrough / Spend winner / KPI winner / Loser, batches, hit rate, semáforo de adsets, bitácora, CRO e investigación. Todo vive en **su** Supabase y **su** Vercel. El código ya está escrito y probado. Tu trabajo es configurarlo, instalarlo y verificarlo. **No reescribas el código: llénalo.** Habla con la persona en su idioma, sin jerga, un paso a la vez.

## Qué hay en esta carpeta

| ruta | qué es |
|---|---|
| `config.ejemplo.json` | la configuración de la tienda. Se copia como `config.json` y se llena |
| `arma.py` | llena las plantillas con `config.json` y escribe `salida/` (sql, función, dashboard). Se niega a terminar si queda algo sin llenar |
| `plantillas/sql/01…10` | la base: tablas `gg_*`, vistas, permisos (RLS), botón «Sincronizar», batches automáticos, cron |
| `plantillas/edge/gg-sync/index.ts` | la función que lee Meta cada hora y guarda en la base |
| `plantillas/web/index.html` | el dashboard (un solo HTML estático) |
| `herramientas/supa.py` | instala la base, despliega la función, guarda el token, sincroniza y programa el cron |
| `herramientas/backfill.py` | carga el histórico por semanas (resumible) |
| `herramientas/verifica.py` | compara el gasto por mes de la base con Meta |

**Requisitos en la máquina:** Python 3.9 o más nuevo (solo usa la librería estándar) y Node.js (para `npx vercel`). Probado así: los 9 SQL aplicados sobre una base Postgres de Supabase, la función transpila sin errores y el dashboard pasa `node --check`.

## Paso 0 · Lo que necesitas de la persona (pídelo de a uno)

1. **La cuenta publicitaria de Meta**: el número que aparece en el Administrador de anuncios como `act_XXXXXXXX` (se usa sin «act_»). Pregunta también la **moneda** y la **zona horaria** de la cuenta: están en la configuración de la cuenta publicitaria.
2. **Un token de Meta con permiso `ads_read`** sobre esa cuenta. Lo mejor es un **usuario del sistema** del Business Manager, porque no vence. El camino: Configuración del negocio → Usuarios del sistema → Agregar → asignarle la cuenta publicitaria → Generar token con `ads_read` (y `read_insights` si lo ofrece). Si solo tiene un token de usuario, sirve, pero vence: anota la fecha en `token_vence`. **El token NUNCA va en `config.json` ni en ningún archivo**: se pasa una sola vez con `supa.py token` y queda en la base.
3. **Un proyecto NUEVO de Supabase**, dedicado a esto (el plan gratis alcanza). Tiene que ser nuevo: `03-permisos.sql` le quita permisos a todas las tablas públicas del proyecto. Del proyecto necesitas:
   - el **ref**, las 20 letras de `https://<ref>.supabase.co`;
   - la clave **anon** o **publishable** (Project Settings → API). Es pública y va en el dashboard;
   - un **token personal** (Account → Access Tokens) para instalar por la API. Guárdalo en la variable de entorno `SUPABASE_ACCESS_TOKEN`, o en `salida/_secretos.json` como `"supabase_pat"` después del paso 2. Si en esta sesión tienes un MCP de Supabase conectado a ese proyecto, puedes correr los SQL por ahí en el mismo orden.
4. **Una cuenta de Vercel** (gratis) para publicar el dashboard. Alternativa: cualquier hosting de archivos estáticos.
5. **Los productos.** Por cada uno: una clave corta sin espacios (`k`), un nombre visible (`label`) y una expresión regular (`patron`) que calce con el **nombre de sus campañas**. Ejemplo: si las campañas del sérum dicen «SERUM» o «suero», el patrón es `serum|suero`. Uno es el `principal`: lo que no calce con nada va ahí. Si vende un solo producto, deja uno solo con `patron` vacío. El patrón lo usan la base (Postgres) y la función (JavaScript): mantenlo simple, palabras separadas por `|`, sin tildes y sin símbolos raros. Si sabe su **margen bruto** (precio − costo − envío, sobre el precio, en decimal: 0,62 = 62 %), ponlo; sin margen el dashboard no muestra profit ni breakeven, pero las 4 etiquetas funcionan igual.
6. **Desde cuándo** cargar el histórico (`fecha_inicio`, AAAA-MM-DD). Lo anterior a esa fecha no entra. Si la cuenta tuvo **otras tiendas** antes, pon en `excluir_campanas` una expresión regular con palabras de esas campañas (ej. `tiendavieja|black friday 2024`) para que no se mezclen.
7. **El tramo de gasto** (Evolve 1.7, por gasto de anuncios de la cuenta completa al mes): `0-100k` usa un umbral de spend winner de 60-70 % (deja `0.65`; si gasta cerca de 100k/mes, `0.60`); `100-250k` usa 30 % como piso. Pregúntale cuánto gasta al mes.
8. **Una clave para entrar al dashboard** (`clave_web`), y si quiere, su logo (`logo_png`, ruta a un PNG o SVG dentro de esta carpeta) y un color de fondo para el logo (`color`).

## Paso 1 · `config.json`

Copia `config.ejemplo.json` como `config.json` y llénalo con lo del paso 0. Campos:
- `marca`: el nombre que se ve en el dashboard.
- `dominio`: la URL de la tienda. Se usa para armar los enlaces a las landings.
- `moneda`, `zona`, `cuenta_meta`, `nombre_cuenta`.
- `fecha_inicio`, `excluir_campanas`.
- `productos`.
- `evolve` (los umbrales).
- `supabase.ref` y `supabase.anon_key`.
- `clave_web`, `color`, `logo_png`.
- `token_vence`: solo si el token de Meta vence.

## Paso 2 · Armar

```
python arma.py
```
Escribe `salida/` y `salida/_secretos.json`, que guarda el secreto con que la base llama a la función. Ese archivo **no se comparte ni se sube a ningún lado**. Si `arma.py` se queja, corrige `config.json` y vuelve a correrlo. Es repetible.

## Paso 3 · Instalar la base

```
python herramientas/supa.py instala
```
Corre en orden los SQL 01, 02, 03, 04, 05, 06, 08, 09 y 10. El 07 (cron) va al final. Si un archivo falla, lee el error, corrige y vuelve a correr ese archivo con `supa.py sql salida/sql/<archivo>`. Todos son repetibles salvo el 01: si el 01 queda a medias en un proyecto nuevo, lo más limpio es borrar las tablas `gg_*` y correrlo de nuevo.

## Paso 4 · La función y el token

```
python herramientas/supa.py edge
python herramientas/supa.py token <TOKEN_DE_META>
python herramientas/supa.py sync 3
```
El `sync 3` tiene que devolver `rows` mayor que 0 (si la cuenta gastó en los últimos 3 días) y sin `meta_error`. Si dice `unauthorized`, el secreto de `salida/_secretos.json` no es el de la base: vuelve a correr `supa.py sql salida/sql/04-config.sql`. Si dice error 190, el token de Meta no sirve o venció. Si dice error 200 o 10, el token no tiene permiso sobre esa cuenta.

## Paso 5 · Histórico

```
python -u herramientas/backfill.py
```
Va por semanas desde `fecha_inicio` hasta hoy. Es resumible: si se corta, se vuelve a correr y salta lo hecho. Si Meta limita, espera solo. Con mucho histórico puede tardar un rato: córrelo en segundo plano.

## Paso 6 · Verificar contra Meta

```
set META_TOKEN=<TOKEN_DE_META>        (Windows)   ·   export META_TOKEN=<TOKEN_DE_META>   (Mac/Linux)
python herramientas/verifica.py
```
El gasto por mes de la base tiene que ser **igual al de Meta**. Si no cuadra:
- un mes incompleto = el backfill no terminó;
- de más = faltan palabras en `excluir_campanas`;
- de menos = sobran palabras en `excluir_campanas`;
- si no, mira `supa.py estado` (`last_error`, `last_warning`).

**No le digas a la persona que está listo hasta que esto cuadre.**

## Paso 7 · Programar la sincronización

```
python herramientas/supa.py cron
```
Desde ahí la función corre sola cada hora, al minuto 13, y relee los últimos 4 días, porque Meta ajusta la atribución. El botón «⇄ Sincronizar» del dashboard la dispara a demanda: como máximo una vez cada 3 minutos, y el secreto no pasa por el navegador.

## Paso 8 · Publicar el dashboard

```
cd salida/web
npx vercel@latest deploy --prod
```
La primera vez pide iniciar sesión en Vercel y un nombre de proyecto: ponle algo como `growth-<marca>`. `vercel.json` ya trae `noindex` y sin caché. Abre la URL, entra con `clave_web` y revisa:
- arriba dice la marca;
- el punto de «en vivo» se pone verde;
- la pestaña ⚡ Evolve muestra anuncios;
- el gasto de los últimos 7 días se parece al del Administrador de anuncios.

Si la página queda en blanco, abre la consola del navegador: casi siempre es `anon_key` o `ref` mal copiados. Corrige `config.json`, `python arma.py` y vuelve a publicar.

**La clave del dashboard es cosmética** (está en el JavaScript). Lo que protege los datos son las políticas RLS de `03-permisos.sql`: el navegador solo lee y escribe criterio (hipótesis, etiquetas manuales, notas), nunca el gasto ni los secretos.

## Paso 9 · Explicarle a la persona cómo usarla

Explícale esto, corto y con sus palabras:
- **Cómo nombrar los adsets para que todo funcione.** El batch y el nivel de conciencia salen del NOMBRE DEL ADSET:
  `DD/MM - Batch#NN - Problem Aware | gancho o concepto`.
  - Niveles que entiende: Unaware, Problem Aware, Solution Aware, Product Aware, Most Aware.
  - Con «Batch#NN» la sincronización crea sola la ficha del batch. El ángulo, la hipótesis y el método (marksman/sniper) los llena el equipo en el dashboard, y lo escrito a mano nunca se pisa.
- **Las pestañas:**
  - ⚡ Evolve: etiquetas, batches, hit rate.
  - 🗂 Detalle: tabla por anuncio, adset y campaña, con filtros.
  - 📊 Pulso: el día a día.
  - 🎯 Operar: el semáforo y qué pausar o escalar.
  - 🖥️ CRO: las landings.
  - 📓 Bitácora.
- **Las 4 etiquetas** (a los 7 días; nada antes del día 3):
  - **Breakthrough** = spend winner + KPI winner con la campaña creciendo.
  - **Spend winner** = se lleva el umbral del gasto de su campaña en la semana 1.
  - **KPI winner** = cumple el CPA o ROAS objetivo.
  - **Loser** = el resto.
  - Se corrigen a mano desde el detalle del anuncio si el automático se equivoca.
- **Cargar el margen.** Doble click en margen u objetivo, en la ficha KPI. Sin margen no hay profit ni breakeven.
- **Si el token de Meta vence:** `python herramientas/supa.py token <nuevo>`.

## Cosas que ya están resueltas (no las cambies)

- **ROAS 0, no vacío:** un anuncio que gastó y no vendió se guarda con ROAS 0. Si quedara vacío, el ROAS ponderado saldría inflado.
- **Volumen de Meta:**
  - Con muchos anuncios, Meta corta las páginas grandes; la función reintenta con páginas más chicas.
  - Las previews solo se buscan para anuncios con gasto en 7 días, o creados en los últimos 3.
  - La demografía se lee una vez al día.
- **Un tope de supabase-js:** cualquier `select` sin `.range()` trae máximo 1.000 filas, así que el dashboard pagina todo.
- **El botón «Sincronizar»** llama a una función de la base (`gg_sincronizar`), y es la base la que llama a la función con el secreto.
- **El archivo:** lo creado antes de `fecha_inicio` queda archivado (`10-inicio-fresco.sql`). No se borra: se ve con «🗄 Histórico».

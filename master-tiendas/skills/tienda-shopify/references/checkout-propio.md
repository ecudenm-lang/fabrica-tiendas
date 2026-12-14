# Checkout propio: extensiones (app «Claude Ops»), branding y textos

Fuentes: `ARCHIVO_MARCA2.md` («Checkout propio Marca2 Chile», 01-07 oct; «sin plazos» 12-nov),
`ARCHIVO_MARCA1.md` (reseña en el checkout, 11-nov). Código en `scripts/checkout/`.

Hay dos caminos según el plan de la tienda:

| plan | qué se puede | ejemplo |
|---|---|---|
| **Plus** (o Plus Trial) | extensiones de checkout UI (`purchase.checkout.block.render`) + branding por API | Marca2 CL (Plus Trial, 01-oct) |
| Grow / Advanced sin Plus | NO hay extensiones en el checkout: solo textos por `locales/<idioma>.json` del tema + branding básico del editor | Marca1 (Grow, 11-nov) |

## 1 · La app y las extensiones (Plus)

- `scripts/checkout/claude-ops/` = la app «Claude Ops» de Marca2 CL, **solo fuente** (sin node_modules, dist ni
  `.shopify/`). Es la MISMA app que da la API por client_credentials. Plantilla «extension-only», Shopify CLI
  3.93, API 2026-07, Preact + componentes web de Polaris.
- Extensiones (cada una con su `shopify.extension.toml`, `src/`, `locales/`):

| handle | qué hace | ajustes del editor |
|---|---|---|
| `vt-temporizador` | «Tu pedido está reservado por MM:SS», guarda el inicio en Storage | minutos, texto, texto_fin |
| `vt-temporizador-cyber` | «Esta oferta termina en HH:MM:SS» hasta las 23:59 de CADA día (hora Chile) y se reinicia; con `termina_fija` cuenta a una fecha y se oculta | texto_hoy, subtexto_hoy, termina_fija |
| `vt-pagos` | fila de logos (Mercado Pago/Visa/Mastercard/Amex/Apple/Google Pay) + «Pago 100 % seguro» | texto |
| `vt-upsell` | agrega una variante elegida en el editor con `applyCartLinesChange` | variante |
| `vt-seguro` («Envío prioritario») | casilla que agrega/quita la variante «Envío prioritario» (producto UNLISTED a $2.990) | variante, marcado, textos, ícono |
| `vt-confianza` | 3 razones con ícono + carrusel de reseñas `Título \| Texto \| Nombre` | título, razones, íconos (URL de Files), reseñas |

- Para otra marca: `shopify app config link` (o poner el `client_id` de SU app en `ejemplo.com.toml`, ahora
  `REEMPLAZAR_CLIENT_ID_DE_LA_APP`), y **borrar las líneas `uid = …`** de cada `shopify.extension.toml` para que el
  CLI genere las suyas (POR CONFIRMAR: los uid son de la app de Marca2). Cambiar los textos por defecto «Marca2»
  en `name`, `description` y en `src`.

### Deploy

```
cd <carpeta de la app>
npm install
shopify app deploy --allow-updates        # NUNCA --allow-deletes
```

- El CLI pide login del usuario: se corre con `!` en la sesión (no hay token).
- CLI 3.93: `shopify app generate extension --flavor …` falla; generar SIN flavor.
- Antes de deploy, validar el código con la skill `shopify-plugin:shopify-polaris-checkout-extensions` (su
  validador necesita `npm install` en su carpeta). Las copias validadas del 01-oct están en
  `D:\apify\marca2\chile\checkout_src\` (las de `claude-ops\extensions\*\src` son las desplegadas y más nuevas).
- Cada deploy crea una versión (`claude-ops-3` … `claude-ops-14`). Antes de cambiar una extensión viva, respaldar
  su `src` (p. ej. `backup_<fecha>\vt-confianza_Checkout.tsx`).

### Colocar los bloques (humano o Chrome)

Configuración → Checkout → Personalizar (sobre el PERFIL correcto) → agregar bloque de app → elegir la extensión
→ llenar sus ajustes → Guardar. Una extensión nueva no aparece sola: hay que COLOCARLA. Publicar el perfil.

## 2 · Branding del checkout (colores, Plus)

- **Los colores no se ponen en la extensión: salen del branding del perfil.** Las extensiones usan `tone`
  (`success`, `info`, …) y el perfil decide el color (azul del Cyber = color global *info* en `#0057FB`).
- `checkoutProfiles` para listar perfiles (publicado vs borradores) → `checkoutBrandingUpsert(checkoutProfileId,
  checkoutBrandingInput)` con brand/accent/success/decorative y botón primario + hover. Marca2: brand `#12382C`,
  accent/success/decorative `#199B62`, botón `#12382C` hover `#199B62`.
- Respaldar el branding antes (`backup_tema\_checkout_branding_<perfil>_<fecha>.json`).
- No hay script guardado: se hizo con el helper `_cl.gql` en la sesión. POR CONFIRMAR la forma exacta del input
  (validar con `shopify-plugin:shopify-admin`).

## 3 · Decisiones y datos que pesan

- «Envío prioritario» vino MARCADO por defecto del 01 al 05-oct: ~45 % de los pedidos lo llevaban. El 05-oct el
  usuario lo apagó. La extensión nunca lo obliga (si ya está en el carrito, se puede desmarcar).
- El temporizador del Cyber se alargó sin decirlo: «solo por hoy» que se reinicia cada medianoche.
- 12-nov: el texto de plazo de `vt-confianza` se cambió por deploy (no por el editor) porque estaba en el código.

## 4 · Textos del checkout por el tema (cualquier plan)

El checkout lee claves de `locales/<idioma>.json` del tema PUBLICADO:

| clave | uso real |
|---|---|
| `shopify.checkout.payment_gateway.credit_card_label` | «Webpay - Transbank…» → «Tarjeta de Crédito o Débito» (Marca4 21-sep) |
| `shopify.checkout.alternative_payment_method_banner.express_checkout` | título «Pago exprés» → una reseña (`_pon_review.py`) |
| `shopify.checkout.alternative_payment_method_banner.or` | el separador «O» → reseña de 3 líneas (`_pon_review_o.py`, `_pon_review_stack.py`) |
| etiquetas de campos (código postal «(opcional)», «Rut») | herencia del clon de otro país: revisarlas al clonar |

Pasos: respaldar el `locales/es.json` entero → `json.loads` → cambiar la clave → PUT → releer DOS veces (la
primera viene de caché) con `assert`. El checkout colapsa espacios y saltos: para apilar en líneas se usan NBSP
(U+00A0) pegando cada línea y relleno simétrico (20/12) para que no quepan juntas. Probar anchos SIN tocar la
tienda inyectando candidatos en el navegador (`_prueba_anchos.py`, 360/390/430) y capturar el checkout real por
permalink de carrito (`_mira_checkout.py`, `https://<dominio>/cart/<variante>:1`).

## 5 · Probar el checkout (nunca pagar)

| script | qué |
|---|---|
| `_checkout_vivo.py [prefijo] [--clic-prioritario]` | agrega 1 frasco, entra a /checkout a 390 px y captura la página entera en trozos |
| `_prueba_checkout.py campos` · `envio <prov> <cp> <ciudad> [calle]` | lista los campos; llena una dirección FICTICIA y lee los métodos de envío |
| `_prueba_pago_mp.py` | aprieta «Pagar ahora» con datos ficticios y se detiene en la pantalla de Mercado Pago |
| `_prueba_mp_visible.py <url_mp>` | abre el link de MP en un Chrome CON ventana y perfil temporal |
| `_pagos.py` + `_pagos_resumen.py` | mezcla de métodos de pago de todos los pedidos (Shop Pay, tarjetas, PayPal, wallets) por mes |

Todos usan `qa_movil/_mide_movil.py` (Chrome headless propio con `--user-data-dir` temporal: no tocan el Chrome
del usuario). Tienen variante/dominio escritos → parametrizar.

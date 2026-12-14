# Conexión a una tienda Shopify (client_credentials)

Cómo nos conectamos DE VERDAD a las tiendas (Marca1, Marca2 CL, Marca2 AR, Marca3/Marca4, Solara).
Fuentes: memoria `shopify-client-credentials`, `D:\CarpetaAnterior\GUIA_SHOPIFY_CLAUDE.md`, `ARCHIVO_MARCA2.md`.

## 1 · Lo que hace el humano una vez por tienda (checklist)

1. Dev Dashboard de Shopify → crear la app propia de la tienda (en Marca2 CL se llama «Claude Ops»; es la
   MISMA app que después lleva las extensiones de checkout, ver `checkout-propio.md`).
2. Darle los scopes. Lo mínimo para operar tema + tienda: `read/write_themes`, `write_theme_code`,
   `read/write_products`, `read/write_content` (páginas), `read/write_files`, `read/write_markets`,
   `read/write_discounts`, `read/write_shipping`, `read/write_translations`, `read/write_locales`,
   `read/write_legal_policies`, `read_orders`, `write_checkout_branding_settings` si se toca el branding del
   checkout. La lista completa que usa Marca2 CL está en `scripts/checkout/claude-ops/shopify.app.toml`.
3. Instalarla en la tienda y copiar **Client ID** y **Client secret** (el secret va a un gestor de contraseñas,
   nunca por chat).
4. Escribir `~/shopify_data/<slug>/creds.json` (fuera del plugin, fuera de git):

```json
{
  "shop": "tienda.myshopify.com",
  "client_id": "…",
  "client_secret": "…",
  "api_version": "2025-01",
  "brand": "<slug>"
}
```

Claves reales que hay hoy en las tiendas: `shop`, `client_id`, `client_secret`, `api_version`, `brand`
(la guía vieja decía `store_name`). Rutas vivas: `~/shopify_data/creds.json` (Marca3/Marca4),
`marca1\creds.json`, `marca2_cl\creds.json`, `marca2_ar\creds.json`, `solara\creds.json`.
En `marca.json` va como `shopify.creds`.

## 2 · El token

`POST https://{shop}/admin/oauth/access_token` con `grant_type=client_credentials&client_id=…&client_secret=…`
(form-urlencoded) → `access_token` de **24 h**, header `X-Shopify-Access-Token`. Se pide en cada corrida; no se
guarda.

**Trampa (15-ago):** hay scripts viejos con tokens `shpat_` pegados (`adv_uk\edit.py`, un `_tok.txt` en
`marca4\scripts\`) y un `_lib.py` que espera `_tokens.json`. Dan **401 «Invalid API key or access
token»**: no es que el acceso se cayera, es que ese método murió. Ante un 401 NO se le piden credenciales al
usuario: se mintea con `creds.json`.

## 3 · Los helpers (elegir uno, no escribir otro)

| helper | para qué | notas |
|---|---|---|
| `scripts/conexion/_cl.py` | **canónico**. `token()`, `gql()`, `rest()`, `asset()`, `tema_main()` | `asset()` sin `tema` edita el tema **PUBLICADO** del momento (lee `themes.json`). `rest()` sale con el CUERPO del error (un 422 se explica ahí) |
| `scripts/conexion/shop_multitienda.py` | varias tiendas en un proceso (`token('bz')`, `token('vt')`), cachea el token 20 h, manda bytes UTF-8 | patrón para cuando un script toca dos tiendas |
| `scripts/conexion/_vt.py` | variante mínima de Marca1 (token al importar, `asset(tema, key, valor)`) | la usan los scripts de `checkout/_pon_review*.py` |
| `scripts/conexion/shopify_read.ps1` | lector PowerShell: `shop`, `orders`, `checkouts`, `summary` → deja JSON crudos en `shopify_data\` | uso: `powershell -File shopify_read.ps1 summary` |

Para una marca nueva: copiar `_cl.py` y cambiar SOLO `CREDS` (es lo que se hizo con `_ar.py` → `_cl.py`).
Sprint 1 del plugin: que lea `marca.json → shopify.creds`.

Uso típico:

```python
import _cl
shop, tok = _cl.token()
temas = _cl.rest(shop, tok, 'themes.json')['themes']
v = _cl.asset(shop, tok, 'templates/index.json')           # lee del publicado
_cl.asset(shop, tok, 'templates/index.json', nuevo)         # escribe en el publicado
r = _cl.gql(shop, tok, '{ shop { name currencyCode } }')
```

## 4 · Reglas al escribir

- **Bytes UTF-8**: en PowerShell `[Text.Encoding]::UTF8.GetBytes($json)` + `-ContentType 'application/json;
  charset=utf-8'`; mandar el string crudo da 400 con acentos/emojis. En Python `json.dumps(...).encode('utf-8')`
  y `ensure_ascii=False` al serializar plantillas.
- **El copy de una PDP NO está en `body_html`** (vacío): vive en el tema (`templates/product.<sufijo>.json` +
  `sections/*.liquid`). Las páginas (`/pages/<handle>`) sí son `body_html` por la API de pages.
- Handles en producción no se renombran (rompen anuncios). El título visible sí se cambia.
- Antes de tocar un template, respaldo (ver `tema-backup-restauracion.md`).

## 5 · Otras vías (cuándo sí)

- **Conector Shopify de claude.ai** (`mcp__claude_ai_Shopify__*`): sirve para consultas rápidas y GraphQL, pero
  la guía de la casa lo deja como referencia: el grueso (tema) se hace con la API local. La tienda que ve sale
  del login del conector, no de `creds.json`.
- **Shopify CLI**: `shopify app deploy` para las extensiones (sesión del usuario: el CLI pide login con `!`).
  `shopify theme pull/push` no se ha usado todavía en la casa (POR CONFIRMAR para el clonado).
- **Chrome local** (extensión Claude in Chrome): solo para lo que no tiene API (Kaching, nombre de la tienda,
  Personalizar checkout). Ver `kaching.md`.

## 6 · Errores típicos

| síntoma | causa | arreglo |
|---|---|---|
| 401 | token `shpat_` viejo | mintear por client_credentials |
| 403 | falta scope | agregarlo en la app y reinstalar |
| 422 en un asset | `richtext` sin `<p>`, image_picker por REST, JSON inválido | leer el cuerpo del 422 (ver `rebrand-tema.md`) |
| acentos rotos (`Ã³`) | payload como string | bytes UTF-8 |
| edité y no cambió | caché de Shopify o se editó otro tema | releer 2 veces con cache-buster; mirar `themes.json` |
| `THROTTLED` en GraphQL | cupo | lotes chicos y reintento con techo (ver `_envios_andreani.py`) |

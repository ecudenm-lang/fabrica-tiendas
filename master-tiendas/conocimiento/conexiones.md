# Conexiones

Las llaves van SIEMPRE en variables de entorno o en archivos de credenciales fuera del plugin.
Nunca dentro de un script ni repetidas en el chat.

| servicio | cómo se conecta | variable / archivo | para qué |
|---|---|---|---|
| Shopify | app propia por client_credentials | `~/shopify_data/<slug>/creds.json` | tema, productos, páginas, descuentos |
| Shopify (lectura rápida) | conector Shopify de claude.ai, CLI `shopify` | sesión | consultas, `theme pull/push`, `app deploy` |
| Meta | Graph API con token de la app | `META_TOKEN` (pendiente: un token por BM) | subir, crear, encender |
| Meta (respaldo) | MCP `meta-ads-local` | sesión del MCP | cuando la app llega al tope (#4) |
| Klaviyo | API REST + conector de claude.ai | `KLAVIYO_API_KEY_<SLUG>` | flows, plantillas, imágenes |
| ClickUp | MCP de ClickUp (cuenta del usuario) o token | `CLICKUP_TOKEN` | tarjetas madre y subtareas |
| kie.ai | API | `KIE_API_KEY` | nano-banana, GPT Image, Grok, Wan |
| Higgsfield | MCP de claude.ai o CLI | sesión | imágenes con varias referencias |
| Codex CLI | `codex` local | sesión | galería con letra chica (0 créditos) |
| ElevenLabs | API | `ELEVENLABS_API_KEY` | TTS, STS, Scribe |
| Apify | API | `APIFY_TOKEN` | TikTok, YouTube, MercadoLibre |
| Arctic Shift | API pública | — | Reddit |
| Trendtrack / gethookd | MCP | sesión | anuncios de la competencia |
| Supabase (hub) | MCP `supabase-bz` + Management API | `SUPABASE_*` | hub de anuncios |
| TrueProfit | MCP `trueprofit` (solo lectura) | sesión | profit y COGS |
| Clarity | API | `tools\clarity_key.txt` → pasar a `CLARITY_KEY` | mapas de calor, embudo |
| Chrome | extensión Claude in Chrome (Chrome local de Windows) | — | Kaching y lo que no tiene API |

**Pendiente (sprint 1):** un `scripts/comun/conexiones.py` que lea `marca.json` + el entorno y
entregue clientes listos (`shopify(slug)`, `meta(slug)`, `klaviyo(slug)`), para que ningún script vuelva a armar su propia conexión.

# Estructura de los flows exportados

Exportado 2026-11-03 21:33 por `exporta_flows.py` (API Klaviyo, revision 2025-07-15).
Cada correo tiene su HTML en `templates/<flow>/`. Los ids de listas y métricas son de la cuenta
de ORIGEN: ver `ids_referenciados.json` para re-mapearlos por nombre en la cuenta destino.

## Welcome CL (ES) - Marca4 · `KLV056` · live

- **Trigger:** list «Email List» (`KLV023`)
- **Filtro del flow:** «Placed Order» count equals 0 (alltime)

- ✉ **E1 · Email 1: Entrega del Cupón** — asunto «¡Aquí está tu regalo de bienvenida! 🎁» · preview «Tu 10% para volver a ver nítido · código MARCACLUB10» · from Marca4 <correo@ejemplo.com> · `templates/KLV056/E1__KLV049.html`
- ⏱ espera 12 hours
- ◇ split: «Opened Email» count equals 0 (flow-start)
  - **SÍ →**
    - ✉ **E2 · Email 3: Bienvenido a Marca3 Club** — asunto «Te damos la bienvenida 👋» · preview «Por qué más de 10.000 personas ya confían en Marca4» · from Marca4 <correo@ejemplo.com> · `templates/KLV056/E2__KLV052.html`
    - ⏱ espera 1 days
    - ✉ **E3 · Email 4: Nuestra Historia** — asunto «¿Sabes qué? Así somos 💚» · preview «Queremos contarte por qué existe Marca4» · from Marca4 <correo@ejemplo.com> · `templates/KLV056/E3__KLV018.html`
    - ⏱ espera 1 days
    - ✉ **E4 · Email 5: Nuestros Bestsellers** — asunto «¡Te lo teníamos que presentar! 💚» · preview «Lo que más están eligiendo quienes cuidan su vista» · from Marca4 <correo@ejemplo.com> · `templates/KLV056/E4__Tuwfy8.html`
    - ⏱ espera 1 days
    - ✉ **E5 · Email 6: Social Proof** — asunto «No lo decimos nosotros, lo dicen ellos ⭐» · preview «Excelente: 4,8 sobre más de 10.000 opiniones» · from Marca4 <correo@ejemplo.com> · `templates/KLV056/E5__KLV060.html`
    - ⏱ espera 2 days
    - ✉ **E6 · Email 7: Recordatorio Cupón** — asunto «Tu 10% vence mañana ⏰» · preview «Envío gratis a todo Chile · Garantía de 90 días» · from Marca4 <correo@ejemplo.com> · `templates/KLV056/E6__KLV036.html`
    - ✎ actualiza perfil: properties['Completed Welcome Series']=True
  - **NO →**
    - ⏱ espera 1 days
    - ✉ **E7 · Email 2: Resend del Cupón** — asunto «¿Esto es lo que andabas buscando? 👀» · preview «Sin cirugía, sin gotas y sin pastillas» · from Marca4 <correo@ejemplo.com> · `templates/KLV056/E7__KLV015.html`
    - ↪ *se une al camino de arriba en: ✉ **E2 · Email 3: Bienvenido a Marca3 Club** — asunto «Te damos la bienvenida 👋» · pr*

## Carrito Abandonado CL (ES) - Marca4 · `KLV061` · live

- **Trigger:** metric «Checkout Started» (`KLV070`, Shopify)
- **Filtro del flow:** «Placed Order» count equals 0 (flow-start)

- ⏱ espera 5 minutes
- ✉ **E1 · (Test Time Delay) Abandoned Cart Ignited: Email 1** — asunto «{{ first_name|default:'Hey👋🏼' }} ¡Tu pedido está listo! 🚀» · preview «¿La dirección de entrega es correcta?» · from Marca4 <correo@ejemplo.com> · `templates/KLV061/E1__KLV057.html`
- ⏱ espera 3 hours
- ✉ **E2 · (Test Time Delay) Abandoned Cart Ignited: Email 2** — asunto «Te lo reservamos» · preview «Tu Marca4 sigue guardado · envío gratis a todo Chile» · from Marca4 <correo@ejemplo.com> · `templates/KLV061/E2__KLV013.html`
- ⏱ espera 6 hours
- ✉ **E3 · Abandoned Cart Ignited: Email 3** — asunto «{{ first_name|default:'¡Psst!' }} ¡Aquí tienes un regalo! 🎁» · preview «Un 10% para terminar tu pedido hoy» · from Marca4 <correo@ejemplo.com> · `templates/KLV061/E3__KLV069.html`
- ⏱ espera 23 hours
- ✉ **E4 · Abandoned Cart Ignited: Email 4** — asunto «Últimas horas ⏰» · preview «Si no finalizas hoy, tu pedido no podrá guardarse.» · from Marca4 <correo@ejemplo.com> · `templates/KLV061/E4__KLV045.html`

## Browse Abandonment CL (ES) - Marca4 · `KLV043` · live

- **Trigger:** metric «Viewed Product» (`KLV041`, API)
- **Filtro del flow:** «Checkout Started» count equals 0 (flow-start) · O · «Placed Order» count equals 0 (flow-start) · O · {"type": "profile-not-in-flow", "timeframe_filter": {"type": "date", "operator": "in-the-last", "unit": "day", "quantity": 30}}

- ⏱ espera 2 hours
- ✉ **E1 · Browse Abandonment: Email #1** — asunto «{{ first_name }}, ¿viste algo que te gustó? 👀» · preview «Sigue aquí esperándote» · from Marca4 <correo@ejemplo.com> · `templates/KLV043/E1__KLV058.html`

## Post Purchase CL (ES) - Marca4 · `KLV030` · live

- **Trigger:** metric «Placed Order» (`KLV051`, Shopify)

- ⏱ espera 5 minutes
- ◇ split: «Placed Order» count equals 1 (alltime)
  - **SÍ →**
    - ✉ **E1 · New Customer: Gracias por tu Compra** — asunto «Gracias por tu compra, {{ first_name }} — ya lo estamos preparando 💚» · preview «Elegiste cuidar tu vista de verdad» · from Marca4 <correo@ejemplo.com> · `templates/KLV030/E1__KLV001.html`
    - ⏱ espera 3 days
    - ✉ **E2 · New Customer: Confirmación Envío** — asunto «¡{{ first_name }}, tu pedido está en camino! 🚚» · preview «Llega en 3 a 7 días hábiles · 5 cosas sobre tu Marca4» · from Marca4 <correo@ejemplo.com> · `templates/KLV030/E2__KLV067.html`
    - ⏱ espera 25 days hasta las 11:00:00 (America/Santiago)
    - ✉ **E3 · New Customer: Incentivo de Compra** — asunto «¿Ya viste tu regalo, {{ first_name }}? 💚» · preview «Gracias por confiar · aquí tu 5% OFF» · from Marca4 <correo@ejemplo.com> · `templates/KLV030/E3__KLV053.html`
  - **NO →**
    - ◇ split: «Placed Order» count equals 2 (alltime)
      - **SÍ →**
        - ✉ **E4 · Repeat Customer: Gracias por tu Compra 2** — asunto «{{ first_name }}, volviste 💚» · preview «No sabes lo que significa para nosotros» · from Marca4 <correo@ejemplo.com> · `templates/KLV030/E4__KLV040.html`
        - ⏱ espera 3 days
        - ✉ **E5 · Repeat Customer: Confirmación Envío 2** — asunto «¡{{ first_name }}, tu pedido está en camino! 🚚» · preview «Llega en 3 a 7 días hábiles · 5 cosas sobre tu Marca4» · from Marca4 <correo@ejemplo.com> · `templates/KLV030/E5__KLV038.html`
        - ⏱ espera 25 days hasta las 11:00:00 (America/Santiago)
        - ✉ **E6 · Repeat Customer: Cross Sell + Descuento** — asunto «{{ first_name|default:'Oye' }}, ¡ganaste algo! 🎁✨» · preview «¡Ganaste! Mira tu premio 🎁» · from Marca4 <correo@ejemplo.com> · `templates/KLV030/E6__KLV055.html`
      - **NO →**
        - ✉ **E7 · Loyal Customer: Cross-Sell + Descuento** — asunto «{{ first_name|default:'Hey' }}, ahora eres VIP 💚» · preview «10% permanente con el código VIP10» · from Marca4 <correo@ejemplo.com> · `templates/KLV030/E7__KLV026.html`
        - ⏱ espera 33 hours
        - ✉ **E8 · Customer: Confirmación Envío 3** — asunto «¡{{ first_name }}, tu pedido está en camino! 🚚» · preview «Llega en 3 a 7 días hábiles · 5 cosas sobre tu Marca4» · from Marca4 <correo@ejemplo.com> · `templates/KLV030/E8__KLV021.html`

## Winback CL (ES) - Marca4 · `KLV072` · live

- **Trigger:** metric «Placed Order» (`KLV051`, Shopify)
- **Filtro del flow:** «Placed Order» count equals 0 (flow-start)

- ⏱ espera 75 days hasta las 12:00:00 (US/Eastern)
- ✉ **E1 · Winback: Email 1** — asunto «Ya ha pasado un tiempo {{ first_name }}...» · preview «Tu vista no debería quedar en pausa» · from Marca4 <correo@ejemplo.com> · `templates/KLV072/E1__KLV048.html`
- ⏱ espera 15 days hasta las 09:00:00 (US/Eastern)
- ✉ **E2 · Winback: Email 2** — asunto «{{ first_name }}, te extrañamos 💚» · preview «90 días para decidir · envío gratis a todo Chile» · from Marca4 <correo@ejemplo.com> · `templates/KLV072/E2__KLV034.html`


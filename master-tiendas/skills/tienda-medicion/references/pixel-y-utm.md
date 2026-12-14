# Píxel, dataset, UTMs y links `/discount/`

## 1. Píxel y dataset (antes de gastar)

**Herramienta:** MCP `meta-ads-local` (otra app de Meta, sirve también de respaldo cuando la app
GrowthGuide está al tope `(#4)`): `ads_get_datasets` (qué píxeles ve la cuenta),
`ads_get_dataset_details`, `ads_get_dataset_stats` (eventos por tipo y por emisor navegador/servidor),
`ads_get_dataset_quality` (calidad de coincidencia, deduplicación).

Pasos:
1. Confirmar el píxel **vivo** de la marca y su BM dueño. Puede haber dos con el mismo nombre:
   en Marca2 Argentina el vivo es `1234567890123456` (BM Descuentados, por WeTracked) y el
   `1234567890123456` (Delegga) está muerto desde marzo. Se anota en `marca.json → meta.pixel`.
2. Ver qué lo emite en la tienda: canal de Facebook de Shopify, una app (Omega, WeTracked) o
   custom pixel. **Un solo emisor de navegador + un solo emisor de servidor, con el mismo
   `event_id`.** Dos emisores de servidor = eventos duplicados (ver trampa del ViewContent).
3. Pedido de prueba en móvil: PageView → ViewContent → AddToCart → InitiateCheckout → Purchase
   visibles en `ads_get_dataset_stats` (o en el Administrador de eventos) y el pedido en Shopify.
   Un píxel nuevo puede decir «nunca se disparó» las primeras horas (pasó con WeTracked en AR el 30-sep).
4. Cruzar compras: `compras Meta ÷ pedidos Shopify` por semana. Sano ≈ 0,75-0,85 (Marca2). Si
   pasa de 1, hay duplicado.

**Trampas medidas:**
- **ViewContent ×2 en Marca2 Chile desde ~13-jul-2026** (píxel `123456789012345`, app Omega con
  CAPI): servidor = 2× navegador cada hora y solo ~51 % de los VC con `external_id` → otro emisor
  de servidor sin deduplicar (sospecha: ejemplo.com Connect). Las compras no se duplicaron. El
  adv→PDP del dashboard sale ~2× desde esa fecha. **POR CONFIRMAR:** si ya se arregló.
- WeTracked reporta ~50 % de LPV contra sesiones de Shopify en AR: Meta subcuenta, no se pierde gente.
- Kaching manda «COMPRA 1» en dos líneas y Shopify Analytics pierde ese ATC (Meta lo cuenta bien).
- Shopify Payments: el wallet de Shop Pay es `SHOPIFY_PAY`; REST no trae el wallet, GraphQL
  `CardPaymentDetails.wallet` sí.

## 2. UTMs (convención de la casa)

Plantilla (`marca.json → utm.plantilla`), puesta por el lanzador en `url_tags` del creativo:

```
utm_source=meta&utm_medium=paid&utm_campaign=<pdp | handle de la landing>&utm_content=b<NN>-<slug del anuncio>
```

Variantes vistas: Marca2 `utm_campaign=marca2_b<NNN>`, Marca2 AR `marca2_ar_b<N>` + `utm_content=<imagen>`,
Marca4 `vp_cl_batch<N>`. Lo que importa: **batch y anuncio recuperables desde la URL**, porque de
ahí cuelgan la atribución real (`atribucion-real.md`), las sesiones por utm de ShopifyQL y Zigpoll.

- CTAs de las landings hacia la PDP: **solo `utm_campaign=<adv|lp>-<ángulo>`** (sin source/medium,
  para no reatribuir el canal en Shopify). Clarity desglosa la dimensión `Campaign` y así se mide
  el paso landing → PDP (`clarity.md`). Las landings nuevas llevan un script que pasa las utm del
  anuncio a los botones.

### Auditar y arreglar utm en anuncios ya encendidos (27-oct-2026)

Scripts en `scripts/utm/` (originales `D:\apify\marca1\utm_fix\`):

```bash
python _audita.py              # solo lee: anuncios encendidos y si su link/url_tags trae utm → _auditoria.json
python _pone_utm.py            # creativo nuevo que REUSA EL MISMO POST (object_story_id) + url_tags; resumible (_UTM_IDS.json)
python _pone_utm.py --verifica # relee post, estado y url_tags
```

Resultado aquel día: 68 de 122 encendidos sin utm (33 % del gasto de 7 días) → 68/68 arreglados con
el mismo post (likes y comentarios intactos). Dependen de `meta.py` (`sys.path` a
`D:\apify\marca1\informe_panda7`; en el plugin está en `tienda-operacion/scripts/profit/meta.py`).

Gotchas:
- Un `asset_feed_spec` solo con `message_extensions` de Messenger da **(#3) Application does not have
  the capability**: se crea sin eso (pierde el botón de Messenger).
- Tras un cambio masivo de creativos, **verificar el estado al final**, no solo justo después: un
  anuncio quedó PAUSED aunque el script lo había releído ACTIVE.
- Cambiar el creativo deja el anuncio en revisión; Meta sigue sirviendo la versión anterior mientras revisa.

## 3. Links `/discount/CÓDIGO?redirect=…` (probado con curl el 12-oct-2026)

El 302 de Shopify conserva **solo el path** de `redirect` y le pega los parámetros de la URL de AFUERA.
Las utm metidas dentro de `redirect` (codificadas) **se pierden**.

```
MAL:  /discount/AJO10?redirect=%2Fproducts%2Fx%3Futm_source%3Dmeta...
BIEN: /discount/AJO10?redirect=%2Fproducts%2Fx&utm_source=meta&utm_medium=paid&utm_campaign=pdp&utm_content=b85-...
```

Comprobar con `curl -sI "<link>"` que el `Location` final trae las utm. Los lanzadores
`_lanza.py` (Marca1 BOFU) y `_lanza_bof_cl.py` (Marca4) ya arman el link bien.
Si un anuncio salió con las utm adentro, se arregla con el método de `_pone_utm.py` (mismo post,
`url_tags` afuera).

## 4. ShopifyQL para sesiones por utm y por landing

Los scripts `_shopify_utm*.py`, `_shopify_landing2.py` y `_embudo_sitio.py` de
`tienda-operacion/scripts/lecturas/informe_creativos/` consultan `shopifyqlQuery` (sesiones, ATC,
checkout, compra por `utm_*`, `landing_page_path`, `referrer_source`). Ver `tienda-operacion/references/lecturas-embudo.md`.

# Checklist humano · <marca>

Lo que Claude no puede hacer solo, ya sea porque hay que pagar, verificar identidad o
aprobar un OAuth. Cuando algo queda hecho, se anota el dato en `marca.json` y Claude sigue.

## Shopify
- [ ] Crear la tienda y elegir el plan → `shopify.tienda`
- [ ] Shopify Payments: datos bancarios y verificación de identidad
- [ ] Comprar o conectar el dominio → `marca.dominio`
- [ ] Instalar la app propia (client_credentials) y guardar `creds.json`
- [ ] Instalar Kaching (OAuth). Claude lo configura después por Chrome
- [ ] Instalar la app de reseñas (si va)
- [ ] Instalar Klaviyo (OAuth)

## Meta
- [ ] BM con acceso para el token de la app → `meta.bm`
- [ ] Cuenta publicitaria con medio de pago → `meta.cuenta`
- [ ] Píxel / dataset compartido con la cuenta → `meta.pixel`
- [ ] Página(s) de Facebook e Instagram → `meta.pagina_pdp`, `meta.pagina_advertorial`, `meta.instagram`
- [ ] Verificación del dominio en el BM

## Klaviyo
- [ ] Cuenta → `klaviyo.cuenta`
- [ ] Remitente y DNS (DKIM, SPF, DMARC) del dominio → `klaviyo.remitente`

## Equipo
- [ ] Lista de ClickUp para los creativos → `clickup.lista`
- [ ] COGS por pack (tabla del proveedor) → `producto.cogs_por_pack`
- [ ] Foto limpia del envase → `producto.envase_ref`

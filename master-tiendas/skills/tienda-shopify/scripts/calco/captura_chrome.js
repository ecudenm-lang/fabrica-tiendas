// Captura de la tienda de referencia desde el Chrome del usuario (la ficha da 429 a curl: protección anti-bots de Shopify).
// Uso: abrir la ficha en Chrome, rechazar cookies, correr esto con javascript_tool (antes, un scroll hasta abajo
// para que cargue lo perezoso). Descarga UN json (Chrome bloquea la 2.ª descarga automática del mismo sitio).
// Ajustar PAGINAS y HANDLES con /products.json, /pages.json y /collections.json (esos sí responden a curl).
const espera = ms => new Promise(r => setTimeout(r, ms));
const PAGINAS = ['/', '/collections/all', '/cart', '/search', '/policies/refund-policy', '/policies/privacy-policy',
  '/policies/terms-of-service', '/policies/shipping-policy', '/policies/contact-information', '/policies/legal-notice' /* + /products/<x>, /pages/<x> */];
const HANDLES = [/* handles de producto */];
const R = {url: location.href, capturado: new Date().toISOString(), theme: Shopify.theme, pdp_dom: document.documentElement.outerHTML, pages: {}, js: {}, css: {}, errors: []};
for (const p of PAGINAS) { try { const r = await fetch(p, {credentials: 'include'}); R.pages[p] = {status: r.status, html: await r.text()}; } catch (e) { R.errors.push(p + ' ' + e); } await espera(700); }
for (const h of HANDLES) { try { R.js[h] = await (await fetch('/products/' + h + '.js')).json(); } catch (e) { R.errors.push('js ' + h + ' ' + e); } await espera(400); }
for (const l of document.querySelectorAll('link[rel=stylesheet]')) { try { R.css[l.href] = await (await fetch(l.href)).text(); } catch (e) { R.errors.push('css ' + l.href + ' ' + e); } }
const blob = new Blob([JSON.stringify(R)], {type: 'application/json'});
const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'ref.json'; document.body.appendChild(a); a.click(); a.remove();
({mb: (blob.size / 1048576).toFixed(1), paginas: Object.fromEntries(Object.entries(R.pages).map(([k, v]) => [k, v.status + ' ' + v.html.length])), css: Object.keys(R.css).length, errores: R.errors})

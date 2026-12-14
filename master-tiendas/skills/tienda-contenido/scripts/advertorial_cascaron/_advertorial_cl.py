# -*- coding: utf-8 -*-
"""Monta el advertorial chileno a partir del que corria en Mexico.

QUE SE CONSERVA
  La arquitectura entera, porque es la que funcionaba: confesion del oftalmologo -> la
  paciente que le marco -> los sintomas que ya son aviso -> por que la pastilla, la gota y
  la graduacion no alcanzan -> el producto -> como se usa -> que cambia por semanas ->
  los dos activos -> esperar contra actuar -> preguntas -> tres testimonios -> oferta.
  Y las mismas fotos: los packshots ya muestran NUESTRO frasco, asi que valen tal cual.

QUE CAMBIA, Y POR QUE
  · **Precio**: $499/$999 MXN -> **$24.990/$49.980 CLP** (3-sep: el usuario bajo el frasco
    suelto a 24.990 en Kaching y el tachado paso a 49.980 en la lista de Chile). Ahorro 50%.
  · **Garantia: 30 -> 90 dias**, en los cuatro sitios donde aparecia. No es un adorno: 90 es
    lo que promete la PDP, lo que dicen las politicas y lo que repite el ebook. Dejarlo en
    30 seria contradecir la propia pagina de destino a un clic de distancia.
  · **Enlaces** -> nuestra PDP en `ejemplo.com`.
  · **Chilenismos**: gafas -> lentes, movil -> celular, conducir -> manejar, coste -> costo,
    conservadores -> conservantes.
  · **Color**: el teal `#008f98` de Mexico -> el verde del carton, `#0E5348`.
  · **Testimonios**: mismas fotos, nombres y comunas chilenas.
  · **El HERO estaba roto**: el original apuntaba a un `images.jpg` de **279x181** — una
    miniatura — y ademas su `alt` decia «mujer mayor entrecerrando los ojos» cuando la foto
    es **una cirugia ocular**. La foto se conserva (el usuario la queria) escalada a 4K con
    `bytedance_image_upscale`, y el alt se corrige para que diga lo que de verdad se ve.
  · **Las cifras se alinean con la PDP**: el original decia «4.8 · 1.726 resenas» en un sitio
    y «+10.000 clientes» en otro. Aqui va 4,8 y +10.000 opiniones, que es lo que el lector
    va a ver al hacer clic.
"""
import io
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

CREDS = os.path.expanduser('~/shopify_data/creds.json')
API = '2025-01'
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HANDLE = 'adv-cl-marca4-oftalmologo'
TITULO = 'Confesión de un oftalmólogo — Marca4'
PDP = 'https://ejemplo.com'


def token():
    c = json.load(io.open(CREDS, encoding='utf-8'))
    d = urllib.parse.urlencode({'client_id': c['client_id'],
                                'client_secret': c['client_secret'],
                                'grant_type': 'client_credentials'}).encode()
    r = urllib.request.urlopen(urllib.request.Request(
        'https://%s/admin/oauth/access_token' % c['shop'], data=d), timeout=30)
    return c['shop'], json.loads(r.read())['access_token']


def rest(shop, tok, path, datos=None, metodo='GET'):
    u = 'https://%s/admin/api/%s/%s' % (shop, API, path)
    req = urllib.request.Request(
        u, data=json.dumps(datos).encode('utf-8') if datos else None, method=metodo,
        headers={'X-Shopify-Access-Token': tok, 'Content-Type': 'application/json'})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=120).read())
    except urllib.error.HTTPError as e:
        print('HTTP %s -> %s' % (e.code, e.read().decode('utf-8', 'replace')[:400]))
        raise


def html(u):
    B = '{{CTA}}'
    cta = ('<div class="pc-cta-wrap pc-cta-mid"><a class="pc-cta" href="%s">'
           'Revisar disponibilidad ›</a></div>' % PDP)

    doc = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:ital,wght@0,400;0,500;0,600;0,700;1,500&display=swap');
header, footer, .site-header, .site-footer, .header, .footer, .header-wrapper,
.announcement-bar, .announcement, .shopify-section-group-header-group,
.shopify-section-group-footer-group, [id^="shopify-section-header"],
[id^="shopify-section-footer"], [id*="announcement"], #shopify-section-header,
#shopify-section-footer { display:none !important; }
.page-title, .page__title, .main-page-title, .page-header, .page__header,
.template-page__title, .title-wrapper, .section-header__title,
[class*="page-title"] { display:none !important; }
h1:not(.pc-h1) { display:none !important; }
main, #MainContent, .main-content, .content-for-layout, .shopify-section,
.template-page, .page-width, .page-container { padding-top:0 !important; margin-top:0 !important; }
.main-content, main .page-width, .page-content, .rte { max-width:none !important; }
.pc-ad{
  --green:#0E5348; --green-d:#0A3F36; --green-soft:#EAF3F0;
  --ink:#1a221d; --muted:#5b6b63; --line:#e7ece9;
  --red:#c44; --amber:#E8901A; --bg:#ffffff; --cream:#f7faf8;
  font-family:'Poppins',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;
  color:var(--ink); background:var(--bg); line-height:1.65;
  -webkit-font-smoothing:antialiased; letter-spacing:.1px;
  position:relative; width:100vw; max-width:100vw;
  margin-left:calc(50% - 50vw); margin-right:calc(50% - 50vw); margin-top:0;
  overflow-x:hidden; overflow-x:clip;
}
.pc-ad *{box-sizing:border-box;}
.pc-wrap{max-width:720px;margin:0 auto;padding:0 20px;}
.pc-topbar{background:var(--ink);color:#fff;text-align:center;font-size:12px;
  letter-spacing:1.5px;text-transform:uppercase;padding:9px 16px;font-weight:600;}
.pc-tag{display:inline-block;background:var(--green-soft);color:var(--green-d);
  font-size:11.5px;font-weight:700;letter-spacing:1.2px;text-transform:uppercase;
  padding:6px 12px;border-radius:99px;margin:30px 0 16px;}
.pc-h1{font-size:31px;line-height:1.25;font-weight:700;margin:0 0 18px;letter-spacing:-.4px;}
.pc-h1 .hl{color:var(--green-d);}
.pc-byline{display:flex;align-items:center;gap:12px;border-top:1px solid var(--line);
  border-bottom:1px solid var(--line);padding:14px 0;margin:8px 0 26px;}
.pc-avatar{width:46px;height:46px;border-radius:50%;object-fit:cover;flex:0 0 auto;}
/* El tema pisa el border-radius de las imagenes y lo deja en 0: medido en vivo, el avatar
   salia CUADRADO. Se re-ancla con la especificidad de la casa (html body + el contenedor)
   igual que en la PDP con accent_fix. */
html body .pc-ad img.pc-avatar{border-radius:50% !important;}
html body .pc-ad img.pc-real{border-radius:16px !important;}
html body .pc-ad .pc-rev-img{border-radius:12px !important;}
html body .pc-ad .pc-ingr img{border-radius:10px !important;}
.pc-by-name{font-weight:600;font-size:14.5px;display:flex;align-items:center;gap:6px;}
.pc-by-name svg{width:15px;height:15px;}
.pc-by-sub{font-size:12.5px;color:var(--muted);}
.pc-ad img.pc-real{width:100%;height:auto;border-radius:16px;display:block;margin:22px 0;
  box-shadow:0 8px 26px rgba(20,40,30,.08);}
.pc-lead{font-size:17.5px;line-height:1.75;color:#27332c;margin:22px 0;}
.pc-ad p{font-size:16px;margin:16px 0;color:#283029;}
.pc-h2{font-size:23px;line-height:1.3;font-weight:700;margin:44px 0 10px;letter-spacing:-.3px;}
.pc-h2 .hl{color:var(--green-d);}
.pc-ad strong{font-weight:600;color:var(--ink);}
.pc-story{background:#fff;border:1px solid var(--line);border-left:5px solid var(--green);
  border-radius:14px;padding:22px 24px;margin:26px 0;font-size:16.5px;font-style:italic;
  color:#2b352e;line-height:1.75;}
.pc-story .who{display:block;margin-top:14px;font-style:normal;font-weight:600;
  font-size:13.5px;color:var(--green-d);}
.pc-note{background:var(--cream);border:1px solid var(--line);border-left:4px solid var(--green);
  border-radius:12px;padding:16px 18px;margin:22px 0;font-size:15px;color:#36443c;}
.pc-symptoms{background:#fbf7f3;border:1px solid #ece2d6;border-left:5px solid var(--amber);
  border-radius:14px;padding:22px 24px;margin:24px 0;}
.pc-symptoms h4{margin:0 0 12px;font-size:14px;font-weight:700;color:#9a6b16;
  text-transform:uppercase;letter-spacing:.5px;}
.pc-symptoms ul{list-style:none;margin:0;padding:0;}
.pc-symptoms li{display:flex;align-items:flex-start;gap:10px;font-size:15.5px;
  padding:7px 0;font-weight:500;color:#3a342b;}
.pc-symptoms li::before{content:"!";flex:0 0 auto;width:22px;height:22px;background:var(--amber);
  color:#fff;border-radius:50%;display:flex;align-items:center;justify-content:center;
  font-size:13px;font-weight:700;margin-top:1px;}
.pc-fail{margin:18px 0;display:grid;gap:10px;}
.pc-fail-row{display:flex;gap:12px;background:var(--cream);border:1px solid var(--line);
  border-radius:12px;padding:14px 16px;}
.pc-fail-row .x{flex:0 0 auto;width:24px;height:24px;border-radius:50%;background:#eef3f0;
  color:var(--muted);display:flex;align-items:center;justify-content:center;font-weight:700;font-size:13px;}
.pc-fail-row b{display:block;font-size:15px;margin-bottom:2px;}
.pc-fail-row span{font-size:14px;color:var(--muted);}
.pc-steps{display:grid;gap:14px;margin:24px 0;}
.pc-step{display:flex;gap:16px;align-items:flex-start;background:var(--green-soft);
  border:1px solid #d4e6da;border-radius:14px;padding:18px 20px;}
.pc-step .num{flex:0 0 auto;width:40px;height:40px;border-radius:12px;background:var(--green);
  color:#fff;font-weight:700;font-size:18px;display:flex;align-items:center;justify-content:center;}
.pc-step b{display:block;font-size:16px;margin-bottom:3px;}
.pc-step span{font-size:14.5px;color:#3d5249;}
.pc-dose{width:100%;border-collapse:collapse;margin:18px 0;font-size:14.5px;
  border:1px solid var(--line);border-radius:12px;overflow:hidden;}
.pc-dose th,.pc-dose td{padding:12px 14px;text-align:left;border-bottom:1px solid var(--line);}
.pc-dose th{background:var(--green-soft);color:var(--green-d);font-weight:700;font-size:13px;}
.pc-dose tr:last-child td{border-bottom:none;}
.pc-dose td:first-child{font-weight:600;}
.pc-time{display:grid;gap:10px;margin:18px 0;}
.pc-time .row{display:flex;gap:14px;align-items:center;background:#fff;border:1px solid var(--line);
  border-radius:12px;padding:13px 16px;}
.pc-time .w{flex:0 0 auto;background:var(--green-soft);color:var(--green-d);font-weight:700;
  font-size:12.5px;border-radius:8px;padding:6px 10px;min-width:96px;text-align:center;}
.pc-time .t{font-size:14.5px;color:#36443c;}
.pc-stats{display:flex;flex-wrap:wrap;gap:12px;margin:24px 0;}
.pc-stat{flex:1 1 140px;background:var(--cream);border:1px solid var(--line);border-radius:14px;
  padding:18px 16px;text-align:center;}
.pc-stat .big{font-size:26px;font-weight:700;line-height:1;color:var(--green-d);}
.pc-stat .lbl{font-size:12.5px;margin-top:6px;color:var(--muted);letter-spacing:.3px;}
.pc-stars{color:var(--amber);font-size:16px;letter-spacing:2px;line-height:1;}
.pc-compare{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:24px 0;}
.pc-col{border-radius:16px;padding:20px 18px;}
.pc-col.bad{background:var(--cream);border:1px solid var(--line);}
.pc-col.good{background:var(--green-soft);border:1px solid #d4e6da;}
.pc-col h5{margin:0 0 10px;font-size:14px;font-weight:700;}
.pc-col.bad h5{color:#7a685a;} .pc-col.good h5{color:var(--green-d);}
.pc-col .amt{font-size:23px;font-weight:700;line-height:1;margin-bottom:10px;}
.pc-col.bad .amt{color:#7a685a;} .pc-col.good .amt{color:var(--green-d);}
.pc-col ul{list-style:none;margin:0;padding:0;font-size:13.5px;color:#445;}
.pc-col li{padding:4px 0;display:flex;gap:7px;}
@media(max-width:520px){.pc-compare{grid-template-columns:1fr;}}
.pc-ingr{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:22px 0;}
.pc-ingr .it{background:#fff;border:1px solid var(--line);border-radius:14px;padding:14px;}
.pc-ingr img{width:100%;height:120px;object-fit:cover;border-radius:10px;margin:0 0 10px;box-shadow:none;}
.pc-ingr b{font-size:14px;display:block;margin-bottom:3px;color:var(--green-d);}
.pc-ingr span{font-size:12.5px;color:var(--muted);line-height:1.5;}
@media(max-width:520px){.pc-ingr{grid-template-columns:1fr;}}
.pc-faq{margin:18px 0;}
.pc-faq details{border:1px solid var(--line);border-radius:12px;margin-bottom:10px;background:#fff;}
.pc-faq summary{cursor:pointer;padding:16px 18px;font-weight:600;font-size:15px;list-style:none;
  display:flex;justify-content:space-between;align-items:center;gap:12px;}
.pc-faq summary::-webkit-details-marker{display:none;}
.pc-faq summary::after{content:"+";color:var(--green-d);font-size:20px;font-weight:700;flex:0 0 auto;}
.pc-faq details[open] summary::after{content:"–";}
.pc-faq .a{padding:0 18px 16px;font-size:14.5px;color:#36443c;}
.pc-reviews{display:grid;gap:16px;margin:24px 0;}
.pc-review{background:#fff;border:1px solid var(--line);border-radius:16px;padding:20px 22px;}
.pc-rev-top{display:flex;align-items:center;gap:12px;margin-bottom:10px;}
.pc-rev-img{width:100%;height:auto;border-radius:12px;margin-bottom:14px;display:block;box-shadow:0 4px 14px rgba(20,40,30,.06);}
.pc-rev-av{width:40px;height:40px;border-radius:50%;background:var(--green-soft);color:var(--green-d);
  font-weight:700;display:flex;align-items:center;justify-content:center;flex:0 0 auto;}
.pc-rev-name{font-weight:600;font-size:14.5px;display:flex;align-items:center;gap:6px;flex-wrap:wrap;}
.pc-rev-name .vf{font-size:11px;color:var(--green-d);background:var(--green-soft);
  padding:2px 7px;border-radius:99px;font-weight:600;}
.pc-review .rv-title{font-weight:600;font-size:15px;margin:2px 0 4px;}
.pc-review p{font-size:14.5px;margin:6px 0 0;color:#37433c;}
.pc-offer{background:linear-gradient(180deg,#ffffff,#f4f9f5);border:1px solid #d8e8dd;
  border-radius:22px;padding:26px 24px;margin:40px 0 20px;box-shadow:0 20px 50px rgba(14,83,72,.12);}
.pc-offer .badge{display:inline-block;background:var(--green);color:#fff;font-weight:700;
  font-size:12.5px;padding:6px 14px;border-radius:99px;letter-spacing:.5px;margin-bottom:14px;}
.pc-offer img.pc-real{margin-top:0;}
.pc-offer-title{font-size:21px;font-weight:700;line-height:1.3;margin:0 0 6px;}
.pc-offer-rev{display:flex;align-items:center;gap:8px;font-size:13px;color:var(--muted);margin-bottom:14px;}
.pc-price{display:flex;align-items:baseline;gap:12px;margin:14px 0;flex-wrap:wrap;}
.pc-price .now{font-size:34px;font-weight:700;color:var(--green-d);}
.pc-price .was{font-size:18px;color:#a7b3ad;text-decoration:line-through;}
.pc-price .save{background:var(--green-soft);color:var(--green-d);font-weight:700;
  font-size:12.5px;padding:5px 10px;border-radius:8px;}
.pc-benefits{list-style:none;padding:0;margin:16px 0;display:grid;gap:9px;}
.pc-benefits li{display:flex;gap:10px;font-size:14.5px;align-items:flex-start;}
.pc-benefits li::before{content:"\\2713";flex:0 0 auto;width:22px;height:22px;background:var(--green);
  color:#fff;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:700;}
.pc-cta-wrap{text-align:center;margin:20px 0 0;}
.pc-cta{display:inline-flex;align-items:center;justify-content:center;gap:10px;
  background:var(--green) !important;color:#fff !important;font-weight:700;font-size:18px;padding:18px 40px;
  border:none !important;border-radius:14px;text-decoration:none !important;letter-spacing:.3px;
  box-shadow:0 10px 24px rgba(14,83,72,.3);transition:transform .15s,background .15s;
  text-transform:uppercase;width:100%;max-width:460px;}
.pc-cta:visited,.pc-cta:active{color:#fff !important;}
.pc-cta:hover{transform:translateY(-2px);background:var(--green-d) !important;color:#fff !important;}
.pc-cta-sub{display:block;font-size:13px;color:var(--muted);margin-top:10px;}
.pc-cta-mid{margin:34px 0;}
/* ── la barra fija ────────────────────────────────────────────────────────────
   Va FUERA de .pc-ad y con los colores escritos a mano en vez de por variable:
   position:fixed cuelga del viewport, asi que si algun dia .pc-ad recibe un
   transform o un contain deja de ser fija sin avisar. Suelta no depende de nada.
   El boton es el MISMO que el del cuerpo —verde, mayusculas, mismo radio— porque
   una barra con un boton de otro color se lee como de otra web.
   El :not(#pcSticky) es para ganarle al hover global del tema, que pinta los
   botones del marron de canela y llega a especificidad (0,4,1).                */
.pc-sticky{position:fixed;left:0;right:0;bottom:0;z-index:2147483000;
  background:#fff;border-top:3px solid #0E5348;box-shadow:0 -6px 22px rgba(10,63,54,.16);
  transform:translateY(115%);transition:transform .26s ease;
  font-family:'Poppins',-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;}
.pc-sticky.on{transform:translateY(0);}
.pc-sticky-in{max-width:720px;margin:0 auto;padding:10px 14px;text-align:center;}
html body .pc-sticky a.pc-sticky-btn,
html body .pc-sticky a.pc-sticky-btn:visited,
html body .pc-sticky a.pc-sticky-btn:active{
  background:#0E5348 !important;color:#fff !important;font-weight:700;
  font-size:16px;padding:15px 30px;border:none !important;border-radius:12px;
  text-decoration:none !important;letter-spacing:.3px;text-transform:uppercase;
  display:inline-flex;align-items:center;justify-content:center;
  width:100%;max-width:460px;}
html body .pc-sticky a.pc-sticky-btn:hover:not(#pcSticky),
html body .pc-sticky a.pc-sticky-btn:focus:not(#pcSticky){
  background:#0A3F36 !important;color:#fff !important;}
@media (max-width:520px){
  .pc-sticky-in{padding:9px 12px;}
  html body .pc-sticky a.pc-sticky-btn{font-size:15px;padding:14px 20px;}
}
.pc-trust{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin-top:16px;font-size:12px;color:var(--muted);}
.pc-trust span{background:#fff;border:1px solid var(--line);padding:6px 11px;border-radius:99px;
  display:inline-flex;align-items:center;gap:5px;}
.pc-disc{font-size:11.5px;color:#9aa6a0;line-height:1.6;margin:30px 0;text-align:center;
  border-top:1px solid var(--line);padding-top:18px;}
@media(max-width:600px){.pc-h1{font-size:25px;} .pc-h2{font-size:20px;} .pc-lead{font-size:16px;}
  .pc-topbar{font-size:10.5px;letter-spacing:1px;padding:8px 12px;white-space:normal;}}
</style>

<div class="pc-ad">
<div class="pc-topbar">SALUD VISUAL · INFORME ESPECIAL</div>
<div class="pc-wrap">

<span class="pc-tag">Confesión de un oftalmólogo</span>
<h1 class="pc-h1">Pasé 22 años operando ojos que llegaron demasiado tarde al pabellón. <span class="hl">Hasta que entendí una verdad incómoda:</span> el ojo no se apaga de golpe — avisa durante años, y casi nadie lo escucha a tiempo.</h1>

<div class="pc-byline">
<img class="pc-avatar" src="{01_autor_dr_rojas}" alt="Dr. Esteban Rojas, oftalmólogo">
<div>
<div class="pc-by-name">Por el Dr. Esteban Rojas <svg viewbox="0 0 24 24" fill="#0E5348"><circle cx="12" cy="12" r="10"></circle><path d="M10 16.2l-3.5-3.5 1.4-1.4L10 13.4l5.6-5.6L17 9.2z" fill="#fff"></path></svg></div>
<div class="pc-by-sub">Oftalmólogo · 22 años tratando degeneración macular, cataratas y cirugía ocular · Revisado en 2026</div>
</div>
</div>

<img class="pc-real" src="{02_hero_4k}" alt="Cirugía ocular en pabellón: manos con guantes operando un ojo con separador de párpados">

<p class="pc-lead">Durante años escuché la misma frase en consulta: <strong>«Doctor, pensé que era normal por la edad»</strong>. Y en salud visual, esa frase se paga cara. Porque cuando la visión borrosa, las manchas o el deslumbramiento por fin se vuelven imposibles de ignorar, casi nunca seguimos hablando de prevención. Hablamos de <strong>inyecciones, láser, pabellón y de perder la independencia para algo tan simple como manejar de noche o reconocer una cara</strong>.</p>

<div class="pc-story">«La paciente que más me marcó fue una mujer de 68 años. Llegó llorando porque ya no podía manejar de noche, no distinguía bien las caras y le habían dicho que probablemente terminaría en cirugía. Me miró y preguntó: <strong>“¿De verdad no había nada que pudiera haber hecho antes?”</strong> Esa pregunta me persiguió durante años. Porque la respuesta era incómoda: sí, el ojo sí avisa. Pero casi nadie le hace caso a tiempo.» <span class="who">— Dr. Esteban Rojas, oftalmólogo</span></div>

<p>La mayoría cree que la visión se pierde de golpe. No es así. La mácula, el cristalino y los tejidos internos del ojo se deterioran durante años antes de que el paciente sienta que «ya no ve como antes». Y cuando por fin aparece el miedo, las opciones suelen sonar igual: <strong>lentes más fuertes, más controles, gotas, suplementos que no hacen nada, inyecciones o cirugía</strong>.</p>

<div class="pc-symptoms">
<h4>Si te ocurre esto, tu visión ya está pidiendo ayuda</h4>
<ul>
<li>Ves borroso aunque uses lentes ópticos o de contacto</li>
<li>Las luces de los autos de noche te encandilan más que antes</li>
<li>Necesitas más luz para leer o mirar el celular</li>
<li>Te cuesta distinguir detalles, rostros o letras chicas</li>
<li>Sientes cansancio visual después de pantallas o lectura</li>
<li>Tu graduación cambia cada año y nada parece detenerlo</li>
</ul>
</div>

<p>Estas señales no aparecen porque sí. Son el aviso de que el ojo está perdiendo defensa antioxidante y soporte nutricional justo donde más lo necesita: <strong>la mácula</strong>, el área responsable de la visión central, la lectura, los detalles y la nitidez. Ignorarlo es lo que lleva a miles de personas a sentarse frente al especialista cuando el daño ya exige procedimientos más agresivos.</p>

<h2 class="pc-h2">El error que vi durante años: esperar a que la única salida sea <span class="hl">el pabellón</span></h2>

<img class="pc-real" src="{03_diagrama_macula}" alt="Diagrama: mácula sana frente a mácula desgastada">

<p>En degeneración macular, cataratas y deterioro visual asociado a la edad, el patrón suele repetirse: primero aparece visión borrosa, después deslumbramiento, después inseguridad para manejar, leer o caminar en lugares con poca luz. El paciente compra lentes más fuertes, prueba gotas comunes o toma cápsulas de luteína. Pero el problema sigue avanzando.</p>

<p>El motivo es simple y brutal: <strong>muchas soluciones llegan tarde o llegan mal</strong>. Las pastillas tienen que pasar por el sistema digestivo antes de que una pequeña fracción de sus activos llegue al ojo. Las gotas tradicionales pueden irritar y muchas no están diseñadas para nutrir la mácula. Y la cirugía, aunque puede ser necesaria en casos avanzados, <strong>no debería ser el primer momento en que una persona decide proteger su visión</strong>.</p>

<div class="pc-note">La conclusión que cambió mi forma de recomendar: el objetivo no es esperar a que el ojo «falle» para operar. El objetivo es <strong>alimentar y proteger la estructura visual todos los días</strong>, antes de que el daño te empuje a decisiones más invasivas.</div>

<h2 class="pc-h2">Por qué las pastillas, gotas comunes y controles aislados <span class="hl">no alcanzan</span></h2>

<p>Durante años vi pacientes hacer «todo bien» según lo tradicional, pero seguir empeorando. El problema no era falta de intención. Era falta de una entrega efectiva al lugar correcto.</p>

<div class="pc-fail">
<div class="pc-fail-row"><span class="x">✕</span><div><b>Pastillas de luteína</b><span>Pasan por digestión, pierden potencia y tardan demasiado en llegar al ojo. Muchos pacientes las toman meses sin notar cambios reales.</span></div></div>
<div class="pc-fail-row"><span class="x">✕</span><div><b>Gotas comunes</b><span>Sirven para lubricar o aliviar momentáneamente, pero no siempre entregan activos maculares ni están pensadas para proteger la visión central.</span></div></div>
<div class="pc-fail-row"><span class="x">✕</span><div><b>Cambiar de lentes una y otra vez</b><span>Mejora el enfoque, pero no detiene el deterioro interno del ojo. Es como subirle el volumen a una radio que se está apagando.</span></div></div>
<div class="pc-fail-row"><span class="x">✕</span><div><b>Esperar a la cirugía</b><span>Puede ser necesaria en casos avanzados, pero esperar a ese punto significa aceptar años de pérdida progresiva antes de actuar.</span></div></div>
</div>

<div class="pc-note">Ahí está la pieza que faltaba: una forma simple de entregar luteína y antioxidantes <strong>directamente por el párpado</strong>, sin digestión, sin tocar el ojo y sin rutinas imposibles.</div>

<h2 class="pc-h2">Lo que empecé a recomendar: <span class="hl">Marca4™</span></h2>

<img class="pc-real" src="{04_producto}" alt="Frasco de Marca4, spray de luteína para los párpados">

<p>Marca4™ es un spray de luteína de caléndula y vitamina E diseñado para aplicarse sobre los <strong>párpados cerrados</strong>. No es una pastilla. No es una gota que cae dentro del ojo. No exige tocar la córnea ni aguantar ardor. Se aplica en segundos y permite que los activos se absorban a través del párpado, donde el ojo puede aprovecharlos sin pasar por la digestión.</p>

<p>La luteína es conocida como el «pigmento protector» de la mácula. Su función es actuar como un filtro interno frente a la luz azul, el estrés oxidativo y el desgaste progresivo que afecta la visión con la edad. La vitamina E refuerza ese efecto como antioxidante, ayudando a proteger las células oculares frente al daño acumulado de pantallas, luz UV y envejecimiento visual.</p>

<div class="pc-steps">
<div class="pc-step"><div class="num">1</div><div><b>Entrega directa por el párpado</b><span>Evita el paso por el sistema digestivo y reduce la pérdida de potencia de las cápsulas tradicionales.</span></div></div>
<div class="pc-step"><div class="num">2</div><div><b>Protección de la mácula</b><span>La luteína de caléndula ayuda a reforzar la zona responsable de la nitidez, la lectura, los detalles y la visión central.</span></div></div>
<div class="pc-step"><div class="num">3</div><div><b>Escudo antioxidante</b><span>La vitamina E ayuda a neutralizar radicales libres asociados a la luz UV, las pantallas y el envejecimiento ocular.</span></div></div>
</div>

<p>Por eso lo considero una de las herramientas más inteligentes para quienes sienten que su visión está empeorando y no quieren esperar pasivamente a que alguien les diga: <strong>«ya no queda más opción que operar»</strong>.</p>

{{CTA}}

<h2 class="pc-h2">Cómo se usa: 2 segundos al día, sin tocar el ojo</h2>

<p>La rutina fue una de las razones por las que cambió mi opinión. Los tratamientos que nadie puede sostener no sirven en la vida real. Marca4™ se integra a la mañana como lavarse la cara o tomar agua.</p>

<table class="pc-dose"><tbody>
<tr><th>Paso</th><th>Aplicación diaria recomendada</th></tr>
<tr><td>1</td><td>Cierra los párpados completamente</td></tr>
<tr><td>2</td><td>Rocía 2 veces desde unos 10 cm de distancia sobre cada párpado cerrado</td></tr>
<tr><td>3</td><td>Parpadea 5 veces para favorecer la absorción</td></tr>
<tr><td>4</td><td>Úsalo cada mañana con constancia para mejores resultados</td></tr>
</tbody></table>

<img class="pc-real" src="{05_como_se_usa}" alt="Persona aplicando Marca4 sobre los párpados cerrados">

<h2 class="pc-h2">Qué puede cambiar en las primeras semanas</h2>

<p>No lo planteo como magia. Lo planteo como lo que siempre debió ser la salud visual: <strong>protección diaria, directa y constante</strong>. Con uso diario, los usuarios suelen reportar cambios progresivos en claridad, confort y confianza visual.</p>

<div class="pc-time">
<div class="row"><span class="w">Semana 1–2</span><span class="t">Menos sensación de cansancio visual y menor incomodidad frente a pantallas o luz intensa.</span></div>
<div class="row"><span class="w">Semana 3–4</span><span class="t">Mayor nitidez, menos sensación de neblina y más seguridad al leer o mirar detalles.</span></div>
<div class="row"><span class="w">Semana 6–8</span><span class="t">Mejor claridad visual sostenida y más confianza para tareas como leer, manejar o usar el celular.</span></div>
<div class="row"><span class="w">3–6 meses</span><span class="t">Protección antioxidante constante para apoyar la mácula frente al deterioro progresivo.</span></div>
</div>

<img class="pc-real" src="{06_antes_despues}" alt="Contraste de dos ojos: antes apagado y después luminoso y nítido">

<div class="pc-stats">
<div class="pc-stat"><div class="big">99%</div><div class="lbl">Reporta visión más nítida y clara</div></div>
<div class="pc-stat"><div class="big">4,8★</div><div class="lbl">+10.000 opiniones</div></div>
<div class="pc-stat"><div class="big">90 días</div><div class="lbl">De garantía, sin preguntas</div></div>
</div>

{{CTA}}

<h2 class="pc-h2">Los 2 ingredientes clave detrás de cada spray</h2>

<img class="pc-real" src="{07_calendula_macro}" alt="Macro de flores de caléndula, fuente de luteína">

<div class="pc-ingr">
<div class="it"><img src="{08_mini_luteina}" alt="Luteína de caléndula"><b>Luteína de caléndula</b><span>El activo principal de Marca4: ayuda a reforzar la mácula, proteger la visión central y apoyar la nitidez frente al desgaste visual progresivo.</span></div>
<div class="it"><img src="{15_mini_vitamina_e_sin_capsula}" alt="Vitamina E: almendras, semillas y aceite"><b>Vitamina E</b><span>Antioxidante que ayuda a proteger las células del ojo frente a los radicales libres asociados a la luz UV, las pantallas y el envejecimiento visual.</span></div>
</div>

<h2 class="pc-h2">Lo que cuesta esperar… vs. actuar antes de que la cirugía sea la conversación</h2>

<p>Esta es la conversación que muchos pacientes tienen demasiado tarde. No se trata de negar la cirugía cuando es necesaria. Se trata de no llegar a ella por haber ignorado años de señales.</p>

<div class="pc-compare">
<div class="pc-col bad">
<h5>🏥 Llegar tarde al especialista</h5>
<div class="amt">Cirugía / inyecciones / miedo</div>
<ul>
<li>Más dependencia de terceros</li>
<li>Menos seguridad para manejar o leer</li>
<li>Tratamientos más invasivos</li>
<li>Costos y controles repetidos</li>
<li>Daño visual que pudo atenderse antes</li>
</ul>
</div>
<div class="pc-col good">
<h5>👁️ Protección diaria en casa</h5>
<div class="amt">desde $24.990</div>
<ul>
<li>Aplicación en 2 segundos</li>
<li>Sin digestión ni pérdida de potencia</li>
<li>Luteína de caléndula + vitamina E</li>
<li>Apoya mácula, nitidez y confort visual</li>
<li>Garantía de 90 días</li>
</ul>
</div>
</div>

<h2 class="pc-h2">Preguntas frecuentes</h2>

<div class="pc-faq">
<details><summary>¿Puede ayudar si me hablaron de cataratas o degeneración macular?</summary><div class="a">Marca4™ está pensado para apoyar la protección de la mácula, la claridad visual y el confort ocular diario. Muchas personas lo usan cuando sienten que su visión empeora, cuando las pastillas no les dieron resultado o cuando quieren actuar antes de que el deterioro avance. Si ya tienes diagnóstico activo o cirugía indicada, úsalo como apoyo y consulta siempre a tu especialista.</div></details>
<details><summary>¿Por qué no tomar luteína en pastillas?</summary><div class="a">Las pastillas pasan por la digestión antes de llegar al ojo, y ahí pueden perder gran parte de su potencia. Marca4™ se aplica sobre los párpados cerrados para una entrega más directa, sin tocar el ojo y sin esperar a que el sistema digestivo haga el trabajo.</div></details>
<details><summary>¿En cuánto tiempo se notan los cambios?</summary><div class="a">Muchos usuarios reportan menos cansancio visual y más confort en las primeras semanas. La nitidez y la claridad suelen percibirse con mayor fuerza entre las semanas 4 y 8 de uso constante. La protección más importante se construye con uso diario.</div></details>
<details><summary>¿Se aplica dentro del ojo?</summary><div class="a">No. Se aplica sobre los párpados completamente cerrados, desde unos 10 cm de distancia. Luego se parpadea varias veces para favorecer la absorción. No necesitas tocar el ojo.</div></details>
<details><summary>¿Sirve si uso lentes de contacto?</summary><div class="a">Sí, está formulado para ser compatible con lentes de contacto. Aun así, si estás bajo tratamiento ocular específico, tienes una cirugía programada o usas medicación oftálmica, lo recomendable es consultar con tu especialista.</div></details>
<details><summary>¿Llega a todo Chile?</summary><div class="a">Sí. El envío es gratis a todo Chile y el pedido se despacha en 24 a 48 horas hábiles. Recibes el seguimiento por correo apenas sale de bodega.</div></details>
</div>

{{CTA}}

<h2 class="pc-h2">Historias de personas que decidieron no esperar más</h2>

<div class="pc-reviews">

<div class="pc-review">
<img class="pc-rev-img" src="{11_review_margarita}" alt="Jorge M. con Marca4 en su patio">
<div class="pc-rev-top"><div class="pc-rev-av">JM</div><div>
<div class="pc-rev-name">Jorge M., Maipú <span class="vf">✓ Compra verificada</span></div>
<div class="pc-stars">★★★★★</div></div></div>
<div class="rv-title">«Dejé de manejar de noche y no se lo dije a nadie»</div>
<p>«Las luces de frente se me abrían en estrellas y empecé a inventar excusas para no salir después de las siete. Probé cápsulas meses y nada. A las tres semanas con Marca4 volví a buscar a mi señora al trabajo de noche. Eso, para mí, lo cambió todo.»</p>
</div>

<div class="pc-review">
<img class="pc-rev-img" src="{12_review_carmen}" alt="Marcela G. con Marca4 antes de salir de casa">
<div class="pc-rev-top"><div class="pc-rev-av">MG</div><div>
<div class="pc-rev-name">Marcela G., Ñuñoa <span class="vf">✓ Compra verificada</span></div>
<div class="pc-stars">★★★★★</div></div></div>
<div class="rv-title">«Sentía que mi vista se estaba apagando»</div>
<p>«Cada vez necesitaba más luz para leer y en el supermercado no distinguía los precios. Había probado gotas y no cambiaba nada. Con Marca4 empecé a notar más claridad en pocas semanas. Lo más fuerte fue volver a hacer las compras sola sin sentir que todo estaba borroso.»</p>
</div>

<div class="pc-review">
<img class="pc-rev-img" src="{13_review_pilar}" alt="Rodrigo A. con Marca4 en su casa">
<div class="pc-rev-top"><div class="pc-rev-av">RA</div><div>
<div class="pc-rev-name">Rodrigo A., Valdivia <span class="vf">✓ Compra verificada</span></div>
<div class="pc-stars">★★★★★</div></div></div>
<div class="rv-title">«Mi oftalmólogo me hablaba de controlar la progresión»</div>
<p>«En cada control salía con más preocupación: la graduación cambiaba y las luces me molestaban más. Empecé con Marca4 por la luteína de caléndula y la aplicación directa. Después de 90 días, por primera vez sentí que no iba cuesta abajo.»</p>
</div>

</div>

<div class="pc-offer" id="pc-oferta">
<span class="badge">DISPONIBLE CON ENVÍO GRATIS A TODO CHILE</span>
<img class="pc-real" src="{10_oferta_frasco}" alt="Marca4 con flores de caléndula, fuente de luteína">
<h3 class="pc-offer-title">Marca4™ — Spray de luteína con absorción directa por el párpado</h3>
<div class="pc-offer-rev"><span class="pc-stars">★★★★★</span> 4,8 · +10.000 opiniones</div>
<div class="pc-price"><span class="now">$24.990</span> <span class="save">Envío gratis · Garantía 90 días</span></div>
<ul class="pc-benefits">
<li>Luteína de caléndula + vitamina E para proteger la mácula</li>
<li>Absorción directa por el párpado, sin digestión y sin pérdida de potencia</li>
<li>Ayuda con visión borrosa, cansancio visual y deslumbramiento</li>
<li>Aplicación cómoda en 2 segundos, sin tocar el ojo</li>
<li>Sin conservantes artificiales, sin parabenos y sin transgénicos</li>
<li>Envío gratis a todo Chile · Garantía real de 90 días</li>
</ul>
<div class="pc-cta-wrap" id="pcFinal">
<a class="pc-cta" href="{PDP}">Revisar disponibilidad ›</a>
<span class="pc-cta-sub">Últimas unidades con precio promocional — sujeto a disponibilidad.</span>
</div>
<div class="pc-trust">
<span>🔒 Pago seguro</span> <span>🚚 Envío gratis a todo Chile</span> <span>↩ Garantía 90 días</span> <span>⭐ +10.000 clientes</span>
</div>
</div>

<p class="pc-disc">Contenido informativo y de opinión profesional. Marca4™ es un producto de apoyo para el cuidado visual diario y no sustituye el diagnóstico, seguimiento ni tratamiento indicado por un oftalmólogo. Los resultados pueden variar según cada persona. Ante pérdida visual repentina, dolor ocular, diagnóstico activo, cirugía programada o tratamiento médico en curso, consulta a tu especialista.</p>

<div style="height:78px"></div>
</div>
</div>

<div class="pc-sticky" id="pcSticky">
<div class="pc-sticky-in">
<a class="pc-sticky-btn" href="{PDP}">Revisar disponibilidad ›</a>
</div>
</div>
<script>
/* Cuando aparece y cuando se aparta.
   · NO sale desde el pixel 0: una barra encima del titular tapa el gancho antes de que
     el lector sepa de que va. Sale pasada una pantalla y media.
   · Y se ESCONDE cuando la oferta final entra en pantalla, porque si no quedan dos
     botones identicos apilados y el de abajo tapa la letra de la garantia.
   IntersectionObserver con rootMargin negativo por abajo para que el relevo ocurra
   cuando la oferta esta de verdad a la vista, no cuando asoma un pixel. */
(function(){
  var b=document.getElementById('pcSticky'), fin=document.getElementById('pcFinal');
  if(!b) return;
  /* LO PRIMERO: colgarla del BODY.
     Medido en vivo: dentro del contenedor del tema, position:fixed NO fija — el rect
     bajaba de 14872 a 816 con el scroll, o sea que la barra viajaba con la pagina.
     La causa es que alguna seccion del tema lleva `transform` (las animaciones de
     scroll-trigger), y un transform en un ANCESTRO convierte el fixed en relativo a ese
     ancestro. El computed style sigue diciendo «fixed», asi que a ojo no se nota.
     Reparentar al body deja un solo ancestro y el fixed vuelve a ser del viewport. */
  if(b.parentNode !== document.body){ document.body.appendChild(b); }
  var finVisible=false;
  function pinta(){
    b.classList.toggle('on', window.scrollY > window.innerHeight*1.5 && !finVisible);
  }
  if(fin && 'IntersectionObserver' in window){
    new IntersectionObserver(function(e){
      finVisible = e[0].isIntersecting; pinta();
    }, {rootMargin:'0px 0px -120px 0px'}).observe(fin);
  }
  window.addEventListener('scroll', pinta, {passive:true});
  window.addEventListener('resize', pinta, {passive:true});
  pinta();
})();
</script>
"""
    for k, v in u.items():
        doc = doc.replace('{%s}' % k, v)
    doc = doc.replace('{PDP}', PDP).replace(B, cta)
    return doc


def main():
    shop, tok = token()
    u = json.load(io.open(os.path.join(RAIZ, 'advertorial', '_urls.json'), encoding='utf-8'))
    cuerpo = html(u)

    faltan = [x for x in ('{0', '{1', '{{') if x in cuerpo]
    if faltan:
        raise SystemExit('quedaron marcadores sin sustituir: %s' % faltan)
    for viejo in ('alegrestienda', '$499', '$999', '30 días', 'gafas', 'móvil', 'conducir',
                  'conservadores', '008f98', '27.990', '55.980', 'OFERTA 1+1'):
        if viejo in cuerpo:
            raise SystemExit('quedo «%s» en el advertorial' % viejo)

    io.open(os.path.join(RAIZ, 'advertorial', 'adv_cl.html'), 'w',
            encoding='utf-8').write(cuerpo)

    r = rest(shop, tok, 'pages.json?handle=%s' % HANDLE)
    ex = (r.get('pages') or [None])[0]
    datos = {'page': {'title': TITULO, 'handle': HANDLE, 'body_html': cuerpo,
                      'published': True}}
    if ex:
        rr = rest(shop, tok, 'pages/%s.json' % ex['id'], datos, 'PUT')
        print('  actualizada la página existente (id %s)' % ex['id'])
    else:
        rr = rest(shop, tok, 'pages.json', datos, 'POST')
        print('  página creada (id %s)' % rr['page']['id'])
    print('  %d caracteres · https://ejemplo.com'
          % (len(cuerpo), HANDLE))


if __name__ == '__main__':
    main()

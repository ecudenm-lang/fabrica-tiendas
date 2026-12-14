# -*- coding: utf-8 -*-
"""Arma el KIT de la Growth Guide para otra tienda (pedido del usuario 20-oct: «tienda Aure»).

Lee el código VIVO de esta Growth Guide (sql/, edge/vt-sync, web/index.html), lo deja sin nada de Marca2
(prefijo vt_ → gg_, productos/cuenta/dominio/clave → marcadores __X__ que llena arma.py desde config.json)
y escribe el paquete en _kit\\growth-guide\\ + un zip en Descargas. Se niega a terminar si queda un resto
de Marca2, un id nuestro o una clave.

python scripts\\_arma_kit.py
"""
import io, os, re, shutil, sys, zipfile

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r'D:\CarpetaAnterior\growth-marca2'
KIT = os.path.join(BASE, '_kit', 'growth-guide')
ZIP = os.path.join(os.path.expanduser('~'), 'Downloads', 'Growth_Guide_kit_Aure.zip')
PL = os.path.join(KIT, 'plantillas')


def lee(rel):
    return io.open(os.path.join(BASE, rel), encoding='utf-8').read()


def escribe(rel, txt):
    p = os.path.join(KIT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    io.open(p, 'w', encoding='utf-8', newline='\n').write(txt)


def cambia(s, viejo, nuevo, n=1, regex=False):
    """Reemplazo con aserción: si el texto viejo no aparece las veces esperadas, se detiene."""
    if regex:
        hall = len(re.findall(viejo, s, flags=re.S))
        if hall != n and n != -1:
            raise SystemExit('esperaba %d de /%s/ y hay %d' % (n, viejo[:70], hall))
        return re.sub(viejo, lambda m: nuevo, s, flags=re.S)
    hall = s.count(viejo)
    if hall != n and n != -1:
        raise SystemExit('esperaba %d de «%s» y hay %d' % (n, viejo[:70], hall))
    return s.replace(viejo, nuevo)


def prefijo(s):
    s = re.sub(r'(?<![A-Za-z0-9])vt_', 'gg_', s)
    return s.replace('vt-sync', 'gg-sync')


if os.path.isdir(KIT):
    shutil.rmtree(KIT)

# ───────────────────────── SQL ─────────────────────────
TABLA_PRODUCTOS = '''
-- Productos de la tienda (los llena 04-config.sql desde config.json). La sync y gg_norm_prod
-- asignan cada campaña a un producto con «patron» (expresión regular sobre el NOMBRE de la campaña,
-- sin distinguir mayúsculas); lo que no calza con ninguno va al producto «principal».
create table if not exists public.gg_productos (
  k text primary key,
  label text not null,
  patron text,
  principal boolean not null default false,
  orden int not null default 1
);
'''
NORM_PROD = '''create or replace function public.gg_norm_prod(v text)
returns text language sql stable as $$
  -- clave de producto a partir de una clave o de un nombre de campaña (tabla gg_productos)
  select case when v is null then '(sin mapear)' else coalesce(
    (select k from public.gg_productos where k = v limit 1),
    (select k from public.gg_productos where patron is not null and patron <> '' and v ~* patron order by orden limit 1),
    (select k from public.gg_productos where principal order by orden limit 1),
    v) end;
$$;'''

sql = {}
for f in sorted(os.listdir(os.path.join(BASE, 'sql'))):
    if f.endswith('.sql'):
        sql[f] = lee('sql/' + f)

s = sql['01-schema.sql']
s = cambia(s, s.split('\n', 1)[0], '-- Growth Guide · 01 esquema (tablas). Correr en un proyecto de Supabase NUEVO y vacío.')
for ix in ('ix_ad_perf_account', 'ix_campaign_daily_account', 'ix_creative_registry_account', 'ux_batches_cuenta_prod_numero'):
    s = cambia(s, 'INDEX %s ON' % ix, 'INDEX %s_gg_%s ON' % (ix[:2], ix[3:]))  # todo índice con gg_ (no choca con nada del proyecto)
sql['01-schema.sql'] = prefijo(s) + TABLA_PRODUCTOS

s = sql['02-vistas.sql']
s = cambia(s, '-- Growth Guide Marca2 Chile · 02 funciones y vistas', '-- Growth Guide · 02 funciones y vistas')
s = cambia(s, r"create or replace function public\.vt_norm_prod\(v text\).*?\n\$\$;", NORM_PROD, regex=True)
s = cambia(s, '-- en vez de inventado (Marca3 devolvía 1.42 por defecto).', '-- en vez de inventado.')
sql['02-vistas.sql'] = prefijo(s)

s = sql['03-permisos.sql']
s = cambia(s, '-- Growth Guide Marca2 Chile · 03 permisos.', '-- Growth Guide · 03 permisos.')
s = cambia(s, '-- políticas (las de Marca3, más lectura en las dos tablas que allá no tenían RLS)', '-- políticas')
s = prefijo(s) + '''
-- productos: el navegador los lee, no los escribe
alter table public.gg_productos enable row level security;
drop policy if exists "lectura" on public.gg_productos;
create policy "lectura" on public.gg_productos as permissive for select to anon, authenticated using (true);
grant select on public.gg_productos to anon, authenticated;
'''
sql['03-permisos.sql'] = s

URL_EDGE = 'https://__SUPA_REF__.supabase.co/functions/v1/gg-sync'
s = sql['05-sincronizar.sql']
s = cambia(s, 'https://PROYECTO.supabase.co/functions/v1/vt-sync', URL_EDGE)
sql['05-sincronizar.sql'] = prefijo(s)

s = sql['06-batches-auto.sql']
s = cambia(s, r"-- Las fichas de batch.*?siempre venía\.\)\n", "-- Las fichas de batch que crea gg-sync desde el nombre del adset no saben si el batch es marksman o\n-- sniper: quedan en 'sin_definir' hasta que el equipo lo marque.\n", regex=True)
sql['06-batches-auto.sql'] = prefijo(s)

s = sql['07-cron.sql']
s = cambia(s, '-- vt-sync cada hora al minuto 13: re-lee los últimos 4 días de ADC12 (Meta ajusta atribución).',
           '-- gg-sync cada hora al minuto 13: re-lee los últimos 4 días (Meta ajusta la atribución).')
s = cambia(s, 'https://PROYECTO.supabase.co/functions/v1/vt-sync', URL_EDGE)
sql['07-cron.sql'] = prefijo(s)

sql['08-roas-cero.sql'] = prefijo(sql['08-roas-cero.sql'])
sql['09-etiqueta-manual.sql'] = prefijo(sql['09-etiqueta-manual.sql'])

s = sql['10-inicio-fresco.sql']
cab = s.split('\n\n', 1)
s = ('-- INICIO DEL REGISTRO VISIBLE: lo creado antes de la fecha «inicio_fresco» (gg_status, la pone\n'
     '-- 04-config.sql = fecha_inicio de config.json) queda ARCHIVADO: no se borra, se ve con «🗄 Histórico».\n'
     '-- Repetible.\n\n' + cab[1])
s = cambia(s, "insert into vt_status(key, value) values ('inicio_fresco', '2026-10-01T00:00:00-03:00')",
           "insert into vt_status(key, value) values ('inicio_fresco', '__INICIO_FRESCO__')")
sql['10-inicio-fresco.sql'] = prefijo(s)

for f, txt in sql.items():
    escribe('plantillas/sql/' + f, txt)

# ───────────────────────── EDGE ─────────────────────────
e = lee('edge/vt-sync/index.ts')
cab_vieja = e.split('import { createClient }', 1)[0]
e = cambia(e, cab_vieja, '''// gg-sync — Meta Graph API -> Supabase (Growth Guide).
//   · Cuentas: tabla gg_cuentas (activa = true). Productos: tabla gg_productos (patrón sobre el nombre
//     de la campaña; lo que no calza va al producto principal).
//   · Las filas cuya campaña calza con gg_status.excluir_campanas NO entran, y nada anterior a reset_date.
//   · Nivel de conciencia y batch salen del NOMBRE DEL ADSET («22/09 - Batch#206 - Problem Aware | …»).
//     El batch crea su ficha mínima en gg_batches (una por número); lo escrito a mano no se pisa.
//   · Previews/estado solo de anuncios con gasto en los últimos 7 días.
//   · Demografía: ventana de 30 días, UNA vez al día (o con body.demo), no en cada pasada.
// Histórico largo: herramientas/backfill.py (llama a esta misma función por semanas).
''')
e = cambia(e, 'const FALLBACK_ACCOUNTS = ["1234567890123456"];', 'const FALLBACK_ACCOUNTS: string[] = [];')
e = cambia(e, '''function prodDe(campaignName: string): string {
  return /clorof/i.test(campaignName || "") ? "Clorofila" : "Linfatico";
}''', '''// productos de gg_productos (se cargan al empezar cada pasada)
let PRODS: { k: string; re: RegExp | null }[] = [];
let PRINCIPAL = "Principal";
function prodDe(campaignName: string): string {
  for (const p of PRODS) if (p.re && p.re.test(campaignName || "")) return p.k;
  return PRINCIPAL;
}''')
e = cambia(e, '''  const TOKEN = tok.value;
''', '''  const TOKEN = tok.value;

  try {
    const { data: pr } = await sb.from("vt_productos").select("k,patron,principal,orden").order("orden");
    PRODS = (pr || []).map((p: any) => ({ k: p.k, re: p.patron ? new RegExp(p.patron, "i") : null }));
    const pp = (pr || []).find((p: any) => p.principal) || (pr || [])[0];
    if (pp) PRINCIPAL = pp.k;
  } catch (_) {}
''')
e = cambia(e, '// demografía una vez al día (09 UTC = 06 Chile) o a pedido', '// demografía una vez al día (09 UTC) o a pedido')
e = cambia(e, '          // gasto fuera y sale inflado (4,29 en vez de 3,73 en ADC12, 30 días al 28-sep)\n', '          // gasto fuera y sale inflado\n')
escribe('plantillas/edge/gg-sync/index.ts', prefijo(e))

# ───────────────────────── DASHBOARD ─────────────────────────
h = lee('web/index.html')
h = cambia(h, '<title>Growth Guide · Marca2 Chile</title>', '<title>Growth Guide · __MARCA__</title>')
h = cambia(h, 'Growth Guide · Marca2 Chile</div>', 'Growth Guide · __MARCA__</div>')
h = cambia(h, 'Growth Guide&nbsp;<b>Marca2 Chile</b>', 'Growth Guide&nbsp;<b>__MARCA__</b>')
h = cambia(h, r'var PW="[^"]*"; /\*[^*]*\*/', 'var PW="__CLAVE_WEB__"; /* clave de entrada. OJO: es JavaScript y NO protege nada: lo que protege los datos son las políticas RLS de la base */', regex=True)
h = cambia(h, r'data:image/png;base64,[A-Za-z0-9+/=]+', '__LOGO_URI__', n=2, regex=True)
h = cambia(h, 'background:#12382C;display:flex', 'background:__COLOR__;display:flex')
h = cambia(h, 'marca2_gate', 'gg_gate', n=2)
h = cambia(h, 'marca2_meta', 'gg_meta', n=2)
h = cambia(h, 'marca2theme', 'ggtheme', n=2)
h = cambia(h, '("https://ejemplo.com"+d)', '("__DOMINIO__"+d)')
h = cambia(h, '/pages/adv-marca2-x', '/pages/advertorial-x')
h = cambia(h, r'⚠️ Marca2 Chile: margen POR CONFIRMAR.*?</p>', '⚠️ Mientras no cargues el costo del producto en la ficha KPI, el profit usa un breakeven provisorio y no decide nada. Doble click en margen/objetivo para editar.</p>', regex=True)
h = cambia(h, r'var SB_URL="[^"]*";', 'var SB_URL="https://__SUPA_REF__.supabase.co";', regex=True)
h = cambia(h, r'var SB_KEY="[^"]*";', 'var SB_KEY="__ANON_KEY__";', regex=True)
h = cambia(h, r'/\* Productos de Marca2 Chile\..*?\{"k":"Clorofila","l":"Clorofila","bep":null,"m":\["clorofila"\]\}\];',
           '/* Productos: salen de config.json (arma.py). Espejo de gg_productos y gg_kpi_config.\n   bep: null = margen por confirmar; el BEP real se lee de gg_kpi_config.breakeven_roas. */\nvar PRODCFG=__PRODCFG__;', regex=True)
h = cambia(h, '/* default del template white-label, NO es de Marca2: se reemplaza al cargar el margen en vt_kpi_config */',
           '/* provisorio: se reemplaza al cargar el margen en gg_kpi_config */')
h = cambia(h, r'/\* Una sola cuenta: ADC12.*?\*/\nvar CUENTAS=\[[^\n]*\];',
           '/* Una sola cuenta (espejo de gg_cuentas). */\nvar CUENTAS=[{k:"__CUENTA__",l:"__MARCA__",viva:true},{k:"all",l:"🗄 Histórico (archivado)"}];', regex=True)
h = cambia(h, 'var ctaFilter="1234567890123456"', 'var ctaFilter="__CUENTA__"')
h = cambia(h, 'adsmanager/manage/ads?act=1234567890123456&', 'adsmanager/manage/ads?act=__CUENTA__&')
h = cambia(h, '  // los catálogos de research son por PRODUCTO (Linfatico / Clorofila)\n', '  // los catálogos de research son por PRODUCTO\n')
h = cambia(h, 'var ops=[["auto","Sigue la barra"],["Linfatico","💧 Linfático"],["Clorofila","🌿 Clorofila"]];',
           'var ops=[["auto","Sigue la barra"]].concat(PRODCFG.map(function(p){return [p.k,p.l];}));')
h = cambia(h, "/* Cada producto tiene su catálogo de research; lo que no es Clorofila lee el de Linfatico. */\nfunction resProd(prod){ return prod===\"Clorofila\" ? \"Clorofila\" : \"Linfatico\"; }",
           "/* Cada producto tiene su catálogo de research; «Todos» lee el del principal. */\nfunction resProd(prod){ return PRODCFG.some(function(p){return p.k===prod;}) ? prod : \"__PRINCIPAL__\"; }")
h = cambia(h, "/* Research del producto elegido («Todos» lee el de Linfatico, el principal) */\nvar EV_VIVOS=[\"Linfatico\",\"Clorofila\"];\nfunction evResProd(){ return EV.prod===\"Clorofila\" ? \"Clorofila\" : \"Linfatico\"; }",
           "/* Research del producto elegido («Todos» lee el del principal) */\nvar EV_VIVOS=PRODCFG.map(function(p){return p.k;});\nfunction evResProd(){ return resProd(EV.prod); }")
h = cambia(h, '"Linfatico"', '"__PRINCIPAL__"', n=-1)
h = cambia(h, 'Meta diaria de facturación (USD)', 'Meta diaria de facturación (__MONEDA__)')
h = cambia(h, 'falta el costo por frasco en la ficha KPI', 'falta el costo del producto en la ficha KPI')
escribe('plantillas/web/index.html', prefijo(h))
escribe('plantillas/web/vercel.json', lee('web/vercel.json'))

# ───────────────────────── archivos fijos (instrucciones, armador, herramientas) ─────────────────────────
FIJOS = os.path.join(BASE, '_kit_fijos')
for raiz, _, fs in os.walk(FIJOS):
    for f in fs:
        if f.endswith('.pyc'):
            continue
        rel = os.path.relpath(os.path.join(raiz, f), FIJOS)
        escribe(rel, io.open(os.path.join(raiz, f), encoding='utf-8').read())

# ───────────────────────── control ─────────────────────────
PROHIBIDO = ['Marca2', 'marca2', 'MARCA2', 'Linfatico', 'Linfático', 'linfatic', 'Clorofila', 'clorof', 'ADC12',
             '1234567890123456', 'lsdeiygbpyrbsiujkpzq', 'Descuentados', 'Marca3', 'marca3', 'bz_', 'bz-sync',
             'trueprofit', 'Marca22026', 'eyJhbGci', 'sb_publishable', 'sb_secret', 'shpat_', 'EAA', 'frasco',
             'Patagonika', 'Vitacore', 'Femburn', 'vt_', 'vt-sync', 'Usuario', 'Usuario', 'D:\\', 'CarpetaAnterior']
malos = []
for raiz, _, fs in os.walk(KIT):
    for f in fs:
        p = os.path.join(raiz, f)
        t = io.open(p, encoding='utf-8').read()
        for w in PROHIBIDO:
            for m in re.finditer(re.escape(w), t):
                malos.append('%s: «%s» … %s' % (os.path.relpath(p, KIT), w, t[max(0, m.start() - 50):m.end() + 40].replace('\n', ' ')))
if malos:
    print('\n'.join(malos[:60]))
    raise SystemExit('QUEDAN %d restos: no se arma el kit' % len(malos))
print('kit limpio:', sum(len(fs) for _, _, fs in os.walk(KIT)), 'archivos')
if '--zip' in sys.argv:
    with zipfile.ZipFile(ZIP, 'w', zipfile.ZIP_DEFLATED) as z:
        for raiz, _, fs in os.walk(KIT):
            for f in fs:
                p = os.path.join(raiz, f)
                z.write(p, os.path.join('growth-guide', os.path.relpath(p, KIT)))
    print('zip:', ZIP, '%.0f KB' % (os.path.getsize(ZIP) / 1024))

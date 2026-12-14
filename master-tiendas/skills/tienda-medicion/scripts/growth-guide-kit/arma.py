# -*- coding: utf-8 -*-
"""Arma la Growth Guide de TU tienda a partir de plantillas/ + config.json.

    python arma.py            → escribe salida/ (sql, edge, web) listo para instalar

- Lee config.json (copia config.ejemplo.json y llénalo).
- Genera el secreto de la sincronización la primera vez y lo guarda en salida/_secretos.json
  (ese archivo NO se comparte con nadie).
- Se niega a terminar si queda algún marcador __X__ sin llenar.
"""
import base64, io, json, os, re, secrets, shutil, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
RAIZ = os.path.dirname(os.path.abspath(__file__))
PL = os.path.join(RAIZ, 'plantillas')
OUT = os.path.join(RAIZ, 'salida')
SECRETOS = os.path.join(OUT, '_secretos.json')


def fallo(msg):
    raise SystemExit('✗ ' + msg)


ruta_cfg = os.path.join(RAIZ, 'config.json')
if not os.path.exists(ruta_cfg):
    fallo('falta config.json: copia config.ejemplo.json como config.json y llénalo')
C = json.load(io.open(ruta_cfg, encoding='utf-8'))

# ── validación ──
for k in ('marca', 'dominio', 'moneda', 'zona', 'cuenta_meta', 'fecha_inicio', 'productos', 'supabase', 'clave_web'):
    if k not in C:
        fallo('config.json: falta «%s»' % k)
cuenta = str(C['cuenta_meta']).replace('act_', '').strip()
if not cuenta.isdigit():
    fallo('cuenta_meta tiene que ser el número de la cuenta publicitaria (sin «act_»)')
if not re.match(r'^\d{4}-\d{2}-\d{2}$', C['fecha_inicio']):
    fallo('fecha_inicio va como AAAA-MM-DD')
ref = C['supabase'].get('ref', '').strip()
anon = C['supabase'].get('anon_key', '').strip()
if not re.match(r'^[a-z0-9]{20}$', ref):
    fallo('supabase.ref = el id de 20 letras del proyecto (está en la URL https://<ref>.supabase.co)')
if not anon or anon.startswith('PEGA'):
    fallo('supabase.anon_key = la clave pública «anon» (o «publishable») del proyecto')
prods = C['productos']
if not prods:
    fallo('productos: al menos uno')
for p in prods:
    if not re.match(r'^[A-Za-z0-9_-]{1,40}$', p.get('k', '')):
        fallo('cada producto necesita «k»: una clave corta sin espacios ni tildes (ej. «Serum»)')
    if p.get('patron'):
        re.compile(p['patron'])
if sum(1 for p in prods if p.get('principal')) != 1:
    prods[0]['principal'] = True
    for p in prods[1:]:
        p['principal'] = False
principal = next(p for p in prods if p.get('principal'))['k']
if C['clave_web'] in ('', 'CAMBIA-ESTA-CLAVE'):
    fallo('pon una clave_web propia (la que se escribe para entrar al dashboard)')

# ── secretos ──
os.makedirs(OUT, exist_ok=True)
S = json.load(io.open(SECRETOS, encoding='utf-8')) if os.path.exists(SECRETOS) else {}
S.setdefault('sync_secret', secrets.token_urlsafe(32))
io.open(SECRETOS, 'w', encoding='utf-8').write(json.dumps(S, ensure_ascii=False, indent=1))


def q(v):  # literal SQL
    if v is None:
        return 'null'
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, (int, float)):
        return repr(v)
    return "'" + str(v).replace("'", "''") + "'"


# ── logo ──
logo = C.get('logo_png') or ''
if logo and os.path.exists(os.path.join(RAIZ, logo)):
    ext = os.path.splitext(logo)[1].lower().lstrip('.') or 'png'
    mime = 'image/svg+xml' if ext == 'svg' else 'image/' + ('jpeg' if ext in ('jpg', 'jpeg') else ext)
    LOGO = 'data:%s;base64,%s' % (mime, base64.b64encode(io.open(os.path.join(RAIZ, logo), 'rb').read()).decode())
else:  # la inicial de la marca en blanco
    svg = ('<svg xmlns="https://www.w3.org/2000/svg" viewBox="0 0 64 64"><text x="32" y="46" font-family="Arial,Helvetica,sans-serif" '
           'font-size="44" font-weight="700" fill="#ffffff" text-anchor="middle">%s</text></svg>' % (C['marca'].strip()[:1].upper() or 'G'))
    LOGO = 'data:image/svg+xml;base64,' + base64.b64encode(svg.encode()).decode()

PRODCFG = [{'k': p['k'], 'l': p.get('label') or p['k'], 'bep': (round(1 / p['margen_bruto'], 2) if p.get('margen_bruto') else None),
            'm': [w.strip().lower() for w in (p.get('patron') or p['k']).split('|') if w.strip()]} for p in prods]

MARCAS = {
    '__MARCA__': C['marca'].strip(),
    '__DOMINIO__': C['dominio'].strip().rstrip('/'),
    '__MONEDA__': C['moneda'].strip(),
    '__CUENTA__': cuenta,
    '__SUPA_REF__': ref,
    '__ANON_KEY__': anon,
    '__CLAVE_WEB__': C['clave_web'],
    '__COLOR__': C.get('color') or '#111827',
    '__LOGO_URI__': LOGO,
    '__PRODCFG__': json.dumps(PRODCFG, ensure_ascii=False),
    '__PRINCIPAL__': principal,
    '__INICIO_FRESCO__': C['fecha_inicio'] + 'T00:00:00',
}

# ── plantillas → salida ──
for sub in ('sql', 'edge', 'web'):
    if os.path.isdir(os.path.join(OUT, sub)):
        shutil.rmtree(os.path.join(OUT, sub))
for raiz, _, fs in os.walk(PL):
    for f in fs:
        src = os.path.join(raiz, f)
        dst = os.path.join(OUT, os.path.relpath(src, PL))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        t = io.open(src, encoding='utf-8').read()
        for k, v in MARCAS.items():
            t = t.replace(k, v)
        io.open(dst, 'w', encoding='utf-8', newline='\n').write(t)

# ── 04-config.sql: la configuración de la tienda ──
EV = {'tramo_ad_spend': '0-100k', 'umbral_spend_winner_pct': 0.65, 'crecimiento_breakthrough_pct': 0.20,
      'dias_ramp': 3, 'dias_etiqueta': 7, 'gasto_minimo_significativo_pct': 0.10, 'kill_d3_multiplo': 3}
EV.update(C.get('evolve') or {})
NOTAS = {
    'tramo_ad_spend': 'Evolve 1.7: por AD SPEND de la cuenta completa al mes (no facturación). Solo válido en CBO.',
    'umbral_spend_winner_pct': 'Evolve 1.7: % del gasto de la campaña que se lleva el anuncio en la semana 1 para ser spend winner. Tramo $0-100k: 60-70%; cerca del techo del tramo, el extremo bajo. Tramo 100-250k: piso 30%.',
    'crecimiento_breakthrough_pct': 'La campaña creció al menos esto semana a semana ⇒ condición de presupuesto del breakthrough.',
    'dias_ramp': 'Antes de este día no se decide nada.',
    'dias_etiqueta': 'La etiqueta se pone a los N días. Re-etiqueta en semanas 2 y 3.',
    'gasto_minimo_significativo_pct': 'Menos de este % del gasto de la campaña = sin data confiable.',
    'kill_d3_multiplo': 'Día 3: gasto ≥ N × CPA objetivo sin compras ⇒ apagar.',
}
L = ['-- Growth Guide · 04 configuración de %s (generado por arma.py desde config.json). Repetible.' % C['marca'], '']
L.append('insert into gg_cuentas(account_id, nombre, moneda, zona, negocio, activa, es_default, nota) values (%s, %s, %s, %s, %s, true, true, %s)\n'
         '  on conflict (account_id) do update set nombre = excluded.nombre, moneda = excluded.moneda, zona = excluded.zona, negocio = excluded.negocio, activa = true, es_default = true, updated_at = now();'
         % (q(cuenta), q(C.get('nombre_cuenta') or C['marca']), q(C['moneda']), q(C['zona']), q(C['marca']), q(C['dominio'])))
L.append('update gg_cuentas set es_default = false where account_id <> %s;' % q(cuenta))
L.append('delete from gg_productos where k not in (%s);' % ', '.join(q(p['k']) for p in prods))
for i, p in enumerate(prods, 1):
    L.append('insert into gg_productos(k, label, patron, principal, orden) values (%s, %s, %s, %s, %d)\n'
             '  on conflict (k) do update set label = excluded.label, patron = excluded.patron, principal = excluded.principal, orden = excluded.orden;'
             % (q(p['k']), q(p.get('label') or p['k']), q(p.get('patron') or None), q(bool(p.get('principal'))), i))
    L.append('insert into gg_kpi_config(producto, label, margen_bruto, roas_objetivo, moneda, notas) values (%s, %s, %s, %s, %s, %s)\n'
             '  on conflict (producto) do update set label = excluded.label, margen_bruto = coalesce(excluded.margen_bruto, gg_kpi_config.margen_bruto), roas_objetivo = excluded.roas_objetivo, moneda = excluded.moneda, updated_at = now();'
             % (q(p['k']), q(p.get('label') or p['k']), q(p.get('margen_bruto')), q(p.get('roas_objetivo') or 2.0), q(C['moneda']),
                q(None if p.get('margen_bruto') else 'Falta el margen bruto: sin él no hay breakeven ni profit (las 4 etiquetas no lo necesitan).')))
for k, v in EV.items():
    L.append('insert into gg_account_config(key, value, nota) values (%s, %s, %s) on conflict (key) do update set value = excluded.value, nota = excluded.nota, updated_at = now();'
             % (q(k), q(str(v)), q(NOTAS.get(k, ''))))
for k, v in [('reset_date', C['fecha_inicio']), ('excluir_campanas', C.get('excluir_campanas') or ''),
             ('inicio_fresco', C['fecha_inicio'] + 'T00:00:00'), ('token_vence', C.get('token_vence') or '')]:
    L.append('insert into gg_status(key, value) values (%s, %s) on conflict (key) do update set value = excluded.value, updated_at = now();' % (q(k), q(v)))
L.append("insert into gg_secrets(key, value) values ('sync_secret', %s) on conflict (key) do update set value = excluded.value, updated_at = now();" % q(S['sync_secret']))
io.open(os.path.join(OUT, 'sql', '04-config.sql'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')

# ── control ──
quedan = []
for raiz, _, fs in os.walk(OUT):
    for f in fs:
        if f == '_secretos.json':
            continue
        t = io.open(os.path.join(raiz, f), encoding='utf-8').read()
        for m in set(re.findall(r'__[A-Z][A-Z_]*[A-Z]__', t)):
            quedan.append('%s: %s' % (os.path.relpath(os.path.join(raiz, f), OUT), m))
if quedan:
    fallo('quedan marcadores sin llenar:\n  ' + '\n  '.join(quedan))
print('✓ salida/ lista para %s · cuenta act_%s · productos: %s (principal %s)' % (C['marca'], cuenta, ', '.join(p['k'] for p in prods), principal))
print('  secreto de la sincronización en salida/_secretos.json (no se comparte)')

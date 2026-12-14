# -*- coding: utf-8 -*-
"""Vuelca el DDL vivo de los objetos bz_* de Marca3 a _bz_ref/ (solo lectura sobre Marca3).

Salidas: _bz_ref/ddl_bz.sql (tablas, índices, RLS, políticas, funciones, vistas, triggers, grants)
         _bz_ref/seeds_bz.json (filas de las tablas de configuración, para ver su FORMA, no para copiarlas)
"""
import io, json, sys
sys.path.insert(0, r'D:\CarpetaAnterior\growth-marca2\scripts')
from _pg import q

OUT = r'D:\CarpetaAnterior\growth-marca2\_bz_ref'
parts = []

tablas = [r['relname'] for r in q('bz', "select relname from pg_class c join pg_namespace n on n.oid=c.relnamespace "
                                         "where n.nspname='public' and relkind='r' and relname like 'bz\\_%' order by 1")]
for t in tablas:
    cols = q('bz', """select a.attname, format_type(a.atttypid, a.atttypmod) tipo, a.attnotnull nn,
                             pg_get_expr(d.adbin, d.adrelid) def, a.attidentity ident, a.attgenerated gen
                      from pg_attribute a left join pg_attrdef d on d.adrelid=a.attrelid and d.adnum=a.attnum
                      where a.attrelid='public.%s'::regclass and a.attnum>0 and not a.attisdropped order by a.attnum""" % t)
    lines = []
    for c in cols:
        s = '  %s %s' % (c['attname'], c['tipo'])
        if c['ident'] in ('a', 'd'):
            s += ' generated %s as identity' % ('always' if c['ident'] == 'a' else 'by default')
        elif c['gen'] == 's':
            s += ' generated always as (%s) stored' % c['def']
        elif c['def']:
            s += ' default ' + c['def']
        if c['nn']:
            s += ' not null'
        lines.append(s)
    for k in q('bz', "select conname, pg_get_constraintdef(oid) d from pg_constraint where conrelid='public.%s'::regclass "
                     "and contype in ('p','u','c') order by contype desc, conname" % t):
        lines.append('  constraint %s %s' % (k['conname'], k['d']))
    parts.append('create table public.%s (\n%s\n);' % (t, ',\n'.join(lines)))

for k in q('bz', "select conrelid::regclass::text t, conname, pg_get_constraintdef(oid) d from pg_constraint "
                 "where contype='f' and conrelid::regclass::text like 'bz\\_%' order by 1"):
    parts.append('alter table public.%s add constraint %s %s;' % (k['t'], k['conname'], k['d']))
for i in q('bz', "select indexdef from pg_indexes where schemaname='public' and tablename like 'bz\\_%' "
                 "and indexname not in (select conname from pg_constraint) order by indexname"):
    parts.append(i['indexdef'] + ';')
for t in q('bz', "select relname from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname='public' "
                 "and relkind='r' and relname like 'bz\\_%' and relrowsecurity order by 1"):
    parts.append('alter table public.%s enable row level security;' % t['relname'])
for p in q('bz', "select * from pg_policies where tablename like 'bz\\_%' order by tablename, policyname"):
    roles = p['roles'] if isinstance(p['roles'], list) else p['roles'].strip('{}').split(',')
    s = 'create policy "%s" on public.%s as %s for %s to %s' % (p['policyname'], p['tablename'], p['permissive'].lower(),
                                                               p['cmd'].lower(), ', '.join(roles))
    if p['qual']: s += ' using (%s)' % p['qual']
    if p['with_check']: s += ' with check (%s)' % p['with_check']
    parts.append(s + ';')

funcs = q('bz', "select p.proname, pg_get_functiondef(p.oid) d from pg_proc p join pg_namespace n on n.oid=p.pronamespace "
                "where n.nspname='public' and p.proname like 'bz\\_%' order by 1")
parts.append('-- ===== FUNCIONES =====')
parts += [f['d'].rstrip() + ';' for f in funcs]

# vistas en orden de dependencia
vistas = {r['relname']: r['d'] for r in q('bz', "select c.relname, pg_get_viewdef(c.oid, true) d from pg_class c join pg_namespace n "
                                                "on n.oid=c.relnamespace where n.nspname='public' and relkind in ('v','m') and relname like 'bz\\_%'")}
dep = {}
for r in q('bz', """select distinct v.relname vista, s.relname usa from pg_depend d join pg_rewrite w on w.oid=d.objid
                    join pg_class v on v.oid=w.ev_class join pg_class s on s.oid=d.refobjid
                    where v.relname like 'bz\\_%' and s.relname like 'bz\\_%' and v.relname<>s.relname and v.relkind='v' and s.relkind='v'"""):
    dep.setdefault(r['vista'], set()).add(r['usa'])
hecho, orden = set(), []
def visita(v):
    if v in hecho: return
    hecho.add(v)
    for u in sorted(dep.get(v, ())): visita(u)
    orden.append(v)
for v in sorted(vistas): visita(v)
parts.append('-- ===== VISTAS (orden de dependencia) =====')
for v in orden:
    parts.append('create or replace view public.%s as\n%s' % (v, vistas[v].rstrip().rstrip(';') + ';'))

parts.append('-- ===== TRIGGERS =====')
for t in q('bz', "select pg_get_triggerdef(t.oid) d from pg_trigger t join pg_class c on c.oid=t.tgrelid "
                 "where not t.tgisinternal and c.relname like 'bz\\_%'"):
    parts.append(t['d'] + ';')
parts.append('-- ===== GRANTS anon/authenticated =====')
for g in q('bz', "select table_name, grantee, string_agg(privilege_type, ', ' order by privilege_type) p from information_schema.role_table_grants "
                 "where table_schema='public' and table_name like 'bz\\_%' and grantee in ('anon','authenticated') group by 1,2 order by 1,2"):
    parts.append('-- %s %s: %s' % (g['table_name'], g['grantee'], g['p']))
for g in q('bz', "select table_name, grantee, column_name, privilege_type from information_schema.column_privileges "
                 "where table_schema='public' and table_name like 'bz\\_%' and grantee in ('anon','authenticated') "
                 "and (table_name, grantee, privilege_type) not in (select table_name, grantee, privilege_type from information_schema.role_table_grants "
                 "where table_schema='public' and grantee in ('anon','authenticated')) order by 1,2,4,3"):
    parts.append('-- col %s.%s %s: %s' % (g['table_name'], g['column_name'], g['grantee'], g['privilege_type']))

io.open(OUT + r'\ddl_bz.sql', 'w', encoding='utf-8').write('\n\n'.join(parts) + '\n')

seeds = {}
for t in ('bz_kpi_config', 'bz_account_config', 'bz_cuentas', 'bz_status', 'bz_batches', 'bz_outcomes', 'bz_learnings', 'bz_landings', 'bz_tests'):
    seeds[t] = q('bz', 'select * from public.%s limit 6' % t)
seeds['_conteos'] = q('bz', ' union all '.join("select '%s' t, count(*) n from public.%s" % (t, t) for t in tablas))
seeds['_cron'] = q('bz', "select jobname, schedule, command from cron.job")
io.open(OUT + r'\seeds_bz.json', 'w', encoding='utf-8').write(json.dumps(seeds, ensure_ascii=False, indent=1, default=str))
print('tablas', len(tablas), '· funciones', len(funcs), '· vistas', len(orden))

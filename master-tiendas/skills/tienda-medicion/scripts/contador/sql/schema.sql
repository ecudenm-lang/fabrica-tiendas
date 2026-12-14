-- Contabilidad de gasto publicitario (Meta) por tienda. Tablas conta_*, solo service_role.
-- Lo alimenta la edge conta-sync con el token del usuario del sistema «Contabilidad» (ads_read).

create table if not exists public.conta_cuentas (
  id           text primary key,          -- account_id sin act_
  nombre       text not null,
  moneda       text not null,
  zona         text,
  visto_en     timestamptz default now()
);

create table if not exists public.conta_campanas (
  id            text primary key,
  cuenta_id     text not null references public.conta_cuentas(id),
  nombre        text not null,
  estado        text,
  tienda_auto   text,                      -- dominio dominante de los anuncios
  tienda_manual text,                      -- si se llena, manda sobre tienda_auto
  tienda_mirada timestamptz                -- cuándo se buscó el dominio
);

create table if not exists public.conta_gasto (
  fecha          date not null,             -- día en la zona horaria de la cuenta
  campana_id     text not null references public.conta_campanas(id),
  cuenta_id      text not null references public.conta_cuentas(id),
  gasto          numeric(14,2) not null default 0,
  impresiones    bigint default 0,
  clics          bigint default 0,
  compras        numeric(12,2) default 0,
  valor_compras  numeric(14,2) default 0,
  actualizado    timestamptz default now(),
  primary key (fecha, campana_id)
);
create index if not exists conta_gasto_cuenta_fecha on public.conta_gasto (cuenta_id, fecha);

create table if not exists public.conta_status (
  id          int primary key default 1,
  ultimo_ok   timestamptz,
  ultimo_run  timestamptz,
  error       text,
  detalle     jsonb
);
insert into public.conta_status (id) values (1) on conflict do nothing;

alter table public.conta_cuentas  enable row level security;
alter table public.conta_campanas enable row level security;
alter table public.conta_gasto    enable row level security;
alter table public.conta_status   enable row level security;
-- sin políticas: anon y authenticated no leen nada; solo service_role (la API de Vercel y la edge).

create or replace function public.conta_tienda(c public.conta_campanas)
returns text language sql immutable as $$
  select coalesce(nullif(c.tienda_manual, ''), c.tienda_auto, '(sin tienda)')
$$;

-- Filas día × tienda × cuenta en el rango, para la vista diaria y mensual.
create or replace function public.conta_resumen(desde date, hasta date)
returns table (fecha date, tienda text, cuenta_id text, cuenta text, moneda text,
               gasto numeric, impresiones bigint, clics bigint, compras numeric, valor_compras numeric)
language sql stable security definer set search_path = public as $$
  select g.fecha, public.conta_tienda(c), g.cuenta_id, a.nombre, a.moneda,
         sum(g.gasto), sum(g.impresiones)::bigint, sum(g.clics)::bigint, sum(g.compras), sum(g.valor_compras)
  from conta_gasto g
  join conta_campanas c on c.id = g.campana_id
  join conta_cuentas a on a.id = g.cuenta_id
  where g.fecha between desde and hasta
  group by 1, 2, 3, 4, 5
$$;

-- Una fila por campaña con lo acumulado en el rango.
create or replace function public.conta_campanas_rango(desde date, hasta date)
returns table (campana_id text, campana text, estado text, tienda text, cuenta_id text, cuenta text,
               moneda text, gasto numeric, impresiones bigint, clics bigint, compras numeric,
               valor_compras numeric, primer_dia date, ultimo_dia date)
language sql stable security definer set search_path = public as $$
  select c.id, c.nombre, c.estado, public.conta_tienda(c), a.id, a.nombre, a.moneda,
         sum(g.gasto), sum(g.impresiones)::bigint, sum(g.clics)::bigint, sum(g.compras), sum(g.valor_compras),
         min(g.fecha), max(g.fecha)
  from conta_gasto g
  join conta_campanas c on c.id = g.campana_id
  join conta_cuentas a on a.id = g.cuenta_id
  where g.fecha between desde and hasta and g.gasto > 0
  group by c.id, c.nombre, c.estado, 4, a.id, a.nombre, a.moneda
$$;

revoke all on function public.conta_resumen(date, date) from public, anon, authenticated;
revoke all on function public.conta_campanas_rango(date, date) from public, anon, authenticated;
grant execute on function public.conta_resumen(date, date) to service_role;
grant execute on function public.conta_campanas_rango(date, date) to service_role;

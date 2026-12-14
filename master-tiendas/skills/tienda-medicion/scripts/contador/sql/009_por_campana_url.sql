-- Tienda por URL (01-oct): el gasto se guarda por campaña × día y cada campaña toma la tienda del dominio
-- más repetido en los enlaces de sus anuncios. Así una cuenta con varias tiendas se reparte sola.
-- Orden de la tienda de un día: campaña manual > campaña por URL > tramo de la cuenta por fecha > tienda de la cuenta.
-- La tabla por cuenta queda como conta_gasto_cuenta para cuadrar totales (se puede borrar después).

alter table if exists public.conta_gasto rename to conta_gasto_cuenta;
alter index if exists conta_gasto_pkey rename to conta_gasto_cuenta_pkey;

create table if not exists public.conta_campanas (
  id            text primary key,
  cuenta_id     text not null references public.conta_cuentas(id),
  nombre        text not null,
  tienda_auto   text,                      -- dominio dominante de los enlaces de sus anuncios
  tienda_manual text,                      -- si se llena, manda
  tienda_mirada timestamptz,               -- cuándo se buscó el dominio
  enlaces       int                        -- cuántos anuncios con enlace se miraron
);
alter table public.conta_campanas enable row level security;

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
create index if not exists conta_gasto_cuenta_fecha_idx on public.conta_gasto (cuenta_id, fecha);
alter table public.conta_gasto enable row level security;

-- filas día × tienda × cuenta (sumadas por campaña)
create or replace function public.conta_resumen(desde date, hasta date)
returns table (fecha date, tienda text, cuenta_id text, cuenta text, moneda text,
               gasto numeric, compras numeric, valor_compras numeric)
language sql stable security definer set search_path = public as $$
  select g.fecha,
         coalesce(nullif(c.tienda_manual, ''), c.tienda_auto, conta_tienda_dia(a.id, g.fecha)) as tienda,
         a.id, a.nombre, a.moneda, sum(g.gasto), sum(g.compras), sum(g.valor_compras)
  from conta_gasto g
  join conta_campanas c on c.id = g.campana_id
  join conta_cuentas a on a.id = g.cuenta_id
  where g.fecha between desde and hasta and g.gasto > 0 and not a.excluida
  group by 1, 2, 3, 4, 5
  order by 1, 2, 3
$$;
revoke all on function public.conta_resumen(date, date) from public, anon, authenticated;
grant execute on function public.conta_resumen(date, date) to service_role;

-- PANDA 4 ya se reparte por URL: los tramos por fecha quedan solo de respaldo para campañas sin enlace legible
update public.conta_tramos set nota = coalesce(nota, '') || ' · respaldo: manda la URL de la campaña'
where cuenta_id = '1234567890123456' and nota not like '%respaldo%';

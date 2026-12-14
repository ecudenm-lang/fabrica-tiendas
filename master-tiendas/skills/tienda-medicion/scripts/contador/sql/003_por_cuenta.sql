-- Una tienda por cuenta publicitaria (regla del negocio): el gasto se guarda por cuenta × día,
-- sin campañas. La tienda vive en conta_cuentas (tienda_manual manda sobre tienda_auto).
drop function if exists public.conta_resumen(date, date);
drop function if exists public.conta_tiendas();
drop table if exists public.conta_gasto;
drop table if exists public.conta_campanas;

alter table public.conta_cuentas add column if not exists tienda_auto text;
alter table public.conta_cuentas add column if not exists tienda_manual text;
alter table public.conta_cuentas add column if not exists tienda_mirada timestamptz;

create table public.conta_gasto (
  fecha          date not null,             -- día en la zona horaria de la cuenta
  cuenta_id      text not null references public.conta_cuentas(id),
  gasto          numeric(14,2) not null default 0,
  impresiones    bigint default 0,
  clics          bigint default 0,
  compras        numeric(12,2) default 0,
  valor_compras  numeric(14,2) default 0,
  actualizado    timestamptz default now(),
  primary key (fecha, cuenta_id)
);
alter table public.conta_gasto enable row level security;

create or replace function public.conta_resumen(desde date, hasta date)
returns table (fecha date, tienda text, cuenta_id text, cuenta text, moneda text,
               gasto numeric, compras numeric, valor_compras numeric)
language sql stable security definer set search_path = public as $$
  select g.fecha, coalesce(nullif(a.tienda_manual, ''), a.tienda_auto, '(sin tienda)'), a.id, a.nombre, a.moneda,
         g.gasto, g.compras, g.valor_compras
  from conta_gasto g join conta_cuentas a on a.id = g.cuenta_id
  where g.fecha between desde and hasta and g.gasto > 0
  order by 1, 2, 3
$$;
revoke all on function public.conta_resumen(date, date) from public, anon, authenticated;
grant execute on function public.conta_resumen(date, date) to service_role;

-- tiendas del censo del 28-sep (dominio de los anuncios que gastaron en 30 días, pesado por gasto)
update public.conta_cuentas a set tienda_auto = v.t, tienda_mirada = now()
from (values ('1234567890123456', 'ejemplo.com'), ('1234567890123456', 'ejemplo.com'),
             ('1234567890123456', 'ejemplo.com'), ('123456789012345', 'ejemplo.com'),
             ('123456789012345', 'ejemplo.com'), ('1234567890123456', 'ejemplo.com'),
             ('1234567890123456', 'ejemplo.com'), ('1234567890123456', 'ejemplo.com'),
             ('12345678901234567', 'ejemplo.com'), ('1234567890123456', 'ejemplo.com'),
             ('1234567890123456', 'ejemplo.com')) v(id, t)
where a.id = v.id;

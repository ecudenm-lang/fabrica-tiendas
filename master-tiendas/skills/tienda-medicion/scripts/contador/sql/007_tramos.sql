-- Tramos: una cuenta que cambió de tienda con el tiempo (PANDA 4: Marca3 → Marca4 → Marca2 AR).
-- Si el día cae en un tramo, manda la tienda del tramo; si no, la de la cuenta (tienda_manual > tienda_auto).
create table if not exists public.conta_tramos (
  cuenta_id  text not null references public.conta_cuentas(id),
  desde      date not null,
  hasta      date,                          -- null = sigue abierto
  tienda     text not null,
  nota       text,
  primary key (cuenta_id, desde)
);
alter table public.conta_tramos enable row level security;

create or replace function public.conta_tienda_dia(cid text, dia date)
returns text language sql stable security definer set search_path = public as $$
  select coalesce(
    (select t.tienda from conta_tramos t
      where t.cuenta_id = cid and dia >= t.desde and (t.hasta is null or dia <= t.hasta)
      order by t.desde desc limit 1),
    (select coalesce(nullif(a.tienda_manual, ''), a.tienda_auto, '(sin tienda)') from conta_cuentas a where a.id = cid))
$$;
revoke all on function public.conta_tienda_dia(text, date) from public, anon, authenticated;

create or replace function public.conta_resumen(desde date, hasta date)
returns table (fecha date, tienda text, cuenta_id text, cuenta text, moneda text,
               gasto numeric, compras numeric, valor_compras numeric)
language sql stable security definer set search_path = public as $$
  select g.fecha, conta_tienda_dia(a.id, g.fecha), a.id, a.nombre, a.moneda,
         g.gasto, g.compras, g.valor_compras
  from conta_gasto g join conta_cuentas a on a.id = g.cuenta_id
  where g.fecha between desde and hasta and g.gasto > 0
  order by 1, 2, 3
$$;
revoke all on function public.conta_resumen(date, date) from public, anon, authenticated;
grant execute on function public.conta_resumen(date, date) to service_role;

create or replace function public.conta_datos(clave text, desde date, hasta date)
returns jsonb language plpgsql stable security definer set search_path = public, extensions as $$
declare h text;
begin
  select value into h from bz_secrets where key = 'conta_clave_hash';
  if h is null or clave is null or crypt(clave, h) <> h then
    perform pg_sleep(1);  -- frena el adivinar
    raise exception 'clave incorrecta' using errcode = '28P01';
  end if;
  return jsonb_build_object(
    'filas', coalesce((select jsonb_agg(to_jsonb(r)) from conta_resumen(desde, hasta) r), '[]'::jsonb),
    'cuentas', coalesce((select jsonb_agg(jsonb_build_object(
        'id', id, 'nombre', nombre, 'moneda', moneda, 'zona', zona,
        'tienda', conta_tienda_dia(id, current_date)) order by nombre)
      from conta_cuentas), '[]'::jsonb),
    'tramos', coalesce((select jsonb_agg(jsonb_build_object(
        'cuenta_id', t.cuenta_id, 'cuenta', a.nombre, 'desde', t.desde, 'hasta', t.hasta,
        'tienda', t.tienda, 'nota', t.nota) order by a.nombre, t.desde)
      from conta_tramos t join conta_cuentas a on a.id = t.cuenta_id), '[]'::jsonb),
    'status', (select jsonb_build_object('ultimo_ok', ultimo_ok, 'ultimo_run', ultimo_run, 'error', error)
               from conta_status where id = 1),
    'primer_dia', (select min(fecha) from conta_gasto));
end $$;
revoke all on function public.conta_datos(text, date, date) from public;
grant execute on function public.conta_datos(text, date, date) to anon, authenticated, service_role;

-- PANDA 4 (medido por campaña el 01-oct): Marca3 31-may → 19-ago, Marca4 01-sep → 22-sep, Marca2 AR desde 01-oct
insert into public.conta_tramos (cuenta_id, desde, hasta, tienda, nota) values
  ('1234567890123456', '2000-01-01', '2026-08-31', 'ejemplo.com',   'Marca3 canela/ajo (misma tienda Shopify que Marca4, otro dominio)'),
  ('1234567890123456', '2026-09-01', '2026-09-30', 'ejemplo.com',  'Marca4 CL y MX'),
  ('1234567890123456', '2026-10-01', null,         'ejemplo.com', 'Marca2 Argentina')
on conflict (cuenta_id, desde) do update set hasta = excluded.hasta, tienda = excluded.tienda, nota = excluded.nota;

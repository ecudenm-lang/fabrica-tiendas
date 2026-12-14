-- Respaldo (01-oct): el historial por campaña se cargó completo para unas cuentas y desde el 1-sep para las PANDA.
-- Un día de una cuenta que NO está en conta_gasto (por campaña) sale de conta_gasto_cuenta (la tabla vieja por cuenta),
-- con la tienda por tramo/cuenta. Cuando se complete el backfill por campaña, este respaldo deja de usarse solo.
create or replace function public.conta_resumen(desde date, hasta date)
returns table (fecha date, tienda text, cuenta_id text, cuenta text, moneda text,
               gasto numeric, compras numeric, valor_compras numeric)
language sql stable security definer set search_path = public as $$
  with nuevo as (
    select g.fecha,
           coalesce(nullif(c.tienda_manual, ''), c.tienda_auto, conta_tienda_dia(g.cuenta_id, g.fecha)) as tienda,
           g.cuenta_id, g.gasto, g.compras, g.valor_compras
    from conta_gasto g join conta_campanas c on c.id = g.campana_id
    where g.fecha between desde and hasta
  ), viejo as (
    select v.fecha, conta_tienda_dia(v.cuenta_id, v.fecha) as tienda, v.cuenta_id, v.gasto, v.compras, v.valor_compras
    from conta_gasto_cuenta v
    where v.fecha between desde and hasta
      and not exists (select 1 from conta_gasto g where g.cuenta_id = v.cuenta_id and g.fecha = v.fecha)
  ), todo as (select * from nuevo union all select * from viejo)
  select t.fecha, t.tienda, a.id, a.nombre, a.moneda, sum(t.gasto), sum(t.compras), sum(t.valor_compras)
  from todo t join conta_cuentas a on a.id = t.cuenta_id
  where not a.excluida
  group by 1, 2, 3, 4, 5
  having sum(t.gasto) > 0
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
      from conta_cuentas where not excluida), '[]'::jsonb),
    'tramos', coalesce((select jsonb_agg(jsonb_build_object(
        'cuenta_id', t.cuenta_id, 'cuenta', a.nombre, 'desde', t.desde, 'hasta', t.hasta,
        'tienda', t.tienda, 'nota', t.nota) order by a.nombre, t.desde)
      from conta_tramos t join conta_cuentas a on a.id = t.cuenta_id where not a.excluida), '[]'::jsonb),
    'status', (select jsonb_build_object('ultimo_ok', ultimo_ok, 'ultimo_run', ultimo_run, 'error', error)
               from conta_status where id = 1),
    'primer_dia', least((select min(fecha) from conta_gasto), (select min(fecha) from conta_gasto_cuenta)));
end $$;
revoke all on function public.conta_datos(text, date, date) from public;
grant execute on function public.conta_datos(text, date, date) to anon, authenticated, service_role;

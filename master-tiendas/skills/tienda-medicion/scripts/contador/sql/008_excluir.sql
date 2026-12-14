-- Cuentas que el usuario del sistema ve pero NO van a la contabilidad (excluida = true).
-- El sync las sigue viendo; la web y la función pública las ignoran.
alter table public.conta_cuentas add column if not exists excluida boolean not null default false;

create or replace function public.conta_resumen(desde date, hasta date)
returns table (fecha date, tienda text, cuenta_id text, cuenta text, moneda text,
               gasto numeric, compras numeric, valor_compras numeric)
language sql stable security definer set search_path = public as $$
  select g.fecha, conta_tienda_dia(a.id, g.fecha), a.id, a.nombre, a.moneda,
         g.gasto, g.compras, g.valor_compras
  from conta_gasto g join conta_cuentas a on a.id = g.cuenta_id
  where g.fecha between desde and hasta and g.gasto > 0 and not a.excluida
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
    'primer_dia', (select min(g.fecha) from conta_gasto g join conta_cuentas a on a.id = g.cuenta_id
                   where not a.excluida));
end $$;
revoke all on function public.conta_datos(text, date, date) from public;
grant execute on function public.conta_datos(text, date, date) to anon, authenticated, service_role;

-- 01-oct: de Sleep On solo va la de Chile (LT47); LT43 «Sleep-On» (ejemplo.com) fuera
update public.conta_cuentas set excluida = true where id = '1234567890123456';

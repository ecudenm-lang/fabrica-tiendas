-- La web (estática, llave publishable) solo puede llamar a esta función, y solo con la clave.
-- La clave vive como hash bcrypt en bz_secrets (key conta_clave_hash); bz_secrets no tiene políticas.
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
        'tienda', coalesce(nullif(tienda_manual, ''), tienda_auto, '(sin tienda)')) order by nombre)
      from conta_cuentas), '[]'::jsonb),
    'status', (select jsonb_build_object('ultimo_ok', ultimo_ok, 'ultimo_run', ultimo_run, 'error', error)
               from conta_status where id = 1),
    'primer_dia', (select min(fecha) from conta_gasto));
end $$;
revoke all on function public.conta_datos(text, date, date) from public;
grant execute on function public.conta_datos(text, date, date) to anon, authenticated, service_role;

-- Botón «Actualizar ahora» de la web: con la clave, dispara conta-sync (los últimos 3 días) desde la base,
-- así el secreto del sync nunca sale al navegador. Máximo una vez cada 2 minutos.
create or replace function public.conta_refrescar(clave text)
returns jsonb language plpgsql volatile security definer set search_path = public, extensions as $$
declare h text; ult timestamptz;
begin
  select value into h from bz_secrets where key = 'conta_clave_hash';
  if h is null or clave is null or crypt(clave, h) <> h then
    perform pg_sleep(1);
    raise exception 'clave incorrecta' using errcode = '28P01';
  end if;
  select ultimo_run into ult from conta_status where id = 1;
  if ult is not null and ult > now() - interval '2 minutes' then
    return jsonb_build_object('ok', false, 'motivo', 'reciente', 'ultimo_run', ult);
  end if;
  perform net.http_post(
    url := 'https://PROYECTO.supabase.co/functions/v1/conta-sync',
    headers := jsonb_build_object('Content-Type', 'application/json',
      'x-sync-secret', (select value from bz_secrets where key = 'conta_sync_secret')),
    body := '{"dias": 3}'::jsonb,
    timeout_milliseconds := 120000);
  return jsonb_build_object('ok', true, 'ultimo_run', ult);
end $$;
revoke all on function public.conta_refrescar(text) from public;
grant execute on function public.conta_refrescar(text) to anon, authenticated, service_role;

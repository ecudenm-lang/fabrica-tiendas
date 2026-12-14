-- Botón «⇄ Sincronizar Meta» del dashboard: el navegador NO lleva el secreto del sync.
-- Llama a esta función (anon), que dispara gg-sync desde la base con el secreto de gg_secrets.
-- Máximo una vez cada 3 minutos (el cron corre cada hora).
create extension if not exists pg_net;
create extension if not exists pg_cron;

create or replace function public.gg_sincronizar(dias int default 3)
returns jsonb language plpgsql volatile security definer set search_path = public, extensions as $$
declare ult timestamptz;
begin
  select updated_at into ult from gg_status where key = 'last_manual_sync';
  if ult is not null and ult > now() - interval '3 minutes' then
    return jsonb_build_object('ok', false, 'motivo', 'reciente', 'desde', ult);
  end if;
  insert into gg_status(key, value, updated_at) values ('last_manual_sync', now()::text, now())
    on conflict (key) do update set value = excluded.value, updated_at = excluded.updated_at;
  perform net.http_post(
    url := 'https://__SUPA_REF__.supabase.co/functions/v1/gg-sync',
    headers := jsonb_build_object('Content-Type', 'application/json',
      'x-sync-secret', (select value from gg_secrets where key = 'sync_secret')),
    body := jsonb_build_object('days', least(greatest(coalesce(dias, 3), 1), 7)),
    timeout_milliseconds := 150000);
  return jsonb_build_object('ok', true);
end $$;
revoke all on function public.gg_sincronizar(int) from public;
grant execute on function public.gg_sincronizar(int) to anon, authenticated;

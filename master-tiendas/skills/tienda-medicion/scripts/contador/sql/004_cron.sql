-- conta-sync cada hora al minuto 23 (bz-sync va al 7): re-lee los últimos 3 días de todas las cuentas.
select cron.unschedule('conta-sync') where exists (select 1 from cron.job where jobname = 'conta-sync');
select cron.schedule('conta-sync', '23 * * * *', $$
  select net.http_post(
    url := 'https://PROYECTO.supabase.co/functions/v1/conta-sync',
    headers := jsonb_build_object('Content-Type', 'application/json',
      'x-sync-secret', (select value from public.bz_secrets where key = 'conta_sync_secret')),
    body := '{"dias": 3}'::jsonb,
    timeout_milliseconds := 120000);
$$);

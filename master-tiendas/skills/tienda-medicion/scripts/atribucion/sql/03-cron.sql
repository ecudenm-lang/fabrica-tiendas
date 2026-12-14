-- vt-orders cada 15 minutos (minutos 4, 19, 34, 49: lejos del vt-sync del minuto 13): re-lee los pedidos de los últimos 2 días.
select cron.unschedule('vt-orders') where exists (select 1 from cron.job where jobname = 'vt-orders');
select cron.schedule('vt-orders', '4,19,34,49 * * * *', $$
  select net.http_post(
    url := 'https://PROYECTO.supabase.co/functions/v1/vt-orders',
    headers := jsonb_build_object('Content-Type', 'application/json',
      'x-sync-secret', (select value from public.vt_secrets where key = 'sync_secret')),
    body := '{"dias": 2}'::jsonb,
    timeout_milliseconds := 150000);
$$);

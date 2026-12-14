-- gg-sync cada hora al minuto 13: re-lee los últimos 4 días (Meta ajusta la atribución).
select cron.unschedule('gg-sync') where exists (select 1 from cron.job where jobname = 'gg-sync');
select cron.schedule('gg-sync', '13 * * * *', $$
  select net.http_post(
    url := 'https://__SUPA_REF__.supabase.co/functions/v1/gg-sync',
    headers := jsonb_build_object('Content-Type', 'application/json',
      'x-sync-secret', (select value from public.gg_secrets where key = 'sync_secret')),
    body := '{"days": 4}'::jsonb,
    timeout_milliseconds := 150000);
$$);

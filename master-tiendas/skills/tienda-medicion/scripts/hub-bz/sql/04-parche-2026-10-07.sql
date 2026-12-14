-- Parche sobre ddl_bz_vivo_2026-09-28.sql: lo que se cambió por SQL directo el 07-oct-2026
-- (hub pasado a Marca1 / PANDA 7) y no quedó en ninguna migración.
-- Verificado contra la base viva el 17-nov-2026 (pg_get_constraintdef y cron.job, solo lectura).

-- 1) El edge v22 crea fichas mínimas de batch con metodo = 'sin_definir'.
alter table public.bz_batches drop constraint if exists bz_batches_metodo_check;
alter table public.bz_batches add constraint bz_batches_metodo_check
  check (metodo = any (array['marksman'::text, 'sniper'::text, 'sin_definir'::text]));

-- 2) Cron del sync: cada hora al minuto 7, relee 8 días (atribución 7d_click).
--    El secreto se lee de bz_secrets en el momento: nunca escribirlo en el job.
--    MARCA: el ref del proyecto va en la URL (hub.supabase).
select cron.unschedule('bz-sync-cloud') where exists (select 1 from cron.job where jobname = 'bz-sync-cloud');
select cron.schedule('bz-sync-cloud', '7 * * * *', $$
  select net.http_post(
    url := 'https://PROYECTO.supabase.co/functions/v1/bz-sync',
    headers := jsonb_build_object(
      'Content-Type','application/json',
      'Authorization','Bearer '||(select value from public.bz_secrets where key='service_role'),
      'x-sync-secret', (select value from public.bz_secrets where key='sync_secret')),
    body := jsonb_build_object('days', 8)
  );
$$);

-- 3) Fichas por producto (el sync las llena; la ficha KPI con COGS se carga a mano).
--    Ejemplo de alta de una cuenta: ver references/hub-growth-guide.md §4.

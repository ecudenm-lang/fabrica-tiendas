-- Las fichas de batch que crea gg-sync desde el nombre del adset no saben si el batch es marksman o
-- sniper: quedan en 'sin_definir' hasta que el equipo lo marque.
alter table public.gg_batches drop constraint if exists gg_batches_metodo_check;
alter table public.gg_batches add constraint gg_batches_metodo_check check (metodo = any (array['marksman', 'sniper', 'sin_definir']));
delete from public.gg_batches where batch_number = 999 and account_id = 'x';

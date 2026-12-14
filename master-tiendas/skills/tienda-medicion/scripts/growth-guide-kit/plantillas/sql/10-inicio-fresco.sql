-- INICIO DEL REGISTRO VISIBLE: lo creado antes de la fecha «inicio_fresco» (gg_status, la pone
-- 04-config.sql = fecha_inicio de config.json) queda ARCHIVADO: no se borra, se ve con «🗄 Histórico».
-- Repetible.

insert into gg_status(key, value) values ('inicio_fresco', '__INICIO_FRESCO__')
on conflict (key) do update set value = excluded.value, updated_at = now();

-- 1) anuncios (y briefs) del registro: lo viejo al archivo
update gg_creative_registry set archivado = true
 where not archivado
   and coalesce(created_time, '-infinity') < (select value::timestamptz from gg_status where key = 'inicio_fresco');

-- 2) un anuncio viejo que la sync vea por primera vez (o al completarle created_time) también va al archivo
create or replace function gg_archiva_viejo() returns trigger language plpgsql as $$
declare corte timestamptz;
begin
  select value::timestamptz into corte from gg_status where key = 'inicio_fresco';
  if corte is not null and NEW.created_time is not null and NEW.created_time < corte then
    NEW.archivado := true;
  end if;
  return NEW;
end $$;
drop trigger if exists gg_archiva_viejo on gg_creative_registry;
create trigger gg_archiva_viejo before insert or update of created_time on gg_creative_registry
  for each row execute function gg_archiva_viejo();

-- 3) batches: columna nueva; los existentes al archivo, los nuevos (los crea la sync) entran visibles
alter table gg_batches add column if not exists archivado boolean not null default false;
update gg_batches set archivado = true
 where not archivado
   and coalesce(fecha_lanzamiento::timestamptz, created_at, '-infinity')
       < (select value::timestamptz from gg_status where key = 'inicio_fresco');

-- 4) el dashboard filtra por archivado en el servidor: índices para que sea instantáneo
create index if not exists gg_creative_registry_archivado on gg_creative_registry (archivado);

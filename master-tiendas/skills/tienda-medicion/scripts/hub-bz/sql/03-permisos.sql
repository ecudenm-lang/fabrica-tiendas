-- ============================================================================
-- Marca3 · PERMISOS (RLS)
--
-- El dashboard es un HTML publico: la anon key esta a la vista de cualquiera que
-- haga "ver codigo fuente". La clave del dashboard es JavaScript — NO protege nada.
-- Por eso lo unico que protege de verdad son estas politicas.
--
-- Principio: el navegador solo puede escribir CRITERIO (lo que el equipo piensa).
-- Nunca datos de performance, ids, ni eventos que registra el sistema. Si pudiera,
-- alguien podria inventar un cambio de presupuesto que nunca paso o falsear el
-- gasto de un ad, y el sistema dejaria de ser confiable.
-- ============================================================================

-- ---- Lectura publica (el dashboard vive de esto) ----
grant select on
  bz_ads_daily, bz_growth_guide, bz_adsets, bz_hit_rate,
  bz_ad_perf, bz_creative_registry, bz_ops_log, bz_diario,
  bz_status,
  bz_research_docs, bz_research_avatares, bz_research_deseos,
  bz_research_angulos, bz_research_objeciones, bz_research_mecanismos
  to anon, authenticated, service_role;

grant execute on function bz_norm_prod(text), bz_norm_con(text), bz_bep(text)
  to anon, authenticated, service_role;

do $$
declare t text;
begin
  foreach t in array array[
    'bz_ad_perf','bz_creative_registry','bz_ops_log','bz_diario',
    'bz_status','bz_research_docs','bz_research_avatares',
    'bz_research_deseos','bz_research_angulos','bz_research_objeciones',
    'bz_research_mecanismos']
  loop
    execute format('alter table %I enable row level security', t);
    execute format('drop policy if exists p_read on %I', t);
    execute format('create policy p_read on %I for select to anon using (true)', t);
  end loop;
end $$;

-- ---- Escritura: SOLO las columnas de criterio ----
-- GRANT a nivel de COLUMNA. Postgres rechaza cualquier otra columna, no el navegador.
revoke update, insert, delete on bz_creative_registry from anon;
grant update (
  apuesta, apuesta_autor, apuesta_ts, apuesta_acerto,
  funcionamiento, funcionamiento_autor, funcionamiento_ts,
  learnings, gg_status,
  avatar_id, deseo_id, angulo_id,           -- elegir del catalogo de research
  tipo_creacion                            -- Imitacion | Iteracion | Ideacion
) on bz_creative_registry to anon;

drop policy if exists p_edit on bz_creative_registry;
create policy p_edit on bz_creative_registry for update to anon using (true) with check (true);

-- La performance NO se toca desde el navegador. Jamas.
revoke insert, update, delete on bz_ad_perf from anon;

-- Diario: insert-only por diseño (es un registro historico, no se edita)
revoke update, delete on bz_diario from anon;
grant insert on bz_diario to anon;
grant usage, select on sequence bz_diario_id_seq to anon;
drop policy if exists p_diario_insert on bz_diario;
create policy p_diario_insert on bz_diario for insert to anon with check (true);

-- Bitacora: el navegador solo puede escribir NOTAS.
-- Los eventos (Presupuesto/Lanzamiento/CRO) los registra el sistema: si el navegador
-- pudiera escribirlos, la bitacora dejaria de ser evidencia y pasaria a ser opinion.
revoke update, delete on bz_ops_log from anon;
grant insert on bz_ops_log to anon;
grant usage, select on sequence bz_ops_log_id_seq to anon;
drop policy if exists p_nota_insert on bz_ops_log;
create policy p_nota_insert on bz_ops_log for insert to anon with check (tipo = 'Nota');

-- Research: editable y ampliable, pero producto/codigo/doc_id NO se tocan
-- (cambiarlos romperia la trazabilidad al doc de Drive).
do $$
declare t text;
begin
  foreach t in array array['bz_research_avatares','bz_research_deseos','bz_research_angulos']
  loop
    execute format('grant insert on %I to anon', t);
    execute format('drop policy if exists p_rd_insert on %I', t);
    execute format('create policy p_rd_insert on %I for insert to anon with check (true)', t);
    execute format('drop policy if exists p_rd_edit on %I', t);
    execute format('create policy p_rd_edit on %I for update to anon using (true) with check (true)', t);
  end loop;
end $$;
grant usage, select on sequence bz_research_avatares_id_seq to anon;
grant usage, select on sequence bz_research_deseos_id_seq   to anon;
grant usage, select on sequence bz_research_angulos_id_seq  to anon;

grant update (nombre, descripcion, rango_edad, nivel_conciencia, que_cree, que_necesita_oir,
              dolor, deseo, lenguaje, escepticismo, rol_compra, compliance_flag, compliance_nota,
              origen, editado, editado_por, editado_at, notas, activo, orden)
  on bz_research_avatares to anon;
grant update (texto, tipo, avatar_codigo, orden_doc, origen, editado, editado_por, editado_at, notas, activo)
  on bz_research_deseos to anon;
grant update (numero, nombre, eje, hook, puente_ump, formato_sugerido, avatar_codigo,
              nivel_conciencia, cta, compliance_flag, compliance_nota,
              origen, editado, editado_por, editado_at, notas, activo)
  on bz_research_angulos to anon;

-- El token de Meta vive en _secrets: sin politicas, solo service_role lo lee.
-- Verificar SIEMPRE que devuelva [] con la anon key.

-- ============================================================================
-- COMO VERIFICAR (no confiar: probarlo como atacante, con la anon key)
--   DEBE funcionar:  PATCH creative_registry {"funcionamiento":"..."}  -> 204
--                    POST  ops_log {"tipo":"Nota",...}                 -> 201
--   DEBE fallar:     PATCH creative_registry {"ad_id":"HACK"}          -> 401
--                    PATCH creative_registry {"angulo":"HACK"}         -> 401
--                    DELETE creative_registry                          -> 401
--                    PATCH ad_perf {"spend_clp":0}                     -> 401
--                    POST  ops_log {"tipo":"Presupuesto",...}          -> 401
--                    GET   secrets                                     -> []
-- ============================================================================

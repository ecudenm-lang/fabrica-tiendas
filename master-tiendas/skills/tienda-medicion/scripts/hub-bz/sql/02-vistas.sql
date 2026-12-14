-- ============================================================================
-- Marca3 · Vistas + motor de la Growth Guide
--
-- EL RELOJ MANDA. El veredicto lo decide el TIEMPO, no el gasto:
--   < 3 dias      -> Ramp (no se toca: el algoritmo todavia reparte)
--   3 a 6 dias  -> En revision (aca se escribe la hipotesis de funcionamiento)
--   7 dias+  -> veredicto si o si: ROAS >= 2.0 gana, si no pierde
--
-- Un ad que NO gasto tambien es Losing: el algoritmo lo rechazo, y eso ES un
-- resultado. Hay que explicar POR QUE no gasto igual que cualquier perdedor.
--
-- El BEP NO decide el veredicto (es el punto donde no ganas nada, no un umbral de
-- exito): solo se usa para calcular el profit.
-- ============================================================================

-- Normalizadores (espejo de los del dashboard)
create or replace function bz_norm_prod(v text) returns text language sql immutable as $$
  select case
    when v is null then '(sin mapear)'
    when lower(v) like '%canela spain%' then 'Spain'
    when lower(v) like '%canela mexico%' or lower(v) like '%canela mex%' or lower(v) like '%marca3 mx%' or lower(v) like '%natives mx%' then 'Mexico'
    when lower(v) like '%canela usa%' then 'UsaLatino'
    else v end;
$$;

create or replace function bz_norm_con(v text) returns text language sql immutable as $$
  select case
    when v is null then '(sin mapear)'
    when upper(btrim(v))='U'  or lower(v) like 'unaware%'       then 'Unaware'
    when upper(btrim(v))='PR' or lower(v) like 'problem aware%' then 'Problem'
    when upper(btrim(v))='SO' or lower(v) like 'solution%'      then 'Solution'
    when upper(btrim(v))='PD' or lower(v) like 'product aware%' then 'Product'
    when upper(btrim(v))='MA' or lower(v) like 'most%aware%'    then 'Most aware'
    else v end;
$$;

-- BEP por producto (del marca.config.json). Solo para el profit.
create or replace function bz_bep(v text) returns numeric language sql immutable as $$
  select case
    when lower(v) like '%canela spain%' then 1.44
    when lower(v) like '%canela mexico%' or lower(v) like '%canela mex%' or lower(v) like '%marca3 mx%' or lower(v) like '%natives mx%' then 1.37
    when lower(v) like '%canela usa%' then 1.46
    else 1.42 end;
$$;

create or replace view bz_ads_daily as
select p.snapshot_date as dia, r.producto, r.campana, r.batch, r.variant, r.concepto,
       r.nivel_conciencia, r.angulo, r.variable_mensaje, r.guion, r.contenido_visual,
       r.tipo_destino, r.destino_url, r.tipo_ad, r.estado, r.ad_name, r.ad_id,
       p.spend_clp, p.impressions, p.ctr, p.purchases, p.roas, p.adds_to_cart,
       p.cpa_clp, p.cpc_clp, p.cpm_clp, p.frequency, p.clicks, p.reach,
       r.formato, p.v3s, p.thruplay, p.p25, p.p50, p.p75, p.p100, p.link_clicks,
       r.valencia, r.emocion
from bz_ad_perf p
join bz_creative_registry r on r.ad_id = p.ad_id;

-- ============================================================
-- GROWTH GUIDE · 1 fila = 1 ad = 1 apuesta
-- ============================================================
create or replace view bz_growth_guide as
with perf as (
  select ad_id, sum(spend_clp) as gasto,
    sum(spend_clp*coalesce(roas,0)) as facturacion,
    sum(purchases) as compras, max(coalesce(bep_roas,0)) as bep_raw,
    min(snapshot_date) as primer_dia, max(snapshot_date) as ultimo_dia,
    count(distinct snapshot_date) filter (where spend_clp > 0) as dias_con_gasto,
    max(snapshot_date) filter (where spend_clp > 0) as ultimo_dia_con_gasto
  from bz_ad_perf group by ad_id
),
calc as (
  select r.*,
    rav.nombre as avatar_research, rav.codigo as avatar_codigo,
    rav.compliance_flag as avatar_compliance,
    rde.texto as deseo_research, ran.nombre as angulo_research,
    (r.ad_id is null) as es_brief,
    coalesce(pf.gasto,0) as gasto, coalesce(pf.facturacion,0) as facturacion,
    coalesce(pf.compras,0) as compras,
    pf.primer_dia, pf.ultimo_dia, pf.ultimo_dia_con_gasto,
    coalesce(pf.dias_con_gasto,0) as dias_con_gasto,
    case when r.ad_id is null then null
         else greatest(0, (current_date - coalesce(r.created_time::date, pf.primer_dia, current_date))) end as dias_vida,
    case when pf.ultimo_dia_con_gasto is null then null
         else (current_date - pf.ultimo_dia_con_gasto) end as dias_sin_gastar,
    case when coalesce(pf.gasto,0)>0 then round(coalesce(pf.facturacion,0)/pf.gasto,2) end as roas,
    case when coalesce(pf.bep_raw,0)>0 then pf.bep_raw else bz_bep(r.producto) end as bep
  from bz_creative_registry r
  left join bz_research_avatares rav on rav.id = r.avatar_id
  left join bz_research_deseos   rde on rde.id = r.deseo_id
  left join bz_research_angulos  ran on ran.id = r.angulo_id
  left join perf pf on pf.ad_id = r.ad_id
),
v as (
  select c.*,
    2.0::numeric as roas_winning,
    3 as dias_revisar, 7 as dias_veredicto,
    case when c.gasto>0 then round(c.facturacion/nullif(c.bep,0) - c.gasto) end as profit,
    case
      when c.es_brief                             then 'Brief'
      when c.dias_vida < 3            then 'Ramp'
      when c.dias_vida < 7       then 'En revisión'
      when coalesce(c.roas,0) >= 2.0 then 'Winning'
      else                                             'Losing'   -- incluye "no gasto"
    end as veredicto_auto
  from calc c
)
select v.*,
  coalesce(
    case when v.es_brief then 'Brief' end,
    case when v.veredicto_auto in ('Ramp','En revisión') then v.veredicto_auto end,
    v.veredicto_manual,
    v.veredicto_auto
  ) as veredicto,
  (v.veredicto_manual is not null and not v.es_brief
   and v.veredicto_auto not in ('Ramp','En revisión'))              as veredicto_es_override,
  (not v.es_brief and v.dias_vida >= 3 and v.gasto = 0)  as no_gasto,
  (not v.es_brief and v.dias_vida >= 3
   and (v.funcionamiento is null or btrim(v.funcionamiento)=''))     as toca_revisar,
  (not v.es_brief and v.dias_vida >= 7
   and (v.funcionamiento is null or btrim(v.funcionamiento)=''))     as revision_atrasada,
  (v.apuesta is null or btrim(v.apuesta)='')                         as sin_apuesta_equipo,
  (v.apuesta_claude is null or btrim(v.apuesta_claude)='')           as sin_apuesta_claude,
  (v.funcionamiento is null or btrim(v.funcionamiento)='')           as sin_func_equipo,
  (v.funcionamiento_claude is null or btrim(v.funcionamiento_claude)='') as sin_func_claude,
  (not v.es_brief and v.dias_vida >= 3)                  as toca_explicar_funcionamiento,
  (v.avatar_id is null)                                              as sin_research,
  v.id as registry_id
from v;

-- ============================================================
-- ADSETS · donde el algoritmo reparte la plata y donde vive la regla de las 72h.
-- Un adset con 3 ads donde solo 1 gasta esta VIVO: mirarlo por ad daria 2 falsos
-- positivos para apagar.
-- ============================================================
create or replace view bz_adsets as
select
  g.adset_id,
  coalesce(max(g.adset_name), '(sin nombre)') as adset_name,
  case when bool_or(g.ad_status='ACTIVE') then 'ACTIVE'
       when bool_or(g.ad_status='ADSET_PAUSED') then 'ADSET_PAUSED'
       else max(g.ad_status) end              as adset_status,
  bz_norm_prod(max(g.producto))      as producto,
  max(g.campaign_id) as campaign_id, max(g.campana) as campana,
  count(*) as n_ads,
  count(*) filter (where g.ad_status='ACTIVE') as n_ads_activos,
  sum(g.gasto) as gasto, sum(g.facturacion) as facturacion,
  sum(g.compras) as compras, sum(g.profit) as profit,
  round(sum(g.facturacion)/nullif(sum(g.gasto),0), 2) as roas,
  max(g.bep) as bep, max(g.dias_vida) as dias_vida,
  min(g.dias_sin_gastar) as dias_sin_gastar,   -- vive si ALGUNO de sus ads gasta
  max(g.dias_con_gasto) as dias_con_gasto,
  case when max(g.dias_vida) < 3 then 'Ramp'
       when max(g.dias_vida) < 7 then 'En revisión'
       when coalesce(sum(g.facturacion)/nullif(sum(g.gasto),0),0) >= 2.0 then 'Winning'
       else 'Losing' end                      as veredicto,
  count(*) filter (where not g.sin_apuesta_equipo)  as ads_con_apuesta,
  count(*) filter (where not g.sin_func_equipo)     as ads_con_func,
  count(*) filter (where g.toca_revisar)            as ads_toca_revisar,
  count(*) filter (where g.revision_atrasada)       as ads_atrasados,
  count(*) filter (where g.toca_explicar_funcionamiento) as ads_toca_explicar,
  count(*) filter (where g.veredicto='Winning')     as ads_winning,
  count(*) filter (where g.no_gasto)                as ads_sin_gasto,
  count(*) filter (where not g.sin_research)        as ads_con_research
from bz_growth_guide g
where not g.es_brief and g.adset_id is not null
group by g.adset_id;

-- ============================================================
-- HIT RATE · Winning / ads ya juzgados (7+ dias).
-- Los que estan en Ramp o En revision no ensucian el numero: aun no se decidieron.
-- ============================================================
create or replace view bz_hit_rate as
with base as (select * from bz_growth_guide where not es_brief),
d as (
  select 'Global'::text as dimension, 'Todos'::text as valor, * from base
  union all select 'Producto',    bz_norm_prod(producto),           * from base
  union all select 'Campaña',     coalesce(campana,'(sin campaña)'),         * from base
  union all select 'Avatar',      coalesce(avatar_research,'(sin research)'),* from base
  union all select 'Awareness',   bz_norm_con(nivel_conciencia),    * from base
  union all select 'Mass Desire', coalesce(deseo_research,'(sin research)'), * from base
  union all select 'Ángulo research', coalesce(angulo_research,'(sin research)'), * from base
  union all select 'Ángulo (texto)', coalesce(angulo,'(sin mapear)'),        * from base
  union all select 'Tipo de Ad',  coalesce(tipo_ad,'(sin mapear)'),          * from base
  union all select 'Formato',     coalesce(formato,'(sin mapear)'),          * from base
  union all select 'Emoción',     coalesce(emocion,'(sin mapear)'),          * from base
  union all select 'Valencia',    coalesce(valencia,'(sin mapear)'),         * from base
  union all select 'Batch',       coalesce(batch,'(sin mapear)'),            * from base
  union all select 'Destino',     coalesce(tipo_destino,'(sin mapear)'),     * from base
  union all select 'Origen creativo', coalesce(tipo_creacion,'(sin mapear)'), * from base
)
select dimension, valor,
  count(*) as ads_lanzados,
  count(*) filter (where veredicto in ('Winning','Losing')) as ads_juzgados,
  count(*) filter (where veredicto = 'Ramp')        as en_ramp,
  count(*) filter (where veredicto = 'En revisión') as en_revision,
  count(*) filter (where veredicto = 'Winning')     as winning,
  count(*) filter (where veredicto = 'Losing')      as losing,
  count(*) filter (where no_gasto)                  as sin_gasto,
  round(count(*) filter (where veredicto='Winning')::numeric
        / nullif(count(*) filter (where veredicto in ('Winning','Losing')),0), 4) as hit_rate,
  case when count(*) filter (where veredicto='Winning') > 0
       then round(count(*) filter (where veredicto in ('Winning','Losing'))::numeric
                  / count(*) filter (where veredicto='Winning'), 1) end as lanzar_para_1_ganador,
  round(count(*) filter (where no_gasto)::numeric
        / nullif(count(*) filter (where veredicto='Losing'),0), 4) as losing_por_no_gastar,
  sum(gasto) as gasto, sum(facturacion) as facturacion, sum(profit) as profit,
  round(sum(facturacion)/nullif(sum(gasto),0),2) as roas,
  count(*) filter (where not sin_apuesta_equipo) as con_apuesta_equipo,
  round(count(*) filter (where not sin_apuesta_equipo)::numeric/nullif(count(*),0),4) as cobertura_apuesta_equipo,
  count(*) filter (where not sin_apuesta_claude) as con_apuesta_claude,
  count(*) filter (where toca_revisar)      as toca_revisar,
  count(*) filter (where revision_atrasada) as atrasados,
  count(*) filter (where toca_explicar_funcionamiento) as toca_explicar,
  count(*) filter (where toca_explicar_funcionamiento and not sin_func_equipo) as con_func_equipo,
  round(count(*) filter (where toca_explicar_funcionamiento and not sin_func_equipo)::numeric
        /nullif(count(*) filter (where toca_explicar_funcionamiento),0),4) as cobertura_func_equipo,
  count(*) filter (where toca_explicar_funcionamiento and not sin_func_claude) as con_func_claude,
  count(*) filter (where not sin_research) as con_research
from d group by dimension, valor having count(*)>0
order by dimension, hit_rate desc nulls last, ads_lanzados desc;

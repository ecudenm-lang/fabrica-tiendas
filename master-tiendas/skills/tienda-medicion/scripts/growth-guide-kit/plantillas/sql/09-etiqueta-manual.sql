-- 09 · etiqueta Evolve editable a mano (30-sep-2026). Generado por scripts/_etiqueta_manual.py
alter table public.gg_creative_registry add column if not exists etiqueta_manual text;
alter table public.gg_creative_registry drop constraint if exists gg_creative_registry_etiqueta_manual_check;
alter table public.gg_creative_registry add constraint gg_creative_registry_etiqueta_manual_check
  check (etiqueta_manual is null or etiqueta_manual = any (array['breakthrough','spend_winner','kpi_winner','loser']));
grant update (etiqueta_manual) on public.gg_creative_registry to anon, authenticated;
create or replace view public.gg_gg_v2 as
 WITH cfg AS (
         SELECT ( SELECT gg_account_config.value::numeric AS value
                   FROM gg_account_config
                  WHERE gg_account_config.key = 'umbral_spend_winner_pct'::text) AS umbral,
            ( SELECT gg_account_config.value::numeric AS value
                   FROM gg_account_config
                  WHERE gg_account_config.key = 'crecimiento_breakthrough_pct'::text) AS crec,
            ( SELECT gg_account_config.value::integer AS value
                   FROM gg_account_config
                  WHERE gg_account_config.key = 'dias_ramp'::text) AS dias_ramp,
            ( SELECT gg_account_config.value::integer AS value
                   FROM gg_account_config
                  WHERE gg_account_config.key = 'dias_etiqueta'::text) AS dias_eti,
            ( SELECT gg_account_config.value::numeric AS value
                   FROM gg_account_config
                  WHERE gg_account_config.key = 'gasto_minimo_significativo_pct'::text) AS min_sig
        ), base AS (
         SELECT r.id AS registry_id,
            r.ad_id,
            r.ad_name,
            r.campaign_id,
            r.campana,
            r.adset_id,
            r.adset_name,
            r.producto,
            r.archivado,
            r.batch_id,
            r.ad_type,
            r.parent_ad_id,
            r.iteration_n,
            r.avatar_id,
            r.deseo_id,
            r.angulo_id,
            r.nivel_conciencia,
            r.formato,
            r.tipo_destino,
            r.destino_url,
            r.ad_status,
            r.bof_por_diseno,
            r.veredicto_manual,
            r.etiqueta_manual,
            r.apuesta,
            r.funcionamiento,
            r.learnings,
            r.thumb_url,
            r.preview_url,
            r.hook_verbatim,
            COALESCE(r.fecha_lanzamiento, r.created_time::date, ( SELECT min(p.snapshot_date) AS min
                   FROM gg_ad_perf p
                  WHERE p.ad_id = r.ad_id)) AS lanzo
           FROM gg_creative_registry r
          WHERE r.ad_id IS NOT NULL
        ), ad7 AS (
         SELECT b_1.ad_id,
            sum(p.spend_clp) AS gasto_d7,
            sum(p.spend_clp * COALESCE(p.roas, 0::numeric)) AS fact_d7,
            sum(p.purchases) AS compras_d7,
            sum(p.purchases_7dc) AS compras_7dc_d7,
            sum(p.landing_page_views) AS lpv_d7,
            sum(p.link_clicks) AS clicks_d7,
            max(p.frequency) AS freq_max
           FROM base b_1
             JOIN gg_ad_perf p ON p.ad_id = b_1.ad_id AND p.snapshot_date >= b_1.lanzo AND p.snapshot_date <= (b_1.lanzo + 6)
          GROUP BY b_1.ad_id
        ), camp_day AS (
         SELECT p.campaign_id,
            p.snapshot_date,
            sum(p.spend_clp) AS g,
            sum(p.spend_clp * COALESCE(p.roas, 0::numeric)) AS f
           FROM gg_ad_perf p
          WHERE (p.campaign_id IN ( SELECT DISTINCT base.campaign_id
                   FROM base))
          GROUP BY p.campaign_id, p.snapshot_date
        ), camp7 AS (
         SELECT b_1.ad_id,
            sum(cd.g) AS camp_gasto_d7,
            sum(cd.f) AS camp_fact_d7
           FROM base b_1
             JOIN camp_day cd ON cd.campaign_id = b_1.campaign_id AND cd.snapshot_date >= b_1.lanzo AND cd.snapshot_date <= (b_1.lanzo + 6)
          GROUP BY b_1.ad_id
        ), camp14 AS (
         SELECT b_1.ad_id,
            sum(cd.g) AS camp_gasto_w2
           FROM base b_1
             JOIN camp_day cd ON cd.campaign_id = b_1.campaign_id AND cd.snapshot_date >= (b_1.lanzo + 7) AND cd.snapshot_date <= (b_1.lanzo + 13)
          GROUP BY b_1.ad_id
        ), tot AS (
         SELECT b_1.ad_id,
            sum(p.spend_clp) AS gasto_total,
            sum(p.spend_clp * COALESCE(p.roas, 0::numeric)) AS fact_total,
            sum(p.purchases) AS compras_total,
            max(p.snapshot_date) FILTER (WHERE p.spend_clp > 0::numeric) AS ultimo_dia_con_gasto
           FROM base b_1
             JOIN gg_ad_perf p ON p.ad_id = b_1.ad_id
          GROUP BY b_1.ad_id
        )
 SELECT b.registry_id,
    b.ad_id,
    b.ad_name,
    b.campaign_id,
    b.campana,
    b.adset_id,
    b.adset_name,
    b.producto,
    b.archivado,
    b.batch_id,
    b.ad_type,
    b.parent_ad_id,
    b.iteration_n,
    b.avatar_id,
    b.deseo_id,
    b.angulo_id,
    b.nivel_conciencia,
    b.formato,
    b.tipo_destino,
    b.destino_url,
    b.ad_status,
    b.bof_por_diseno,
    b.veredicto_manual,
    b.apuesta,
    b.funcionamiento,
    b.learnings,
    b.thumb_url,
    b.preview_url,
    b.hook_verbatim,
    b.lanzo,
    kc.breakeven_roas,
    kc.scaling_roas,
    kc.roas_objetivo,
    CURRENT_DATE - b.lanzo AS dias_vida,
    COALESCE(a.gasto_d7, 0::numeric) AS gasto_d7,
    COALESCE(a.compras_d7, 0::bigint) AS compras_d7,
        CASE
            WHEN COALESCE(a.gasto_d7, 0::numeric) > 0::numeric THEN round(a.fact_d7 / a.gasto_d7, 2)
            ELSE NULL::numeric
        END AS roas_d7,
    c.camp_gasto_d7,
        CASE
            WHEN COALESCE(c.camp_gasto_d7, 0::numeric) > 0::numeric THEN round(c.camp_fact_d7 / c.camp_gasto_d7, 2)
            ELSE NULL::numeric
        END AS roas_camp_d7,
        CASE
            WHEN COALESCE(c.camp_gasto_d7, 0::numeric) > 0::numeric THEN round(COALESCE(a.gasto_d7, 0::numeric) / c.camp_gasto_d7, 4)
            ELSE NULL::numeric
        END AS pct_spend_d7,
        CASE
            WHEN COALESCE(c.camp_gasto_d7, 0::numeric) > 0::numeric AND w2.camp_gasto_w2 IS NOT NULL AND CURRENT_DATE > (b.lanzo + 13) THEN round(w2.camp_gasto_w2 / NULLIF(c.camp_gasto_d7, 0::numeric) - 1::numeric, 3)
            ELSE NULL::numeric
        END AS crecimiento_campana,
    COALESCE(t.gasto_total, 0::numeric) AS gasto_total,
        CASE
            WHEN COALESCE(t.gasto_total, 0::numeric) > 0::numeric THEN round(t.fact_total / t.gasto_total, 2)
            ELSE NULL::numeric
        END AS roas_total,
    COALESCE(t.compras_total, 0::bigint) AS compras_total,
    t.ultimo_dia_con_gasto,
    a.compras_7dc_d7,
    a.lpv_d7,
    a.clicks_d7,
    a.freq_max,
        CASE
            WHEN COALESCE(a.clicks_d7, 0::bigint) > 0 THEN round(COALESCE(a.lpv_d7, 0::bigint)::numeric / a.clicks_d7::numeric, 3)
            ELSE NULL::numeric
        END AS pct_clics_reales,
    COALESCE(a.gasto_d7, 0::numeric) > 0::numeric AND COALESCE(c.camp_gasto_d7, 0::numeric) > 0::numeric AND (a.gasto_d7 / c.camp_gasto_d7) >= cfg.umbral AS spend_significativo,
        CASE
            WHEN COALESCE(a.gasto_d7, 0::numeric) > 0::numeric THEN (a.fact_d7 / a.gasto_d7) >= COALESCE(NULLIF(c.camp_fact_d7 / NULLIF(c.camp_gasto_d7, 0::numeric), 0::numeric), kc.roas_objetivo, 2.0)
            ELSE false
        END AS kpi_ok,
        CASE
            WHEN b.lanzo IS NULL THEN 'sin_datos'::text
            WHEN (CURRENT_DATE - b.lanzo) < cfg.dias_ramp THEN 'ramp'::text
            WHEN (CURRENT_DATE - b.lanzo) < cfg.dias_eti THEN 'lectura_temprana'::text
            WHEN COALESCE(a.gasto_d7, 0::numeric) = 0::numeric OR COALESCE(c.camp_gasto_d7, 0::numeric) = 0::numeric THEN 'loser'::text
            WHEN (a.gasto_d7 / c.camp_gasto_d7) >= cfg.umbral AND (a.fact_d7 / NULLIF(a.gasto_d7, 0::numeric)) >= COALESCE(NULLIF(c.camp_fact_d7 / NULLIF(c.camp_gasto_d7, 0::numeric), 0::numeric), kc.roas_objetivo, 2.0) AND COALESCE(w2.camp_gasto_w2 / NULLIF(c.camp_gasto_d7, 0::numeric) - 1::numeric, '-1'::integer::numeric) >= cfg.crec THEN 'breakthrough'::text
            WHEN (a.gasto_d7 / c.camp_gasto_d7) >= cfg.umbral AND (a.fact_d7 / NULLIF(a.gasto_d7, 0::numeric)) >= COALESCE(NULLIF(c.camp_fact_d7 / NULLIF(c.camp_gasto_d7, 0::numeric), 0::numeric), kc.roas_objetivo, 2.0) THEN 'spend_winner'::text
            WHEN (a.gasto_d7 / c.camp_gasto_d7) >= cfg.umbral THEN 'spend_winner'::text
            WHEN (a.fact_d7 / NULLIF(a.gasto_d7, 0::numeric)) >= COALESCE(NULLIF(c.camp_fact_d7 / NULLIF(c.camp_gasto_d7, 0::numeric), 0::numeric), kc.roas_objetivo, 2.0) THEN 'kpi_winner'::text
            ELSE 'loser'::text
        END AS etiqueta_auto,
    COALESCE(a.gasto_d7, 0::numeric) > 0::numeric AND COALESCE(c.camp_gasto_d7, 0::numeric) > 0::numeric AND (a.gasto_d7 / c.camp_gasto_d7) >= cfg.umbral AND (a.fact_d7 / a.gasto_d7) >= COALESCE(NULLIF(c.camp_fact_d7 / NULLIF(c.camp_gasto_d7, 0::numeric), 0::numeric), kc.roas_objetivo, 2.0) AND COALESCE(w2.camp_gasto_w2 / NULLIF(c.camp_gasto_d7, 0::numeric) - 1::numeric, '-1'::integer::numeric) < cfg.crec AS posible_breakthrough,
    COALESCE(c.camp_gasto_d7, 0::numeric) > 0::numeric AND (COALESCE(a.gasto_d7, 0::numeric) / c.camp_gasto_d7) >= cfg.min_sig AS data_confiable,
    COALESCE(b.etiqueta_manual,
        CASE
            WHEN b.lanzo IS NULL THEN 'sin_datos'::text
            WHEN (CURRENT_DATE - b.lanzo) < cfg.dias_ramp THEN 'ramp'::text
            WHEN (CURRENT_DATE - b.lanzo) < cfg.dias_eti THEN 'lectura_temprana'::text
            WHEN COALESCE(a.gasto_d7, 0::numeric) = 0::numeric OR COALESCE(c.camp_gasto_d7, 0::numeric) = 0::numeric THEN 'loser'::text
            WHEN (a.gasto_d7 / c.camp_gasto_d7) >= cfg.umbral AND (a.fact_d7 / NULLIF(a.gasto_d7, 0::numeric)) >= COALESCE(NULLIF(c.camp_fact_d7 / NULLIF(c.camp_gasto_d7, 0::numeric), 0::numeric), kc.roas_objetivo, 2.0) AND COALESCE(w2.camp_gasto_w2 / NULLIF(c.camp_gasto_d7, 0::numeric) - 1::numeric, '-1'::integer::numeric) >= cfg.crec THEN 'breakthrough'::text
            WHEN (a.gasto_d7 / c.camp_gasto_d7) >= cfg.umbral THEN 'spend_winner'::text
            WHEN (a.fact_d7 / NULLIF(a.gasto_d7, 0::numeric)) >= COALESCE(NULLIF(c.camp_fact_d7 / NULLIF(c.camp_gasto_d7, 0::numeric), 0::numeric), kc.roas_objetivo, 2.0) THEN 'kpi_winner'::text
            ELSE 'loser'::text
        END) AS etiqueta_final,
    b.etiqueta_manual IS NOT NULL AS etiqueta_es_manual
   FROM base b
     CROSS JOIN cfg
     LEFT JOIN ad7 a ON a.ad_id = b.ad_id
     LEFT JOIN camp7 c ON c.ad_id = b.ad_id
     LEFT JOIN camp14 w2 ON w2.ad_id = b.ad_id
     LEFT JOIN tot t ON t.ad_id = b.ad_id
     LEFT JOIN gg_kpi_config kc ON kc.producto = b.producto;

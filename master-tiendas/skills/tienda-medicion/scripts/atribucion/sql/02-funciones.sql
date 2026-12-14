-- Clasificación de canal, asignación a batch/campaña y la RPC que lee la web.

-- Canal de UNA visita (la última o la primera). «Meta (anuncios)» = utm de anuncio o fbclid.
create or replace function public.vt_canal(src text, med text, camp text, cont text, land text, ref text, hay boolean)
returns text language sql immutable as $$
  select case
    when not coalesce(hay, false) then 'Sin dato'
    when lower(coalesce(src,'')) like '%klaviyo%' or coalesce(land,'') ilike '%klaviyo%' or coalesce(land,'') ilike '%\_kx=%'
         or lower(coalesce(med,'')) in ('email','sms') then 'Klaviyo (email/SMS)'
    when (lower(coalesce(src,'')) in ('facebook','fb','ig','instagram','meta')
          and (lower(coalesce(med,'')) in ('paid','cpc','ppc','paid_social') or coalesce(camp,'') ~ '^\d{6,}$'
               or coalesce(camp,'') ilike 'marca2\_b%' or coalesce(cont,'') ~ '^\d{10,}$'))
         or coalesce(land,'') ilike '%fbclid=%' then 'Meta (anuncios)'
    when lower(coalesce(src,'')) in ('facebook','fb','ig','instagram','meta') or coalesce(ref,'') ~* '(facebook|instagram)\.com'
         then 'Facebook/Instagram orgánico'
    when lower(coalesce(src,'')) like '%google%' or coalesce(land,'') ~* '(gclid|gbraid|wbraid)=' or coalesce(ref,'') ilike '%google.%'
         then 'Google'
    when lower(coalesce(src,'')) like '%whatsapp%' or coalesce(ref,'') ~* '(whatsapp|wa\.me)' then 'WhatsApp'
    when lower(coalesce(src,'')) like '%tiktok%' or coalesce(ref,'') ilike '%tiktok%' then 'TikTok'
    when coalesce(ref,'') ~* '(bing|yahoo|duckduckgo|ecosia)\.' then 'Otros buscadores'
    when coalesce(src,'') <> '' then 'Otro: ' || lower(src)
    when coalesce(ref,'') ilike '%ejemplo.com%' then 'Sin origen (interno)'
    when coalesce(ref,'') <> '' then 'Referido: ' || regexp_replace(regexp_replace(ref, '^https?://(www\.)?', ''), '/.*$', '')
    else 'Directo' end
$$;

-- Un adset por fila (desde la ficha de anuncios de la Growth Guide): batch, campaña, nombre, fecha.
create or replace view public.vt_attr_adsets as
select distinct on (adset_id)
  adset_id, adset_name, campaign_id, campana,
  coalesce(nullif(substring(batch from '\d+'), ''), substring(adset_name from '(?i)batch\s*#?\s*(\d+)'))::int as batch_n,
  min(created_time) over (partition by adset_id) as lanzado
from public.vt_creative_registry
where adset_id is not null
order by adset_id, created_time desc;

-- Llave de batch: número + campaña (los números viejos se repiten entre campañas); sin número, el adset.
create or replace function public.bk(batch_n int, adset_id text, campaign_id text)
returns text language sql immutable as $$
  select case when batch_n is not null then 'b' || batch_n || '@' || coalesce(campaign_id, '?')
              when adset_id is not null then 'a' || adset_id else null end
$$;

-- La RPC: solo con clave (hash bcrypt en vt_secrets.attr_clave_hash). Devuelve todo lo que pinta la web.
create or replace function public.vt_attr_datos(clave text, desde date, hasta date)
returns jsonb language plpgsql stable security definer set search_path = public, extensions as $$
declare h text; fx numeric; res jsonb;
begin
  select value into h from vt_secrets where key = 'attr_clave_hash';
  if h is null or clave is null or crypt(clave, h) <> h then
    perform pg_sleep(1);
    raise exception 'clave incorrecta' using errcode = '28P01';
  end if;
  select fx_clp_usd into fx from vt_attr_config where id = 1;

  with ads as (   -- anuncio → adset
    select distinct on (ad_id) ad_id, adset_id from vt_creative_registry where ad_id is not null and adset_id is not null
    order by ad_id, created_time desc
  ), aset as (select * from vt_attr_adsets),
  o as (
    select o.*,
      vt_canal(l_source, l_medium, l_campaign, l_content, l_landing, l_ref, hay_visita) as canal_l,
      vt_canal(f_source, f_medium, f_campaign, f_content, f_landing, f_ref, hay_visita) as canal_f
    from vt_orders o where o.dia between desde and hasta and not o.cancelado
  ),
  -- asignación de la ÚLTIMA visita: adset por utm_term → anuncio por utm_content → batch por marca2_bNNN → campaña por id
  r as (
    select o.*,
      coalesce(a1.adset_id, a2.adset_id) as adset_id,
      coalesce(a1.batch_n, a2.batch_n, nullif(substring(o.l_campaign from '^marca2_b(\d+)'), '')::int) as batch_n,
      coalesce(a1.campaign_id, a2.campaign_id, case when o.l_campaign ~ '^\d{6,}$' then o.l_campaign end) as campaign_id,
      -- y de la PRIMERA (para las «asistidas»: entró por Meta y cerró por otro canal)
      coalesce(b1.batch_n, b2.batch_n, nullif(substring(o.f_campaign from '^marca2_b(\d+)'), '')::int) as batch_f,
      coalesce(b1.campaign_id, b2.campaign_id, case when o.f_campaign ~ '^\d{6,}$' then o.f_campaign end) as campaign_f,
      coalesce(b1.adset_id, b2.adset_id) as adset_f
    from o
    left join aset a1 on a1.adset_id = o.l_term
    left join ads d1 on d1.ad_id = o.l_content left join aset a2 on a2.adset_id = d1.adset_id
    left join aset b1 on b1.adset_id = o.f_term
    left join ads d2 on d2.ad_id = o.f_content left join aset b2 on b2.adset_id = d2.adset_id
  ),
  r2 as (   -- si solo se sabe el batch (marca2_bNNN sin ids), la campaña sale del adset más nuevo de ese batch
    select r.*,
      coalesce(r.campaign_id, (select x.campaign_id from aset x where x.batch_n = r.batch_n order by x.lanzado desc limit 1)) as camp_l,
      coalesce(r.campaign_f, (select x.campaign_id from aset x where x.batch_n = r.batch_f order by x.lanzado desc limit 1)) as camp_f
    from r
  ),
  meta_l as (select * from r2 where canal_l = 'Meta (anuncios)'),
  asis as (select * from r2 where canal_l <> 'Meta (anuncios)' and canal_f = 'Meta (anuncios)'),
  gasto as (   -- gasto y compras que dice Meta, por anuncio y día, llevado a adset/batch/campaña
    select p.snapshot_date as dia, p.campaign_id, p.campaign_label, s.adset_id, s.batch_n,
           sum(p.spend_clp) as gasto, sum(p.purchases) as compras_meta
    from vt_ad_perf p
    left join ads d on d.ad_id = p.ad_id left join aset s on s.adset_id = d.adset_id
    where p.snapshot_date between desde and hasta and p.account_id like '%1234567890123456%'
    group by 1, 2, 3, 4, 5
  )
  select jsonb_build_object(
    'desde', desde, 'hasta', hasta, 'fx', fx,
    'status', (select to_jsonb(s) from vt_attr_status s where id = 1),
    'total', (select jsonb_build_object('pedidos', count(*), 'ingresos', coalesce(sum(total_clp), 0),
                                        'early', count(*) filter (where early)) from o),
    'canales', (select coalesce(jsonb_agg(c order by c.pedidos desc), '[]') from (
        select canal_l as canal, count(*) as pedidos, sum(total_clp) as ingresos,
               count(*) filter (where canal_f = 'Meta (anuncios)' and canal_l <> 'Meta (anuncios)') as entro_por_meta,
               count(*) filter (where early) as early
        from o group by 1) c),
    'meta', jsonb_build_object(
        'gasto', (select coalesce(sum(gasto), 0) from gasto),
        'compras_meta', (select coalesce(sum(compras_meta), 0) from gasto),
        'reales', (select count(*) from meta_l), 'ingresos_reales', (select coalesce(sum(total_clp), 0) from meta_l),
        'nuevos', (select count(*) from meta_l where coalesce(cliente_pedidos, 1) <= 1),
        'asistidas', (select count(*) from asis), 'ingresos_asistidas', (select coalesce(sum(total_clp), 0) from asis),
        'sin_asignar', (select count(*) from meta_l where batch_n is null and camp_l is null)),
    'campanas', (select coalesce(jsonb_agg(x order by x.gasto desc nulls last), '[]') from (
        select c.campaign_id, coalesce(max(g.campaign_label), max(a.campana), c.campaign_id) as nombre,
               coalesce(max(g.gasto), 0) as gasto, coalesce(max(g.compras_meta), 0) as compras_meta,
               coalesce(max(l.n), 0) as reales, coalesce(max(l.ing), 0) as ingresos, coalesce(max(f.n), 0) as asistidas
        from (select campaign_id from gasto union select camp_l from meta_l union select camp_f from asis) c
        left join (select campaign_id, max(campaign_label) campaign_label, sum(gasto) gasto, sum(compras_meta) compras_meta from gasto group by 1) g using (campaign_id)
        left join (select camp_l as campaign_id, count(*) n, sum(total_clp) ing from meta_l group by 1) l using (campaign_id)
        left join (select camp_f as campaign_id, count(*) n from asis group by 1) f using (campaign_id)
        left join (select distinct on (campaign_id) campaign_id, campana from aset) a using (campaign_id)
        where c.campaign_id is not null
        group by c.campaign_id) x),
    'batches', (select coalesce(jsonb_agg(x order by x.gasto desc nulls last), '[]') from (
        select k.k, max(k.batch_n) as batch_n, max(k.campaign_id) as campaign_id,
               coalesce(case when max(k.batch_n) is not null then 'Batch #' || max(k.batch_n) end, max(i.adset_name), k.k) as nombre,
               max(i.campana) as campanas, max(i.concepto) as concepto, min(i.lanzado) as lanzado,
               coalesce(sum(k.gasto), 0) as gasto, coalesce(sum(k.compras_meta), 0) as compras_meta,
               coalesce(max(l.n), 0) as reales, coalesce(max(l.ing), 0) as ingresos,
               coalesce(max(l.nuevos), 0) as nuevos, coalesce(max(f.n), 0) as asistidas
        from (
          select bk(batch_n, adset_id, campaign_id) as k, batch_n, adset_id, campaign_id, gasto, compras_meta from gasto
          union all select bk(batch_n, adset_id, camp_l), batch_n, adset_id, camp_l, 0, 0 from meta_l
            where batch_n is not null or adset_id is not null
          union all select bk(batch_f, adset_f, camp_f), batch_f, adset_f, camp_f, 0, 0 from asis
            where batch_f is not null or adset_f is not null
        ) k
        left join (select bk(batch_n, adset_id, camp_l) k, count(*) n, sum(total_clp) ing,
                          count(*) filter (where coalesce(cliente_pedidos, 1) <= 1) nuevos
                   from meta_l where batch_n is not null or adset_id is not null group by 1) l on l.k = k.k
        left join (select bk(batch_f, adset_f, camp_f) k, count(*) n from asis
                   where batch_f is not null or adset_f is not null group by 1) f on f.k = k.k
        left join (select bk(batch_n, adset_id, campaign_id) k, max(campana) campana, max(adset_name) adset_name,
                          max(regexp_replace(adset_name, '^.*?\|\s*', '')) concepto, min(lanzado) lanzado
                   from aset group by 1) i on i.k = k.k
        group by k.k) x),
    'dias', (select coalesce(jsonb_agg(x order by x.dia), '[]') from (
        select d.dia::date as dia, coalesce(t.n, 0) as pedidos, coalesce(t.ing, 0) as ingresos, coalesce(m.n, 0) as meta_real,
               coalesce(g.c, 0) as meta_dice, coalesce(g.s, 0) as gasto
        from generate_series(desde, hasta, interval '1 day') d(dia)
        left join (select dia, count(*) n, sum(total_clp) ing from o group by 1) t on t.dia = d.dia
        left join (select dia, count(*) n from meta_l group by 1) m on m.dia = d.dia
        left join (select dia, sum(compras_meta) c, sum(gasto) s from gasto group by 1) g on g.dia = d.dia) x)
  ) into res;
  return res;
end $$;
revoke all on function public.vt_attr_datos(text, date, date) from public;
grant execute on function public.vt_attr_datos(text, date, date) to anon, authenticated, service_role;

-- Botón «Actualizar ahora»: dispara la edge (máx. 1 cada 2 min), con la misma clave.
create or replace function public.vt_attr_sincronizar(clave text)
returns jsonb language plpgsql volatile security definer set search_path = public, extensions as $$
declare h text; ult timestamptz;
begin
  select value into h from vt_secrets where key = 'attr_clave_hash';
  if h is null or clave is null or crypt(clave, h) <> h then
    perform pg_sleep(1); raise exception 'clave incorrecta' using errcode = '28P01';
  end if;
  select ultimo_manual into ult from vt_attr_status where id = 1;
  if ult is not null and ult > now() - interval '2 minutes' then
    return jsonb_build_object('ok', false, 'motivo', 'espera', 'desde', ult);
  end if;
  update vt_attr_status set ultimo_manual = now() where id = 1;
  perform net.http_post(
    url := 'https://PROYECTO.supabase.co/functions/v1/vt-orders',
    headers := jsonb_build_object('Content-Type', 'application/json',
      'x-sync-secret', (select value from vt_secrets where key = 'sync_secret')),
    body := '{"dias": 2}'::jsonb, timeout_milliseconds := 150000);
  return jsonb_build_object('ok', true);
end $$;
revoke all on function public.vt_attr_sincronizar(text) from public;
grant execute on function public.vt_attr_sincronizar(text) to anon, authenticated, service_role;

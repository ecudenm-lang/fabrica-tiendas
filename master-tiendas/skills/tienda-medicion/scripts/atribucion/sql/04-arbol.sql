-- Árbol tipo Ads Manager: campaña → adset → anuncio, con atribución real (07-oct).

-- Resuelve UNA visita a (campaña, adset, anuncio) con la ficha de anuncios de la Growth Guide.
-- Orden: anuncio por utm_content numérico → adset por utm_term → anuncio dentro del adset por «vid1/img2» (primer token del nombre)
--        → si solo hay marca2_bNNN: el adset de ese batch (el más nuevo) → campaña por utm_campaign numérico.
create or replace function public.vt_attr_resuelve(camp text, cont text, term text)
returns table(campaign_id text, adset_id text, ad_id text)
language sql stable as $$
  with ad_num as (
    select r.campaign_id, r.adset_id, r.ad_id from vt_creative_registry r
    where cont ~ '^\d{10,}$' and r.ad_id = cont limit 1
  ), aset as (
    select r.campaign_id, r.adset_id from vt_creative_registry r
    where term ~ '^\d{10,}$' and r.adset_id = term limit 1
  ), aset_b as (
    select r.campaign_id, r.adset_id from vt_creative_registry r
    where camp ~* '^marca2_b\d+$'
      and coalesce(nullif(substring(r.batch from '\d+'), ''), substring(r.adset_name from '(?i)batch\s*#?\s*(\d+)'))
          = substring(camp from '(?i)^marca2_b(\d+)$')
    order by r.created_time desc limit 1
  ), a as (
    select * from aset union all select * from aset_b where not exists (select 1 from aset) limit 1
  ), ad_nom as (
    select r.ad_id from vt_creative_registry r, a
    where r.adset_id = a.adset_id and coalesce(cont, '') <> '' and cont !~ '^\d+$'
      and lower(split_part(r.ad_name, ' ', 1)) = lower(cont)
    order by r.created_time desc limit 1
  )
  select coalesce((select campaign_id from ad_num), (select campaign_id from a), case when camp ~ '^\d{6,}$' then camp end),
         coalesce((select adset_id from ad_num), (select adset_id from a)),
         coalesce((select ad_id from ad_num), (select ad_id from ad_nom))
$$;

create or replace function public.vt_attr_arbol(clave text, desde date, hasta date)
returns jsonb language plpgsql stable security definer set search_path = public, extensions as $$
declare h text; res jsonb;
begin
  select value into h from vt_secrets where key = 'attr_clave_hash';
  if h is null or clave is null or crypt(clave, h) <> h then
    perform pg_sleep(1); raise exception 'clave incorrecta' using errcode = '28P01';
  end if;
  with o as (
    select o.*,
      vt_canal(l_source, l_medium, l_campaign, l_content, l_landing, l_ref, hay_visita) as canal_l,
      vt_canal(f_source, f_medium, f_campaign, f_content, f_landing, f_ref, hay_visita) as canal_f
    from vt_orders o where o.dia between desde and hasta and not o.cancelado
  ),
  reales as (   -- último clic en un anuncio
    select x.campaign_id, x.adset_id, x.ad_id, count(*) n, sum(o.total_clp) ing,
           count(*) filter (where coalesce(o.cliente_pedidos, 1) <= 1) nuevos
    from o, lateral vt_attr_resuelve(o.l_campaign, o.l_content, o.l_term) x
    where o.canal_l = 'Meta (anuncios)' group by 1, 2, 3
  ),
  asis as (     -- entró por un anuncio y cerró por otro canal
    select x.campaign_id, x.adset_id, x.ad_id, count(*) n
    from o, lateral vt_attr_resuelve(o.f_campaign, o.f_content, o.f_term) x
    where o.canal_l <> 'Meta (anuncios)' and o.canal_f = 'Meta (anuncios)' group by 1, 2, 3
  ),
  gasto as (
    select p.campaign_id, r.adset_id, p.ad_id, max(p.campaign_label) campana,
           sum(p.spend_clp) gasto, sum(p.purchases) compras_meta, sum(p.link_clicks) clics
    from vt_ad_perf p
    left join lateral (select adset_id from vt_creative_registry r where r.ad_id = p.ad_id limit 1) r on true
    where p.snapshot_date between desde and hasta and p.account_id like '%1234567890123456%'
    group by 1, 2, 3
  ),
  llaves as (
    select campaign_id, adset_id, ad_id from gasto
    union select campaign_id, adset_id, ad_id from reales
    union select campaign_id, adset_id, ad_id from asis
  ),
  nombres as (
    select distinct on (ad_id) ad_id, ad_name, adset_name, campana, created_time, estado from vt_creative_registry where ad_id is not null
    order by ad_id, created_time desc
  ),
  asetn as (
    select distinct on (adset_id) adset_id, adset_name, campana from vt_creative_registry where adset_id is not null
    order by adset_id, created_time desc
  ),
  campn as (
    select distinct on (campaign_id) campaign_id, campana from vt_creative_registry where campaign_id is not null
    order by campaign_id, created_time desc
  )
  select coalesce(jsonb_agg(jsonb_build_object(
      'c', k.campaign_id, 'cn', coalesce(g.campana, cn.campana, k.campaign_id, '(sin campaña)'),
      's', k.adset_id, 'sn', coalesce(n.adset_name, sn.adset_name),
      'a', k.ad_id, 'an', n.ad_name, 'lanz', n.created_time, 'est', n.estado,
      'g', coalesce(g.gasto, 0), 'm', coalesce(g.compras_meta, 0), 'k', coalesce(g.clics, 0),
      'r', coalesce(r.n, 0), 'i', coalesce(r.ing, 0), 'nu', coalesce(r.nuevos, 0), 'as', coalesce(f.n, 0))), '[]')
  into res
  from llaves k
  left join gasto g on g.campaign_id is not distinct from k.campaign_id and g.adset_id is not distinct from k.adset_id and g.ad_id is not distinct from k.ad_id
  left join reales r on r.campaign_id is not distinct from k.campaign_id and r.adset_id is not distinct from k.adset_id and r.ad_id is not distinct from k.ad_id
  left join asis f on f.campaign_id is not distinct from k.campaign_id and f.adset_id is not distinct from k.adset_id and f.ad_id is not distinct from k.ad_id
  left join nombres n on n.ad_id = k.ad_id
  left join asetn sn on sn.adset_id = k.adset_id
  left join campn cn on cn.campaign_id = k.campaign_id
  where coalesce(g.gasto, 0) > 0 or coalesce(r.n, 0) > 0 or coalesce(f.n, 0) > 0;
  return jsonb_build_object('desde', desde, 'hasta', hasta, 'filas', res);
end $$;
revoke all on function public.vt_attr_arbol(text, date, date) from public;
grant execute on function public.vt_attr_arbol(text, date, date) to anon, authenticated, service_role;

-- Filas que gastaron sin compras quedaron con roas NULL (Meta no manda purchase_roas): son ROAS 0.
update public.gg_ad_perf set roas = 0 where roas is null and spend_clp > 0 and coalesce(purchases, 0) = 0;

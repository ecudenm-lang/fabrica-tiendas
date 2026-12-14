create table public.bz_account_config (
  key text not null,
  value text,
  nota text,
  updated_at timestamp with time zone default now(),
  constraint bz_account_config_pkey PRIMARY KEY (key)
);

create table public.bz_ad_demo (
  ad_id text not null,
  brk text not null,
  seg text not null,
  spend_clp numeric,
  impressions integer,
  reach integer,
  purchases integer,
  landing_page_views integer,
  content_views integer,
  updated_at timestamp with time zone default now(),
  value_clp numeric,
  constraint bz_ad_demo_pkey PRIMARY KEY (ad_id, brk, seg)
);

create table public.bz_ad_perf (
  id bigint default nextval('bz_ad_perf_id_seq'::regclass) not null,
  snapshot_date date not null,
  account_id text,
  product text,
  campaign_label text,
  campaign_id text,
  ad_id text not null,
  ad_name text,
  spend_clp numeric,
  purchases integer,
  cpa_clp numeric,
  roas numeric,
  bep_roas numeric,
  ctr numeric,
  cpc_clp numeric,
  cpm_clp numeric,
  frequency numeric,
  impressions integer,
  clicks integer,
  link_clicks integer,
  reach integer,
  adds_to_cart integer,
  v3s integer,
  video_plays integer,
  thruplay integer,
  p25 integer,
  p50 integer,
  p75 integer,
  p100 integer,
  hold_rate numeric,
  compl_rate numeric,
  estado text,
  created_at timestamp with time zone default now(),
  landing_page_views integer,
  content_views integer,
  purchases_7dc integer,
  purchases_1dv integer,
  constraint bz_ad_perf_ad_id_snapshot_date_key UNIQUE (ad_id, snapshot_date),
  constraint bz_ad_perf_pkey PRIMARY KEY (id)
);

create table public.bz_batches (
  id bigint default nextval('bz_batches_id_seq'::regclass) not null,
  batch_number integer not null,
  producto text not null,
  concepto text not null,
  angulo text not null,
  angulo_id bigint,
  avatar_id bigint,
  metodo text not null,
  notacion text default '3-2-2'::text,
  memo_por_que text,
  memo_que text,
  memo_como text,
  hipotesis text,
  autor text default 'Equipo'::text,
  formato text,
  fecha_lanzamiento date,
  campaign_id text,
  adset_id text,
  naming_verificado boolean default false,
  feedback_loop text,
  estado text default 'viva'::text,
  created_at timestamp with time zone default now(),
  updated_at timestamp with time zone default now(),
  origen_ad_id text,
  origen_learning_id bigint,
  parent_batch_id bigint,
  account_id text,
  constraint bz_batches_pkey PRIMARY KEY (id),
  constraint bz_batches_estado_check CHECK ((estado = ANY (ARRAY['viva'::text, 'cerrada'::text]))),
  constraint bz_batches_metodo_check CHECK ((metodo = ANY (ARRAY['marksman'::text, 'sniper'::text])))
);

create table public.bz_bitacora_dias (
  fecha date not null,
  foco text,
  bidcap text,
  zombie text,
  kill text,
  ads_nuevos text,
  notas text,
  resumen_semana text,
  autor text,
  updated_at timestamp with time zone default now(),
  constraint bz_bitacora_dias_pkey PRIMARY KEY (fecha)
);

create table public.bz_campaign_daily (
  snapshot_date date not null,
  campaign_id text not null,
  campaign_name text,
  spend numeric,
  daily_budget numeric,
  status text,
  account_spend numeric,
  created_at timestamp with time zone default now(),
  account_id text,
  constraint bz_campaign_daily_pkey PRIMARY KEY (campaign_id, snapshot_date)
);

create table public.bz_creative_registry (
  id bigint default nextval('bz_creative_registry_id_seq'::regclass) not null,
  ad_id text,
  ad_name text,
  campaign_id text,
  campana text,
  adset_id text,
  adset_name text,
  ad_status text,
  producto text,
  batch text,
  concepto text,
  variant text,
  nivel_conciencia text,
  angulo text,
  variable_mensaje text,
  guion text,
  contenido_visual text,
  formato text,
  valencia text,
  emocion text,
  tipo_ad text,
  avatar text,
  mass_desire text,
  copy_creativo text,
  avatar_id bigint,
  deseo_id bigint,
  angulo_id bigint,
  apuesta text,
  apuesta_autor text,
  apuesta_ts timestamp with time zone,
  apuesta_acerto boolean,
  apuesta_claude text,
  apuesta_claude_ts timestamp with time zone,
  funcionamiento text,
  funcionamiento_autor text,
  funcionamiento_ts timestamp with time zone,
  funcionamiento_claude text,
  funcionamiento_claude_ts timestamp with time zone,
  learnings text,
  gg_status text,
  veredicto_manual text,
  veredicto_autor text,
  veredicto_fecha timestamp with time zone,
  tipo_destino text,
  destino_url text,
  destino_detalle text,
  brief_id text,
  brief_link text,
  drive_file_id text,
  preview_url text,
  thumb_url text,
  fecha_lanzamiento date,
  created_time timestamp with time zone,
  estado text,
  created_at timestamp with time zone default now(),
  updated_at timestamp with time zone default now(),
  tipo_creacion text,
  review_feedback text,
  archivado boolean default false not null,
  batch_id bigint,
  ad_type text,
  parent_ad_id text,
  iteration_n integer,
  hook_verbatim text,
  componentes_plan jsonb,
  componentes_real jsonb,
  bof_por_diseno boolean default false,
  landing_id bigint,
  destino_d3 text,
  account_id text,
  constraint bz_creative_registry_ad_id_key UNIQUE (ad_id),
  constraint bz_creative_registry_pkey PRIMARY KEY (id),
  constraint bz_creative_registry_ad_type_check CHECK ((ad_type = ANY (ARRAY['ideation'::text, 'imitation'::text, 'iteration'::text]))),
  constraint bz_creative_registry_destino_d3_check CHECK ((destino_d3 = ANY (ARRAY['sigue'::text, 'bidcap'::text, 'zombie'::text, 'kill'::text]))),
  constraint bz_tipo_creacion_chk CHECK (((tipo_creacion IS NULL) OR (tipo_creacion = ANY (ARRAY['Imitación'::text, 'Iteración'::text, 'Ideación'::text]))))
);

create table public.bz_cuentas (
  account_id text not null,
  nombre text not null,
  moneda text,
  zona text,
  negocio text,
  activa boolean default true,
  es_default boolean default false,
  nota text,
  updated_at timestamp with time zone default now(),
  constraint bz_cuentas_pkey PRIMARY KEY (account_id)
);

create table public.bz_kpi_config (
  producto text not null,
  label text,
  precio numeric,
  envio_cobrado numeric,
  costo_producto numeric,
  envio_pagado numeric,
  margen_bruto numeric,
  breakeven_roas numeric generated always as (
CASE
    WHEN (margen_bruto > (0)::numeric) THEN round(((1)::numeric / margen_bruto), 2)
    ELSE NULL::numeric
END) stored,
  scaling_roas numeric generated always as (
CASE
    WHEN (margen_bruto > (0)::numeric) THEN round((((1)::numeric / margen_bruto) + (1)::numeric), 2)
    ELSE NULL::numeric
END) stored,
  roas_objetivo numeric default 2.0,
  cpa_target numeric,
  aov numeric,
  oferta_activa boolean default false,
  oferta_pct numeric,
  margen_con_oferta numeric,
  oferta_desde date,
  oferta_hasta date,
  minimum_daily_spend numeric,
  moneda text default 'USD'::text,
  fecha_recalculo date,
  notas text,
  updated_at timestamp with time zone default now(),
  constraint bz_kpi_config_pkey PRIMARY KEY (producto)
);

create table public.bz_landings (
  id bigint default nextval('bz_landings_id_seq'::regclass) not null,
  producto text not null,
  url text not null,
  shopify_page_id text,
  tipo text,
  angulo text,
  avatar_codigo text,
  version text default 'v1'::text,
  qa_funcionalidad boolean default false,
  qa_page_info boolean default false,
  qa_multidispositivo boolean default false,
  qa_copy boolean default false,
  qa_completo boolean generated always as ((qa_funcionalidad AND qa_page_info AND qa_multidispositivo AND qa_copy)) stored,
  notas text,
  created_at timestamp with time zone default now(),
  constraint bz_landings_producto_url_key UNIQUE (producto, url),
  constraint bz_landings_pkey PRIMARY KEY (id),
  constraint bz_landings_tipo_check CHECK ((tipo = ANY (ARRAY['advertorial'::text, 'listicle'::text, 'pre_sell'::text, 'pdp'::text, 'otro'::text])))
);

create table public.bz_learnings (
  id bigint default nextval('bz_learnings_id_seq'::regclass) not null,
  batch_id bigint,
  ad_id text,
  producto text,
  texto text not null,
  principio_general text,
  plan_accion text,
  dato text,
  interpretacion text,
  habla_del_cliente boolean default true,
  estado text default 'hipotesis'::text,
  retest_ad_id text,
  autor text,
  minutos integer,
  created_at timestamp with time zone default now(),
  constraint bz_learnings_pkey PRIMARY KEY (id),
  constraint bz_learnings_estado_check CHECK ((estado = ANY (ARRAY['hipotesis'::text, 'retesteada_confirmada'::text, 'retesteada_desmentida'::text])))
);

create table public.bz_ops_log (
  id bigint default nextval('bz_ops_log_id_seq'::regclass) not null,
  fecha date default CURRENT_DATE not null,
  tipo text,
  producto text,
  titulo text,
  detalle text,
  link text,
  autor text,
  created_at timestamp with time zone default now(),
  constraint bz_ops_log_pkey PRIMARY KEY (id)
);

create table public.bz_outcomes (
  id bigint default nextval('bz_outcomes_id_seq'::regclass) not null,
  ad_id text not null,
  ventana text not null,
  fecha_eval date default CURRENT_DATE not null,
  gasto_ad numeric,
  gasto_campana numeric,
  pct_spend numeric,
  roas_ad numeric,
  roas_campana numeric,
  presupuesto_subio boolean,
  outcome text not null,
  es_override boolean default false,
  tipo_problema text,
  causa text,
  cambio_siguiente text,
  accion text,
  autor text,
  notas text,
  created_at timestamp with time zone default now(),
  constraint bz_outcomes_ad_id_ventana_key UNIQUE (ad_id, ventana),
  constraint bz_outcomes_pkey PRIMARY KEY (id),
  constraint bz_outcomes_accion_check CHECK ((accion = ANY (ARRAY['dejar_prendido'::text, 'apagar'::text, 'aislar'::text, 'dejar_cocinar'::text, 'iterar'::text, 'solo_learning'::text, 'zombie'::text]))),
  constraint bz_outcomes_outcome_check CHECK ((outcome = ANY (ARRAY['loser'::text, 'kpi_winner'::text, 'spend_winner'::text, 'breakthrough'::text, 'sin_datos'::text]))),
  constraint bz_outcomes_tipo_problema_check CHECK ((tipo_problema = ANY (ARRAY['SPEND'::text, 'KPI'::text, 'TIME'::text, 'ambas'::text]))),
  constraint bz_outcomes_ventana_check CHECK ((ventana = ANY (ARRAY['d3'::text, 'd7'::text, 'w2'::text, 'w3'::text, 'manual'::text])))
);

create table public.bz_research_angulos (
  id bigint default nextval('bz_research_angulos_id_seq'::regclass) not null,
  producto text not null,
  numero integer,
  nombre text not null,
  eje text,
  hook text,
  puente_ump text,
  formato_sugerido text,
  avatar_codigo text,
  deseo_id bigint,
  nivel_conciencia text,
  cta text,
  compliance_flag boolean default false,
  compliance_nota text,
  ev_ids text[],
  doc_id bigint,
  origen text default 'research'::text not null,
  editado boolean default false not null,
  editado_por text,
  editado_at timestamp with time zone,
  creado_por text,
  notas text,
  activo boolean default true,
  created_at timestamp with time zone default now(),
  constraint bz_research_angulos_producto_nombre_key UNIQUE (producto, nombre),
  constraint bz_research_angulos_pkey PRIMARY KEY (id)
);

create table public.bz_research_avatares (
  id bigint default nextval('bz_research_avatares_id_seq'::regclass) not null,
  producto text not null,
  codigo text not null,
  nombre text not null,
  descripcion text,
  rango_edad text,
  nivel_conciencia text,
  que_cree text,
  que_necesita_oir text,
  dolor text,
  deseo text,
  lenguaje text[],
  escepticismo text,
  rol_compra text,
  compliance_flag boolean default false,
  compliance_nota text,
  ev_ids text[],
  doc_id bigint,
  origen text default 'research'::text not null,
  editado boolean default false not null,
  editado_por text,
  editado_at timestamp with time zone,
  creado_por text,
  notas text,
  orden integer default 0,
  activo boolean default true,
  created_at timestamp with time zone default now(),
  constraint bz_research_avatares_producto_codigo_key UNIQUE (producto, codigo),
  constraint bz_research_avatares_pkey PRIMARY KEY (id)
);

create table public.bz_research_competidores (
  id bigint default nextval('bz_research_competidores_id_seq'::regclass) not null,
  producto text not null,
  marca text not null,
  link_ads_library text,
  web text,
  landing_de_ads text,
  rango_precio text,
  tramo text,
  ofertas_activas text[],
  claims_con_numero text[],
  angulo_principal text,
  debilidad_explotable text,
  notas_objetivas text,
  conclusion_posicionamiento text,
  created_at timestamp with time zone default now(),
  updated_at timestamp with time zone default now(),
  constraint bz_research_competidores_producto_marca_key UNIQUE (producto, marca),
  constraint bz_research_competidores_pkey PRIMARY KEY (id),
  constraint bz_research_competidores_tramo_check CHECK ((tramo = ANY (ARRAY['barato'::text, 'medio'::text, 'premium'::text])))
);

create table public.bz_research_creencias (
  id bigint default nextval('bz_research_creencias_id_seq'::regclass) not null,
  producto text not null,
  avatar_codigo text,
  enunciado text not null,
  origen text,
  experiencia_propia boolean,
  influencia_terceros boolean,
  decision text,
  autoridad_para_romper text,
  experiencia_que_la_creo text,
  emocion_que_produce text,
  comportamiento_resultante text,
  quote_ids bigint[],
  doc_id bigint,
  created_at timestamp with time zone default now(),
  capa text,
  volumen text,
  constraint bz_research_creencias_producto_enunciado_key UNIQUE (producto, enunciado),
  constraint bz_research_creencias_pkey PRIMARY KEY (id),
  constraint bz_research_creencias_capa_check CHECK ((capa = ANY (ARRAY['enfermedad'::text, 'producto'::text]))),
  constraint bz_research_creencias_decision_check CHECK ((decision = ANY (ARRAY['APOYAR'::text, 'ROMPER'::text]))),
  constraint bz_research_creencias_origen_check CHECK ((origen = ANY (ARRAY['experiencial'::text, 'adoptada'::text, 'intuitiva'::text, 'memoria'::text])))
);

create table public.bz_research_deseos (
  id bigint default nextval('bz_research_deseos_id_seq'::regclass) not null,
  producto text not null,
  texto text not null,
  tipo text,
  avatar_codigo text,
  orden_doc integer,
  intensidad numeric,
  ev_ids text[],
  doc_id bigint,
  origen text default 'research'::text not null,
  editado boolean default false not null,
  editado_por text,
  editado_at timestamp with time zone,
  creado_por text,
  notas text,
  activo boolean default true,
  created_at timestamp with time zone default now(),
  estado text default 'candidato'::text not null,
  constraint bz_research_deseos_producto_texto_key UNIQUE (producto, texto),
  constraint bz_research_deseos_pkey PRIMARY KEY (id),
  constraint bz_research_deseos_estado_check CHECK ((estado = ANY (ARRAY['candidato'::text, 'elegido_core'::text, 'superficie'::text, 'aparcado'::text, 'descartado'::text])))
);

create table public.bz_research_docs (
  id bigint default nextval('bz_research_docs_id_seq'::regclass) not null,
  producto text not null,
  doc_code text not null,
  titulo text,
  drive_file_id text not null,
  drive_url text,
  modified_time timestamp with time zone,
  parsed_at timestamp with time zone,
  parsed_by text,
  created_at timestamp with time zone default now(),
  constraint bz_research_docs_drive_file_id_key UNIQUE (drive_file_id),
  constraint bz_research_docs_pkey PRIMARY KEY (id)
);

create table public.bz_research_mecanismos (
  id bigint default nextval('bz_research_mecanismos_id_seq'::regclass) not null,
  producto text not null,
  tipo text not null,
  titulo text,
  cuerpo text,
  sustanciacion text,
  doc_id bigint,
  created_at timestamp with time zone default now(),
  constraint bz_research_mecanismos_producto_tipo_titulo_key UNIQUE (producto, tipo, titulo),
  constraint bz_research_mecanismos_pkey PRIMARY KEY (id)
);

create table public.bz_research_objeciones (
  id bigint default nextval('bz_research_objeciones_id_seq'::regclass) not null,
  producto text not null,
  nombre text not null,
  pi_score numeric,
  origen_texto text,
  como_se_vence text,
  ev_ids text[],
  doc_id bigint,
  created_at timestamp with time zone default now(),
  constraint bz_research_objeciones_producto_nombre_key UNIQUE (producto, nombre),
  constraint bz_research_objeciones_pkey PRIMARY KEY (id)
);

create table public.bz_research_quotes (
  id bigint default nextval('bz_research_quotes_id_seq'::regclass) not null,
  producto text not null,
  texto_original text not null,
  glosa text,
  canal text not null,
  link_exacto text,
  fecha_fuente date,
  conteo integer default 1 not null,
  categoria text not null,
  subtipo_deseo text,
  gatillo text,
  es_buzzword_quemada boolean default false,
  avatar_codigo text,
  cuarentena boolean generated always as (((link_exacto IS NULL) OR (fecha_fuente IS NULL))) stored,
  fuente_verificada text,
  creado_por text default 'claude'::text,
  created_at timestamp with time zone default now(),
  constraint bz_research_quotes_producto_texto_original_key UNIQUE (producto, texto_original),
  constraint bz_research_quotes_pkey PRIMARY KEY (id),
  constraint bz_research_quotes_subtipo_deseo_check CHECK ((subtipo_deseo = ANY (ARRAY['quiere'::text, 'no_quiere'::text])))
);

create table public.bz_secrets (
  key text not null,
  value text,
  updated_at timestamp with time zone default now(),
  constraint bz_secrets_pkey PRIMARY KEY (key)
);

create table public.bz_spine_notas (
  id bigint default nextval('bz_spine_notas_id_seq'::regclass) not null,
  producto text not null,
  seccion text not null,
  titulo text not null,
  cuerpo text not null,
  orden integer default 0,
  rev text,
  created_at timestamp with time zone default now(),
  updated_at timestamp with time zone default now(),
  constraint bz_spine_notas_producto_seccion_key UNIQUE (producto, seccion),
  constraint bz_spine_notas_pkey PRIMARY KEY (id)
);

create table public.bz_status (
  key text not null,
  value text,
  updated_at timestamp with time zone default now(),
  constraint bz_status_pkey PRIMARY KEY (key)
);

create table public.bz_swipe_ads (
  id bigint default nextval('bz_swipe_ads_id_seq'::regclass) not null,
  producto text,
  link text not null,
  marca text,
  nicho text,
  fuera_de_nicho boolean default false,
  formato text,
  etiqueta_produccion text,
  validacion text,
  hook_literal text,
  angulo text,
  awareness_inicio text,
  awareness_final text,
  core_desire text[],
  permanente_o_tendencia text,
  mecanismo text,
  educa_entretiene text,
  funnel_destino text,
  por_que_gana text,
  estado text default 'guardado'::text,
  framework_esqueleto text,
  framework_quemado boolean default false,
  fecha_framework date,
  fecha_usado date,
  created_at timestamp with time zone default now(),
  constraint bz_swipe_ads_link_key UNIQUE (link),
  constraint bz_swipe_ads_pkey PRIMARY KEY (id),
  constraint bz_swipe_ads_estado_check CHECK ((estado = ANY (ARRAY['guardado'::text, 'framework_extraido'::text, 'usado_en_brief'::text])))
);

create table public.bz_tests (
  id bigint default nextval('bz_tests_id_seq'::regclass) not null,
  producto text not null,
  mecanismo text default 'meta_page_test'::text not null,
  variable_unica text not null,
  hipotesis text not null,
  variante_a text,
  variante_b text,
  fase text default 'preparar'::text,
  fecha_inicio date,
  fecha_fin date,
  resultado text,
  learning_id bigint,
  ejecutado boolean default false,
  created_at timestamp with time zone default now(),
  constraint bz_tests_pkey PRIMARY KEY (id),
  constraint bz_tests_fase_check CHECK ((fase = ANY (ARRAY['preparar'::text, 'testing'::text, 'ejecutar'::text, 'done'::text, 'abortado'::text])))
);

alter table public.bz_batches add constraint bz_batches_parent_batch_id_fkey FOREIGN KEY (parent_batch_id) REFERENCES bz_batches(id) ON DELETE SET NULL;

alter table public.bz_batches add constraint bz_batches_angulo_id_fkey FOREIGN KEY (angulo_id) REFERENCES bz_research_angulos(id) ON DELETE SET NULL;

alter table public.bz_batches add constraint bz_batches_avatar_id_fkey FOREIGN KEY (avatar_id) REFERENCES bz_research_avatares(id) ON DELETE SET NULL;

alter table public.bz_batches add constraint bz_batches_origen_learning_id_fkey FOREIGN KEY (origen_learning_id) REFERENCES bz_learnings(id) ON DELETE SET NULL;

alter table public.bz_creative_registry add constraint bz_creative_registry_batch_id_fkey FOREIGN KEY (batch_id) REFERENCES bz_batches(id) ON DELETE SET NULL;

alter table public.bz_creative_registry add constraint fk_bz_av FOREIGN KEY (avatar_id) REFERENCES bz_research_avatares(id) ON DELETE SET NULL;

alter table public.bz_creative_registry add constraint fk_bz_de FOREIGN KEY (deseo_id) REFERENCES bz_research_deseos(id) ON DELETE SET NULL;

alter table public.bz_creative_registry add constraint fk_bz_an FOREIGN KEY (angulo_id) REFERENCES bz_research_angulos(id) ON DELETE SET NULL;

alter table public.bz_creative_registry add constraint bz_creative_registry_landing_id_fkey FOREIGN KEY (landing_id) REFERENCES bz_landings(id) ON DELETE SET NULL;

alter table public.bz_learnings add constraint bz_learnings_batch_id_fkey FOREIGN KEY (batch_id) REFERENCES bz_batches(id) ON DELETE SET NULL;

alter table public.bz_research_angulos add constraint bz_research_angulos_doc_id_fkey FOREIGN KEY (doc_id) REFERENCES bz_research_docs(id) ON DELETE SET NULL;

alter table public.bz_research_angulos add constraint bz_research_angulos_deseo_id_fkey FOREIGN KEY (deseo_id) REFERENCES bz_research_deseos(id) ON DELETE SET NULL;

alter table public.bz_research_avatares add constraint bz_research_avatares_doc_id_fkey FOREIGN KEY (doc_id) REFERENCES bz_research_docs(id) ON DELETE SET NULL;

alter table public.bz_research_creencias add constraint bz_research_creencias_doc_id_fkey FOREIGN KEY (doc_id) REFERENCES bz_research_docs(id) ON DELETE SET NULL;

alter table public.bz_research_deseos add constraint bz_research_deseos_doc_id_fkey FOREIGN KEY (doc_id) REFERENCES bz_research_docs(id) ON DELETE SET NULL;

alter table public.bz_research_mecanismos add constraint bz_research_mecanismos_doc_id_fkey FOREIGN KEY (doc_id) REFERENCES bz_research_docs(id) ON DELETE SET NULL;

alter table public.bz_research_objeciones add constraint bz_research_objeciones_doc_id_fkey FOREIGN KEY (doc_id) REFERENCES bz_research_docs(id) ON DELETE SET NULL;

alter table public.bz_tests add constraint bz_tests_learning_id_fkey FOREIGN KEY (learning_id) REFERENCES bz_learnings(id) ON DELETE SET NULL;

CREATE INDEX bz_ad_demo_ad ON public.bz_ad_demo USING btree (ad_id);

CREATE INDEX idx_bz_batches_origen ON public.bz_batches USING btree (origen_ad_id);

CREATE INDEX idx_bz_perf_ad ON public.bz_ad_perf USING btree (ad_id);

CREATE INDEX idx_bz_perf_dia ON public.bz_ad_perf USING btree (snapshot_date);

CREATE INDEX idx_bz_quotes_cat ON public.bz_research_quotes USING btree (producto, categoria);

CREATE INDEX idx_bz_reg_adset ON public.bz_creative_registry USING btree (adset_id);

CREATE INDEX idx_bz_reg_an ON public.bz_creative_registry USING btree (angulo_id);

CREATE INDEX idx_bz_reg_av ON public.bz_creative_registry USING btree (avatar_id);

CREATE INDEX ix_ad_perf_account ON public.bz_ad_perf USING btree (account_id);

CREATE INDEX ix_campaign_daily_account ON public.bz_campaign_daily USING btree (account_id);

CREATE INDEX ix_creative_registry_account ON public.bz_creative_registry USING btree (account_id);

CREATE UNIQUE INDEX ux_batches_cuenta_prod_numero ON public.bz_batches USING btree (account_id, producto, batch_number);

alter table public.bz_account_config enable row level security;

alter table public.bz_ad_perf enable row level security;

alter table public.bz_batches enable row level security;

alter table public.bz_bitacora_dias enable row level security;

alter table public.bz_campaign_daily enable row level security;

alter table public.bz_creative_registry enable row level security;

alter table public.bz_kpi_config enable row level security;

alter table public.bz_landings enable row level security;

alter table public.bz_learnings enable row level security;

alter table public.bz_ops_log enable row level security;

alter table public.bz_outcomes enable row level security;

alter table public.bz_research_angulos enable row level security;

alter table public.bz_research_avatares enable row level security;

alter table public.bz_research_competidores enable row level security;

alter table public.bz_research_creencias enable row level security;

alter table public.bz_research_deseos enable row level security;

alter table public.bz_research_docs enable row level security;

alter table public.bz_research_mecanismos enable row level security;

alter table public.bz_research_objeciones enable row level security;

alter table public.bz_research_quotes enable row level security;

alter table public.bz_secrets enable row level security;

alter table public.bz_spine_notas enable row level security;

alter table public.bz_status enable row level security;

alter table public.bz_swipe_ads enable row level security;

alter table public.bz_tests enable row level security;

create policy "p_acfg_upd" on public.bz_account_config as permissive for update to anon using (true) with check (true);

create policy "p_read" on public.bz_account_config as permissive for select to anon using (true);

create policy "p_read" on public.bz_ad_perf as permissive for select to anon using (true);

create policy "p_read" on public.bz_batches as permissive for select to anon using (true);

create policy "p_w_ins" on public.bz_batches as permissive for insert to anon with check (true);

create policy "p_w_upd" on public.bz_batches as permissive for update to anon using (true) with check (true);

create policy "p_read" on public.bz_bitacora_dias as permissive for select to anon using (true);

create policy "p_w_ins" on public.bz_bitacora_dias as permissive for insert to anon with check (true);

create policy "p_w_upd" on public.bz_bitacora_dias as permissive for update to anon using (true) with check (true);

create policy "p_read" on public.bz_campaign_daily as permissive for select to anon using (true);

create policy "p_edit" on public.bz_creative_registry as permissive for update to anon using (true) with check (true);

create policy "p_read" on public.bz_creative_registry as permissive for select to anon using (true);

create policy "p_cfg_upd" on public.bz_kpi_config as permissive for update to anon using (true) with check (true);

create policy "p_read" on public.bz_kpi_config as permissive for select to anon using (true);

create policy "p_read" on public.bz_landings as permissive for select to anon using (true);

create policy "p_w_ins" on public.bz_landings as permissive for insert to anon with check (true);

create policy "p_w_upd" on public.bz_landings as permissive for update to anon using (true) with check (true);

create policy "p_read" on public.bz_learnings as permissive for select to anon using (true);

create policy "p_w_ins" on public.bz_learnings as permissive for insert to anon with check (true);

create policy "p_w_upd" on public.bz_learnings as permissive for update to anon using (true) with check (true);

create policy "p_nota_insert" on public.bz_ops_log as permissive for insert to anon with check ((tipo = 'Nota'::text));

create policy "p_read" on public.bz_ops_log as permissive for select to anon using (true);

create policy "p_read" on public.bz_outcomes as permissive for select to anon using (true);

create policy "p_w_ins" on public.bz_outcomes as permissive for insert to anon with check (true);

create policy "p_w_upd" on public.bz_outcomes as permissive for update to anon using (true) with check (true);

create policy "p_rd_edit" on public.bz_research_angulos as permissive for update to anon using (true) with check (true);

create policy "p_rd_insert" on public.bz_research_angulos as permissive for insert to anon with check (true);

create policy "p_read" on public.bz_research_angulos as permissive for select to anon using (true);

create policy "p_rd_edit" on public.bz_research_avatares as permissive for update to anon using (true) with check (true);

create policy "p_rd_insert" on public.bz_research_avatares as permissive for insert to anon with check (true);

create policy "p_read" on public.bz_research_avatares as permissive for select to anon using (true);

create policy "p_read" on public.bz_research_competidores as permissive for select to anon using (true);

create policy "p_w_ins" on public.bz_research_competidores as permissive for insert to anon with check (true);

create policy "p_w_upd" on public.bz_research_competidores as permissive for update to anon using (true) with check (true);

create policy "p_read" on public.bz_research_creencias as permissive for select to anon using (true);

create policy "p_w_ins" on public.bz_research_creencias as permissive for insert to anon with check (true);

create policy "p_w_upd" on public.bz_research_creencias as permissive for update to anon using (true) with check (true);

create policy "p_rd_edit" on public.bz_research_deseos as permissive for update to anon using (true) with check (true);

create policy "p_rd_insert" on public.bz_research_deseos as permissive for insert to anon with check (true);

create policy "p_read" on public.bz_research_deseos as permissive for select to anon using (true);

create policy "p_read" on public.bz_research_docs as permissive for select to anon using (true);

create policy "p_rd_edit" on public.bz_research_mecanismos as permissive for update to anon using (true) with check (true);

create policy "p_rd_insert" on public.bz_research_mecanismos as permissive for insert to anon with check (true);

create policy "p_read" on public.bz_research_mecanismos as permissive for select to anon using (true);

create policy "p_rd_edit" on public.bz_research_objeciones as permissive for update to anon using (true) with check (true);

create policy "p_rd_insert" on public.bz_research_objeciones as permissive for insert to anon with check (true);

create policy "p_read" on public.bz_research_objeciones as permissive for select to anon using (true);

create policy "p_read" on public.bz_research_quotes as permissive for select to anon using (true);

create policy "p_w_ins" on public.bz_research_quotes as permissive for insert to anon with check (true);

create policy "p_w_upd" on public.bz_research_quotes as permissive for update to anon using (true) with check (true);

create policy "p_read" on public.bz_spine_notas as permissive for select to anon using (true);

create policy "p_w_ins" on public.bz_spine_notas as permissive for insert to anon with check (true);

create policy "p_w_upd" on public.bz_spine_notas as permissive for update to anon using (true) with check (true);

create policy "p_read" on public.bz_status as permissive for select to anon using (true);

create policy "p_read" on public.bz_swipe_ads as permissive for select to anon using (true);

create policy "p_w_ins" on public.bz_swipe_ads as permissive for insert to anon with check (true);

create policy "p_w_upd" on public.bz_swipe_ads as permissive for update to anon using (true) with check (true);

create policy "p_read" on public.bz_tests as permissive for select to anon using (true);

create policy "p_w_ins" on public.bz_tests as permissive for insert to anon with check (true);

create policy "p_w_upd" on public.bz_tests as permissive for update to anon using (true) with check (true);

-- ===== FUNCIONES =====

CREATE OR REPLACE FUNCTION public.bz_bep(v text)
 RETURNS numeric
 LANGUAGE sql
 IMMUTABLE
AS $function$
  select case
    when lower(v) like '%canela spain%' then 1.44
    when lower(v) like '%canela mexico%' or lower(v) like '%canela mex%' or lower(v) like '%marca3 mx%' or lower(v) like '%natives mx%' then 1.37
    when lower(v) like '%canela usa%' then 1.46
    else 1.42 end;
$function$;

CREATE OR REPLACE FUNCTION public.bz_norm_con(v text)
 RETURNS text
 LANGUAGE sql
 IMMUTABLE
AS $function$
  select case
    when v is null then '(sin mapear)'
    when upper(btrim(v))='U'  or lower(v) like 'unaware%'       then 'Unaware'
    when upper(btrim(v))='PR' or lower(v) like 'problem aware%' then 'Problem'
    when upper(btrim(v))='SO' or lower(v) like 'solution%'      then 'Solution'
    when upper(btrim(v))='PD' or lower(v) like 'product aware%' then 'Product'
    when upper(btrim(v))='MA' or lower(v) like 'most%aware%'    then 'Most aware'
    else v end;
$function$;

CREATE OR REPLACE FUNCTION public.bz_norm_prod(v text)
 RETURNS text
 LANGUAGE sql
 IMMUTABLE
AS $function$
  select case
    when v is null then '(sin mapear)'
    when lower(v) like '%canela spain%' then 'Spain'
    when lower(v) like '%canela mexico%' or lower(v) like '%canela mex%' or lower(v) like '%marca3 mx%' or lower(v) like '%natives mx%' then 'Mexico'
    when lower(v) like '%canela usa%' then 'UsaLatino'
    else v end;
$function$;

-- ===== VISTAS (orden de dependencia) =====

create or replace view public.bz_ads_daily as
 SELECT p.snapshot_date AS dia,
    r.producto,
    r.campana,
    r.batch,
    r.variant,
    r.concepto,
    r.nivel_conciencia,
    r.angulo,
    r.variable_mensaje,
    r.guion,
    r.contenido_visual,
    r.tipo_destino,
    r.destino_url,
    r.tipo_ad,
    r.estado,
    r.ad_name,
    r.ad_id,
    p.spend_clp,
    p.impressions,
    p.ctr,
    p.purchases,
    p.roas,
    p.adds_to_cart,
    p.cpa_clp,
    p.cpc_clp,
    p.cpm_clp,
    p.frequency,
    p.clicks,
    p.reach,
    r.formato,
    p.v3s,
    p.thruplay,
    p.p25,
    p.p50,
    p.p75,
    p.p100,
    p.link_clicks,
    r.valencia,
    r.emocion,
    p.landing_page_views,
    p.content_views,
    COALESCE(r.account_id, p.account_id) AS account_id,
    COALESCE(r.archivado, false) AS archivado,
    r.adset_name,
    r.adset_id
   FROM bz_ad_perf p
     JOIN bz_creative_registry r ON r.ad_id = p.ad_id;

create or replace view public.bz_growth_guide_base as
 WITH perf AS (
         SELECT bz_ad_perf.ad_id,
            sum(bz_ad_perf.spend_clp) AS gasto,
            sum(bz_ad_perf.spend_clp * COALESCE(bz_ad_perf.roas, 0::numeric)) AS facturacion,
            sum(bz_ad_perf.purchases) AS compras,
            max(COALESCE(bz_ad_perf.bep_roas, 0::numeric)) AS bep_raw,
            min(bz_ad_perf.snapshot_date) AS primer_dia,
            max(bz_ad_perf.snapshot_date) AS ultimo_dia,
            count(DISTINCT bz_ad_perf.snapshot_date) FILTER (WHERE bz_ad_perf.spend_clp > 0::numeric) AS dias_con_gasto,
            max(bz_ad_perf.snapshot_date) FILTER (WHERE bz_ad_perf.spend_clp > 0::numeric) AS ultimo_dia_con_gasto
           FROM bz_ad_perf
          GROUP BY bz_ad_perf.ad_id
        ), calc AS (
         SELECT r.id,
            r.ad_id,
            r.ad_name,
            r.campaign_id,
            r.campana,
            r.adset_id,
            r.adset_name,
            r.ad_status,
            r.producto,
            r.batch,
            r.concepto,
            r.variant,
            r.nivel_conciencia,
            r.angulo,
            r.variable_mensaje,
            r.guion,
            r.contenido_visual,
            r.formato,
            r.valencia,
            r.emocion,
            r.tipo_ad,
            r.avatar,
            r.mass_desire,
            r.copy_creativo,
            r.avatar_id,
            r.deseo_id,
            r.angulo_id,
            r.apuesta,
            r.apuesta_autor,
            r.apuesta_ts,
            r.apuesta_acerto,
            r.apuesta_claude,
            r.apuesta_claude_ts,
            r.funcionamiento,
            r.funcionamiento_autor,
            r.funcionamiento_ts,
            r.funcionamiento_claude,
            r.funcionamiento_claude_ts,
            r.learnings,
            r.gg_status,
            r.veredicto_manual,
            r.veredicto_autor,
            r.veredicto_fecha,
            r.tipo_destino,
            r.destino_url,
            r.destino_detalle,
            r.brief_id,
            r.brief_link,
            r.drive_file_id,
            r.preview_url,
            r.thumb_url,
            r.fecha_lanzamiento,
            r.created_time,
            r.estado,
            r.created_at,
            r.updated_at,
            r.tipo_creacion,
            rav.nombre AS avatar_research,
            rav.codigo AS avatar_codigo,
            rav.compliance_flag AS avatar_compliance,
            rde.texto AS deseo_research,
            ran.nombre AS angulo_research,
            r.ad_id IS NULL AS es_brief,
            COALESCE(pf.gasto, 0::numeric) AS gasto,
            COALESCE(pf.facturacion, 0::numeric) AS facturacion,
            COALESCE(pf.compras, 0::bigint) AS compras,
            pf.primer_dia,
            pf.ultimo_dia,
            pf.ultimo_dia_con_gasto,
            COALESCE(pf.dias_con_gasto, 0::bigint) AS dias_con_gasto,
                CASE
                    WHEN r.ad_id IS NULL THEN NULL::integer
                    ELSE GREATEST(0, CURRENT_DATE - COALESCE(r.created_time::date, pf.primer_dia, CURRENT_DATE))
                END AS dias_vida,
                CASE
                    WHEN pf.ultimo_dia_con_gasto IS NULL THEN NULL::integer
                    ELSE CURRENT_DATE - pf.ultimo_dia_con_gasto
                END AS dias_sin_gastar,
                CASE
                    WHEN COALESCE(pf.gasto, 0::numeric) > 0::numeric THEN round(COALESCE(pf.facturacion, 0::numeric) / pf.gasto, 2)
                    ELSE NULL::numeric
                END AS roas,
                CASE
                    WHEN COALESCE(pf.bep_raw, 0::numeric) > 0::numeric THEN pf.bep_raw
                    ELSE bz_bep(r.producto)
                END AS bep
           FROM bz_creative_registry r
             LEFT JOIN bz_research_avatares rav ON rav.id = r.avatar_id
             LEFT JOIN bz_research_deseos rde ON rde.id = r.deseo_id
             LEFT JOIN bz_research_angulos ran ON ran.id = r.angulo_id
             LEFT JOIN perf pf ON pf.ad_id = r.ad_id
        ), v AS (
         SELECT c.id,
            c.ad_id,
            c.ad_name,
            c.campaign_id,
            c.campana,
            c.adset_id,
            c.adset_name,
            c.ad_status,
            c.producto,
            c.batch,
            c.concepto,
            c.variant,
            c.nivel_conciencia,
            c.angulo,
            c.variable_mensaje,
            c.guion,
            c.contenido_visual,
            c.formato,
            c.valencia,
            c.emocion,
            c.tipo_ad,
            c.avatar,
            c.mass_desire,
            c.copy_creativo,
            c.avatar_id,
            c.deseo_id,
            c.angulo_id,
            c.apuesta,
            c.apuesta_autor,
            c.apuesta_ts,
            c.apuesta_acerto,
            c.apuesta_claude,
            c.apuesta_claude_ts,
            c.funcionamiento,
            c.funcionamiento_autor,
            c.funcionamiento_ts,
            c.funcionamiento_claude,
            c.funcionamiento_claude_ts,
            c.learnings,
            c.gg_status,
            c.veredicto_manual,
            c.veredicto_autor,
            c.veredicto_fecha,
            c.tipo_destino,
            c.destino_url,
            c.destino_detalle,
            c.brief_id,
            c.brief_link,
            c.drive_file_id,
            c.preview_url,
            c.thumb_url,
            c.fecha_lanzamiento,
            c.created_time,
            c.estado,
            c.created_at,
            c.updated_at,
            c.tipo_creacion,
            c.avatar_research,
            c.avatar_codigo,
            c.avatar_compliance,
            c.deseo_research,
            c.angulo_research,
            c.es_brief,
            c.gasto,
            c.facturacion,
            c.compras,
            c.primer_dia,
            c.ultimo_dia,
            c.ultimo_dia_con_gasto,
            c.dias_con_gasto,
            c.dias_vida,
            c.dias_sin_gastar,
            c.roas,
            c.bep,
            2.0 AS roas_winning,
            3 AS dias_revisar,
            7 AS dias_veredicto,
                CASE
                    WHEN c.gasto > 0::numeric THEN round(c.facturacion / NULLIF(c.bep, 0::numeric) - c.gasto)
                    ELSE NULL::numeric
                END AS profit,
                CASE
                    WHEN c.es_brief THEN 'Brief'::text
                    WHEN c.dias_vida < 3 THEN 'Ramp'::text
                    WHEN c.dias_vida < 7 THEN 'En revisión'::text
                    WHEN COALESCE(c.roas, 0::numeric) >= 2.0 THEN 'Winning'::text
                    ELSE 'Losing'::text
                END AS veredicto_auto
           FROM calc c
        )
 SELECT id,
    ad_id,
    ad_name,
    campaign_id,
    campana,
    adset_id,
    adset_name,
    ad_status,
    producto,
    batch,
    concepto,
    variant,
    nivel_conciencia,
    angulo,
    variable_mensaje,
    guion,
    contenido_visual,
    formato,
    valencia,
    emocion,
    tipo_ad,
    avatar,
    mass_desire,
    copy_creativo,
    avatar_id,
    deseo_id,
    angulo_id,
    apuesta,
    apuesta_autor,
    apuesta_ts,
    apuesta_acerto,
    apuesta_claude,
    apuesta_claude_ts,
    funcionamiento,
    funcionamiento_autor,
    funcionamiento_ts,
    funcionamiento_claude,
    funcionamiento_claude_ts,
    learnings,
    gg_status,
    veredicto_manual,
    veredicto_autor,
    veredicto_fecha,
    tipo_destino,
    destino_url,
    destino_detalle,
    brief_id,
    brief_link,
    drive_file_id,
    preview_url,
    thumb_url,
    fecha_lanzamiento,
    created_time,
    estado,
    created_at,
    updated_at,
    tipo_creacion,
    avatar_research,
    avatar_codigo,
    avatar_compliance,
    deseo_research,
    angulo_research,
    es_brief,
    gasto,
    facturacion,
    compras,
    primer_dia,
    ultimo_dia,
    ultimo_dia_con_gasto,
    dias_con_gasto,
    dias_vida,
    dias_sin_gastar,
    roas,
    bep,
    roas_winning,
    dias_revisar,
    dias_veredicto,
    profit,
    veredicto_auto,
    COALESCE(
        CASE
            WHEN es_brief THEN 'Brief'::text
            ELSE NULL::text
        END,
        CASE
            WHEN veredicto_auto = ANY (ARRAY['Ramp'::text, 'En revisión'::text]) THEN veredicto_auto
            ELSE NULL::text
        END, veredicto_manual, veredicto_auto) AS veredicto,
    veredicto_manual IS NOT NULL AND NOT es_brief AND (veredicto_auto <> ALL (ARRAY['Ramp'::text, 'En revisión'::text])) AS veredicto_es_override,
    NOT es_brief AND dias_vida >= 3 AND gasto = 0::numeric AS no_gasto,
    NOT es_brief AND dias_vida >= 3 AND (funcionamiento IS NULL OR btrim(funcionamiento) = ''::text) AS toca_revisar,
    NOT es_brief AND dias_vida >= 7 AND (funcionamiento IS NULL OR btrim(funcionamiento) = ''::text) AS revision_atrasada,
    apuesta IS NULL OR btrim(apuesta) = ''::text AS sin_apuesta_equipo,
    apuesta_claude IS NULL OR btrim(apuesta_claude) = ''::text AS sin_apuesta_claude,
    funcionamiento IS NULL OR btrim(funcionamiento) = ''::text AS sin_func_equipo,
    funcionamiento_claude IS NULL OR btrim(funcionamiento_claude) = ''::text AS sin_func_claude,
    NOT es_brief AND dias_vida >= 3 AS toca_explicar_funcionamiento,
    avatar_id IS NULL AS sin_research,
    id AS registry_id
   FROM v;

create or replace view public.bz_adsets_base as
 SELECT adset_id,
    COALESCE(max(adset_name), '(sin nombre)'::text) AS adset_name,
        CASE
            WHEN bool_or(ad_status = 'ACTIVE'::text) THEN 'ACTIVE'::text
            WHEN bool_or(ad_status = 'ADSET_PAUSED'::text) THEN 'ADSET_PAUSED'::text
            ELSE max(ad_status)
        END AS adset_status,
    bz_norm_prod(max(producto)) AS producto,
    max(campaign_id) AS campaign_id,
    max(campana) AS campana,
    count(*) AS n_ads,
    count(*) FILTER (WHERE ad_status = 'ACTIVE'::text) AS n_ads_activos,
    sum(gasto) AS gasto,
    sum(facturacion) AS facturacion,
    sum(compras) AS compras,
    sum(profit) AS profit,
    round(sum(facturacion) / NULLIF(sum(gasto), 0::numeric), 2) AS roas,
    max(bep) AS bep,
    max(dias_vida) AS dias_vida,
    min(dias_sin_gastar) AS dias_sin_gastar,
    max(dias_con_gasto) AS dias_con_gasto,
        CASE
            WHEN max(dias_vida) < 3 THEN 'Ramp'::text
            WHEN max(dias_vida) < 7 THEN 'En revisión'::text
            WHEN COALESCE(sum(facturacion) / NULLIF(sum(gasto), 0::numeric), 0::numeric) >= 2.0 THEN 'Winning'::text
            ELSE 'Losing'::text
        END AS veredicto,
    count(*) FILTER (WHERE NOT sin_apuesta_equipo) AS ads_con_apuesta,
    count(*) FILTER (WHERE NOT sin_func_equipo) AS ads_con_func,
    count(*) FILTER (WHERE toca_revisar) AS ads_toca_revisar,
    count(*) FILTER (WHERE revision_atrasada) AS ads_atrasados,
    count(*) FILTER (WHERE toca_explicar_funcionamiento) AS ads_toca_explicar,
    count(*) FILTER (WHERE veredicto = 'Winning'::text) AS ads_winning,
    count(*) FILTER (WHERE no_gasto) AS ads_sin_gasto,
    count(*) FILTER (WHERE NOT sin_research) AS ads_con_research
   FROM bz_growth_guide_base g
  WHERE NOT es_brief AND adset_id IS NOT NULL
  GROUP BY adset_id;

create or replace view public.bz_adsets as
 SELECT a.adset_id,
    a.adset_name,
    a.adset_status,
    a.producto,
    a.campaign_id,
    a.campana,
    a.n_ads,
    a.n_ads_activos,
    a.gasto,
    a.facturacion,
    a.compras,
    a.profit,
    a.roas,
    a.bep,
    a.dias_vida,
    a.dias_sin_gastar,
    a.dias_con_gasto,
    a.veredicto,
    a.ads_con_apuesta,
    a.ads_con_func,
    a.ads_toca_revisar,
    a.ads_atrasados,
    a.ads_toca_explicar,
    a.ads_winning,
    a.ads_sin_gasto,
    a.ads_con_research,
    c.account_id,
    COALESCE(c.archivado, false) AS archivado
   FROM bz_adsets_base a
     LEFT JOIN ( SELECT bz_creative_registry.adset_id,
            max(bz_creative_registry.account_id) AS account_id,
            bool_and(COALESCE(bz_creative_registry.archivado, false)) AS archivado
           FROM bz_creative_registry
          WHERE bz_creative_registry.adset_id IS NOT NULL
          GROUP BY bz_creative_registry.adset_id) c ON c.adset_id = a.adset_id;

create or replace view public.bz_gg_v2 as
 WITH cfg AS (
         SELECT ( SELECT bz_account_config.value::numeric AS value
                   FROM bz_account_config
                  WHERE bz_account_config.key = 'umbral_spend_winner_pct'::text) AS umbral,
            ( SELECT bz_account_config.value::numeric AS value
                   FROM bz_account_config
                  WHERE bz_account_config.key = 'crecimiento_breakthrough_pct'::text) AS crec,
            ( SELECT bz_account_config.value::integer AS value
                   FROM bz_account_config
                  WHERE bz_account_config.key = 'dias_ramp'::text) AS dias_ramp,
            ( SELECT bz_account_config.value::integer AS value
                   FROM bz_account_config
                  WHERE bz_account_config.key = 'dias_etiqueta'::text) AS dias_eti,
            ( SELECT bz_account_config.value::numeric AS value
                   FROM bz_account_config
                  WHERE bz_account_config.key = 'gasto_minimo_significativo_pct'::text) AS min_sig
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
            r.apuesta,
            r.funcionamiento,
            r.learnings,
            r.thumb_url,
            r.preview_url,
            r.hook_verbatim,
            COALESCE(r.fecha_lanzamiento, r.created_time::date, ( SELECT min(p.snapshot_date) AS min
                   FROM bz_ad_perf p
                  WHERE p.ad_id = r.ad_id)) AS lanzo
           FROM bz_creative_registry r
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
             JOIN bz_ad_perf p ON p.ad_id = b_1.ad_id AND p.snapshot_date >= b_1.lanzo AND p.snapshot_date <= (b_1.lanzo + 6)
          GROUP BY b_1.ad_id
        ), camp7 AS (
         SELECT b_1.ad_id,
            sum(p.spend_clp) AS camp_gasto_d7,
            sum(p.spend_clp * COALESCE(p.roas, 0::numeric)) AS camp_fact_d7
           FROM base b_1
             JOIN bz_ad_perf p ON p.campaign_id = b_1.campaign_id AND p.snapshot_date >= b_1.lanzo AND p.snapshot_date <= (b_1.lanzo + 6)
          GROUP BY b_1.ad_id
        ), camp14 AS (
         SELECT b_1.ad_id,
            sum(p.spend_clp) AS camp_gasto_w2
           FROM base b_1
             JOIN bz_ad_perf p ON p.campaign_id = b_1.campaign_id AND p.snapshot_date >= (b_1.lanzo + 7) AND p.snapshot_date <= (b_1.lanzo + 13)
          GROUP BY b_1.ad_id
        ), tot AS (
         SELECT b_1.ad_id,
            sum(p.spend_clp) AS gasto_total,
            sum(p.spend_clp * COALESCE(p.roas, 0::numeric)) AS fact_total,
            sum(p.purchases) AS compras_total,
            max(p.snapshot_date) FILTER (WHERE p.spend_clp > 0::numeric) AS ultimo_dia_con_gasto
           FROM base b_1
             JOIN bz_ad_perf p ON p.ad_id = b_1.ad_id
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
    COALESCE(b.veredicto_manual,
        CASE
            WHEN b.lanzo IS NULL THEN 'sin_datos'::text
            WHEN (CURRENT_DATE - b.lanzo) < cfg.dias_ramp THEN 'ramp'::text
            WHEN (CURRENT_DATE - b.lanzo) < cfg.dias_eti THEN 'lectura_temprana'::text
            WHEN COALESCE(a.gasto_d7, 0::numeric) = 0::numeric OR COALESCE(c.camp_gasto_d7, 0::numeric) = 0::numeric THEN 'loser'::text
            WHEN (a.gasto_d7 / c.camp_gasto_d7) >= cfg.umbral AND (a.fact_d7 / NULLIF(a.gasto_d7, 0::numeric)) >= COALESCE(NULLIF(c.camp_fact_d7 / NULLIF(c.camp_gasto_d7, 0::numeric), 0::numeric), kc.roas_objetivo, 2.0) AND COALESCE(w2.camp_gasto_w2 / NULLIF(c.camp_gasto_d7, 0::numeric) - 1::numeric, '-1'::integer::numeric) >= cfg.crec THEN 'breakthrough'::text
            WHEN (a.gasto_d7 / c.camp_gasto_d7) >= cfg.umbral THEN 'spend_winner'::text
            WHEN (a.fact_d7 / NULLIF(a.gasto_d7, 0::numeric)) >= COALESCE(NULLIF(c.camp_fact_d7 / NULLIF(c.camp_gasto_d7, 0::numeric), 0::numeric), kc.roas_objetivo, 2.0) THEN 'kpi_winner'::text
            ELSE 'loser'::text
        END) AS etiqueta_final
   FROM base b
     CROSS JOIN cfg
     LEFT JOIN ad7 a ON a.ad_id = b.ad_id
     LEFT JOIN camp7 c ON c.ad_id = b.ad_id
     LEFT JOIN camp14 w2 ON w2.ad_id = b.ad_id
     LEFT JOIN tot t ON t.ad_id = b.ad_id
     LEFT JOIN bz_kpi_config kc ON kc.producto = b.producto;

create or replace view public.bz_alertas as
 SELECT 'overspender'::text AS tipo,
    g.ad_id,
    g.ad_name,
    g.producto,
    (((('clics reales '::text || round(COALESCE(g.pct_clics_reales, 0::numeric) * 100::numeric)) || '% (<=80% = clickbait), gasto $'::text) || round(COALESCE(g.gasto_d7, 0::numeric))) || ', compras '::text) || g.compras_d7 AS detalle
   FROM bz_gg_v2 g
  WHERE NOT g.archivado AND g.pct_clics_reales IS NOT NULL AND g.pct_clics_reales <= 0.80 AND COALESCE(g.gasto_d7, 0::numeric) >= 10::numeric AND COALESCE(g.compras_d7, 0::bigint) = 0
UNION ALL
 SELECT 'kill_d3'::text AS tipo,
    g.ad_id,
    g.ad_name,
    g.producto,
    (((((('☠️ gastó $'::text || round(COALESCE(g.gasto_total, 0::numeric))) || ' >= 3×M ($'::text) || round(3::numeric * (k.precio / COALESCE(NULLIF(k.roas_objetivo, 0::numeric), 2::numeric)))) || ') y va en pérdida (ROAS '::text) || COALESCE(g.roas_total, 0::numeric)) ||
        CASE
            WHEN k.breakeven_roas IS NOT NULL THEN ' < BE '::text || k.breakeven_roas
            ELSE ' < 1'::text
        END) || ') — kill del día 3'::text AS detalle
   FROM bz_gg_v2 g
     JOIN bz_kpi_config k ON k.producto = g.producto
  WHERE NOT g.archivado AND g.ad_status = 'ACTIVE'::text AND k.precio IS NOT NULL AND COALESCE(g.gasto_total, 0::numeric) >= (3::numeric * (k.precio / COALESCE(NULLIF(k.roas_objetivo, 0::numeric), 2::numeric))) AND
        CASE
            WHEN k.breakeven_roas IS NOT NULL THEN COALESCE(g.roas_total, 0::numeric) < k.breakeven_roas
            ELSE COALESCE(g.roas_total, 0::numeric) < 1::numeric
        END
UNION ALL
 SELECT 'click_based_bajo'::text AS tipo,
    p.campaign_id AS ad_id,
    max(p.campaign_label) AS ad_name,
    max(p.product) AS producto,
    ('% click-based 30d = '::text || round(100.0 * sum(p.purchases_7dc)::numeric / NULLIF(sum(p.purchases), 0)::numeric)) || '% (<50% = problema; 50-60% vigilancia)'::text AS detalle
   FROM bz_ad_perf p
  WHERE p.snapshot_date >= (CURRENT_DATE - 30) AND p.purchases_7dc IS NOT NULL
  GROUP BY p.campaign_id
 HAVING sum(p.purchases) > 0 AND (sum(p.purchases_7dc)::numeric / NULLIF(sum(p.purchases), 0)::numeric) < 0.60;

create or replace view public.bz_growth_guide as
 SELECT g.id,
    g.ad_id,
    g.ad_name,
    g.campaign_id,
    g.campana,
    g.adset_id,
    g.adset_name,
    g.ad_status,
    g.producto,
    g.batch,
    g.concepto,
    g.variant,
    g.nivel_conciencia,
    g.angulo,
    g.variable_mensaje,
    g.guion,
    g.contenido_visual,
    g.formato,
    g.valencia,
    g.emocion,
    g.tipo_ad,
    g.avatar,
    g.mass_desire,
    g.copy_creativo,
    g.avatar_id,
    g.deseo_id,
    g.angulo_id,
    g.apuesta,
    g.apuesta_autor,
    g.apuesta_ts,
    g.apuesta_acerto,
    g.apuesta_claude,
    g.apuesta_claude_ts,
    g.funcionamiento,
    g.funcionamiento_autor,
    g.funcionamiento_ts,
    g.funcionamiento_claude,
    g.funcionamiento_claude_ts,
    g.learnings,
    g.gg_status,
    g.veredicto_manual,
    g.veredicto_autor,
    g.veredicto_fecha,
    g.tipo_destino,
    g.destino_url,
    g.destino_detalle,
    g.brief_id,
    g.brief_link,
    g.drive_file_id,
    g.preview_url,
    g.thumb_url,
    g.fecha_lanzamiento,
    g.created_time,
    g.estado,
    g.created_at,
    g.updated_at,
    g.tipo_creacion,
    g.avatar_research,
    g.avatar_codigo,
    g.avatar_compliance,
    g.deseo_research,
    g.angulo_research,
    g.es_brief,
    g.gasto,
    g.facturacion,
    g.compras,
    g.primer_dia,
    g.ultimo_dia,
    g.ultimo_dia_con_gasto,
    g.dias_con_gasto,
    g.dias_vida,
    g.dias_sin_gastar,
    g.roas,
    g.bep,
    g.roas_winning,
    g.dias_revisar,
    g.dias_veredicto,
    g.profit,
    g.veredicto_auto,
    g.veredicto,
    g.veredicto_es_override,
    g.no_gasto,
    g.toca_revisar,
    g.revision_atrasada,
    g.sin_apuesta_equipo,
    g.sin_apuesta_claude,
    g.sin_func_equipo,
    g.sin_func_claude,
    g.toca_explicar_funcionamiento,
    g.sin_research,
    g.registry_id,
    r.account_id,
    COALESCE(r.archivado, false) AS archivado
   FROM bz_growth_guide_base g
     LEFT JOIN bz_creative_registry r ON r.ad_id = g.ad_id;

create or replace view public.bz_hit_rate as
 WITH base AS (
         SELECT bz_growth_guide_base.id,
            bz_growth_guide_base.ad_id,
            bz_growth_guide_base.ad_name,
            bz_growth_guide_base.campaign_id,
            bz_growth_guide_base.campana,
            bz_growth_guide_base.adset_id,
            bz_growth_guide_base.adset_name,
            bz_growth_guide_base.ad_status,
            bz_growth_guide_base.producto,
            bz_growth_guide_base.batch,
            bz_growth_guide_base.concepto,
            bz_growth_guide_base.variant,
            bz_growth_guide_base.nivel_conciencia,
            bz_growth_guide_base.angulo,
            bz_growth_guide_base.variable_mensaje,
            bz_growth_guide_base.guion,
            bz_growth_guide_base.contenido_visual,
            bz_growth_guide_base.formato,
            bz_growth_guide_base.valencia,
            bz_growth_guide_base.emocion,
            bz_growth_guide_base.tipo_ad,
            bz_growth_guide_base.avatar,
            bz_growth_guide_base.mass_desire,
            bz_growth_guide_base.copy_creativo,
            bz_growth_guide_base.avatar_id,
            bz_growth_guide_base.deseo_id,
            bz_growth_guide_base.angulo_id,
            bz_growth_guide_base.apuesta,
            bz_growth_guide_base.apuesta_autor,
            bz_growth_guide_base.apuesta_ts,
            bz_growth_guide_base.apuesta_acerto,
            bz_growth_guide_base.apuesta_claude,
            bz_growth_guide_base.apuesta_claude_ts,
            bz_growth_guide_base.funcionamiento,
            bz_growth_guide_base.funcionamiento_autor,
            bz_growth_guide_base.funcionamiento_ts,
            bz_growth_guide_base.funcionamiento_claude,
            bz_growth_guide_base.funcionamiento_claude_ts,
            bz_growth_guide_base.learnings,
            bz_growth_guide_base.gg_status,
            bz_growth_guide_base.veredicto_manual,
            bz_growth_guide_base.veredicto_autor,
            bz_growth_guide_base.veredicto_fecha,
            bz_growth_guide_base.tipo_destino,
            bz_growth_guide_base.destino_url,
            bz_growth_guide_base.destino_detalle,
            bz_growth_guide_base.brief_id,
            bz_growth_guide_base.brief_link,
            bz_growth_guide_base.drive_file_id,
            bz_growth_guide_base.preview_url,
            bz_growth_guide_base.thumb_url,
            bz_growth_guide_base.fecha_lanzamiento,
            bz_growth_guide_base.created_time,
            bz_growth_guide_base.estado,
            bz_growth_guide_base.created_at,
            bz_growth_guide_base.updated_at,
            bz_growth_guide_base.tipo_creacion,
            bz_growth_guide_base.avatar_research,
            bz_growth_guide_base.avatar_codigo,
            bz_growth_guide_base.avatar_compliance,
            bz_growth_guide_base.deseo_research,
            bz_growth_guide_base.angulo_research,
            bz_growth_guide_base.es_brief,
            bz_growth_guide_base.gasto,
            bz_growth_guide_base.facturacion,
            bz_growth_guide_base.compras,
            bz_growth_guide_base.primer_dia,
            bz_growth_guide_base.ultimo_dia,
            bz_growth_guide_base.ultimo_dia_con_gasto,
            bz_growth_guide_base.dias_con_gasto,
            bz_growth_guide_base.dias_vida,
            bz_growth_guide_base.dias_sin_gastar,
            bz_growth_guide_base.roas,
            bz_growth_guide_base.bep,
            bz_growth_guide_base.roas_winning,
            bz_growth_guide_base.dias_revisar,
            bz_growth_guide_base.dias_veredicto,
            bz_growth_guide_base.profit,
            bz_growth_guide_base.veredicto_auto,
            bz_growth_guide_base.veredicto,
            bz_growth_guide_base.veredicto_es_override,
            bz_growth_guide_base.no_gasto,
            bz_growth_guide_base.toca_revisar,
            bz_growth_guide_base.revision_atrasada,
            bz_growth_guide_base.sin_apuesta_equipo,
            bz_growth_guide_base.sin_apuesta_claude,
            bz_growth_guide_base.sin_func_equipo,
            bz_growth_guide_base.sin_func_claude,
            bz_growth_guide_base.toca_explicar_funcionamiento,
            bz_growth_guide_base.sin_research,
            bz_growth_guide_base.registry_id
           FROM bz_growth_guide_base
          WHERE NOT bz_growth_guide_base.es_brief
        ), d AS (
         SELECT 'Global'::text AS dimension,
            'Todos'::text AS valor,
            base.id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.ad_status,
            base.producto,
            base.batch,
            base.concepto,
            base.variant,
            base.nivel_conciencia,
            base.angulo,
            base.variable_mensaje,
            base.guion,
            base.contenido_visual,
            base.formato,
            base.valencia,
            base.emocion,
            base.tipo_ad,
            base.avatar,
            base.mass_desire,
            base.copy_creativo,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.apuesta,
            base.apuesta_autor,
            base.apuesta_ts,
            base.apuesta_acerto,
            base.apuesta_claude,
            base.apuesta_claude_ts,
            base.funcionamiento,
            base.funcionamiento_autor,
            base.funcionamiento_ts,
            base.funcionamiento_claude,
            base.funcionamiento_claude_ts,
            base.learnings,
            base.gg_status,
            base.veredicto_manual,
            base.veredicto_autor,
            base.veredicto_fecha,
            base.tipo_destino,
            base.destino_url,
            base.destino_detalle,
            base.brief_id,
            base.brief_link,
            base.drive_file_id,
            base.preview_url,
            base.thumb_url,
            base.fecha_lanzamiento,
            base.created_time,
            base.estado,
            base.created_at,
            base.updated_at,
            base.tipo_creacion,
            base.avatar_research,
            base.avatar_codigo,
            base.avatar_compliance,
            base.deseo_research,
            base.angulo_research,
            base.es_brief,
            base.gasto,
            base.facturacion,
            base.compras,
            base.primer_dia,
            base.ultimo_dia,
            base.ultimo_dia_con_gasto,
            base.dias_con_gasto,
            base.dias_vida,
            base.dias_sin_gastar,
            base.roas,
            base.bep,
            base.roas_winning,
            base.dias_revisar,
            base.dias_veredicto,
            base.profit,
            base.veredicto_auto,
            base.veredicto,
            base.veredicto_es_override,
            base.no_gasto,
            base.toca_revisar,
            base.revision_atrasada,
            base.sin_apuesta_equipo,
            base.sin_apuesta_claude,
            base.sin_func_equipo,
            base.sin_func_claude,
            base.toca_explicar_funcionamiento,
            base.sin_research,
            base.registry_id
           FROM base
        UNION ALL
         SELECT 'Producto'::text,
            bz_norm_prod(base.producto) AS bz_norm_prod,
            base.id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.ad_status,
            base.producto,
            base.batch,
            base.concepto,
            base.variant,
            base.nivel_conciencia,
            base.angulo,
            base.variable_mensaje,
            base.guion,
            base.contenido_visual,
            base.formato,
            base.valencia,
            base.emocion,
            base.tipo_ad,
            base.avatar,
            base.mass_desire,
            base.copy_creativo,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.apuesta,
            base.apuesta_autor,
            base.apuesta_ts,
            base.apuesta_acerto,
            base.apuesta_claude,
            base.apuesta_claude_ts,
            base.funcionamiento,
            base.funcionamiento_autor,
            base.funcionamiento_ts,
            base.funcionamiento_claude,
            base.funcionamiento_claude_ts,
            base.learnings,
            base.gg_status,
            base.veredicto_manual,
            base.veredicto_autor,
            base.veredicto_fecha,
            base.tipo_destino,
            base.destino_url,
            base.destino_detalle,
            base.brief_id,
            base.brief_link,
            base.drive_file_id,
            base.preview_url,
            base.thumb_url,
            base.fecha_lanzamiento,
            base.created_time,
            base.estado,
            base.created_at,
            base.updated_at,
            base.tipo_creacion,
            base.avatar_research,
            base.avatar_codigo,
            base.avatar_compliance,
            base.deseo_research,
            base.angulo_research,
            base.es_brief,
            base.gasto,
            base.facturacion,
            base.compras,
            base.primer_dia,
            base.ultimo_dia,
            base.ultimo_dia_con_gasto,
            base.dias_con_gasto,
            base.dias_vida,
            base.dias_sin_gastar,
            base.roas,
            base.bep,
            base.roas_winning,
            base.dias_revisar,
            base.dias_veredicto,
            base.profit,
            base.veredicto_auto,
            base.veredicto,
            base.veredicto_es_override,
            base.no_gasto,
            base.toca_revisar,
            base.revision_atrasada,
            base.sin_apuesta_equipo,
            base.sin_apuesta_claude,
            base.sin_func_equipo,
            base.sin_func_claude,
            base.toca_explicar_funcionamiento,
            base.sin_research,
            base.registry_id
           FROM base
        UNION ALL
         SELECT 'Campaña'::text,
            COALESCE(base.campana, '(sin campaña)'::text) AS "coalesce",
            base.id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.ad_status,
            base.producto,
            base.batch,
            base.concepto,
            base.variant,
            base.nivel_conciencia,
            base.angulo,
            base.variable_mensaje,
            base.guion,
            base.contenido_visual,
            base.formato,
            base.valencia,
            base.emocion,
            base.tipo_ad,
            base.avatar,
            base.mass_desire,
            base.copy_creativo,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.apuesta,
            base.apuesta_autor,
            base.apuesta_ts,
            base.apuesta_acerto,
            base.apuesta_claude,
            base.apuesta_claude_ts,
            base.funcionamiento,
            base.funcionamiento_autor,
            base.funcionamiento_ts,
            base.funcionamiento_claude,
            base.funcionamiento_claude_ts,
            base.learnings,
            base.gg_status,
            base.veredicto_manual,
            base.veredicto_autor,
            base.veredicto_fecha,
            base.tipo_destino,
            base.destino_url,
            base.destino_detalle,
            base.brief_id,
            base.brief_link,
            base.drive_file_id,
            base.preview_url,
            base.thumb_url,
            base.fecha_lanzamiento,
            base.created_time,
            base.estado,
            base.created_at,
            base.updated_at,
            base.tipo_creacion,
            base.avatar_research,
            base.avatar_codigo,
            base.avatar_compliance,
            base.deseo_research,
            base.angulo_research,
            base.es_brief,
            base.gasto,
            base.facturacion,
            base.compras,
            base.primer_dia,
            base.ultimo_dia,
            base.ultimo_dia_con_gasto,
            base.dias_con_gasto,
            base.dias_vida,
            base.dias_sin_gastar,
            base.roas,
            base.bep,
            base.roas_winning,
            base.dias_revisar,
            base.dias_veredicto,
            base.profit,
            base.veredicto_auto,
            base.veredicto,
            base.veredicto_es_override,
            base.no_gasto,
            base.toca_revisar,
            base.revision_atrasada,
            base.sin_apuesta_equipo,
            base.sin_apuesta_claude,
            base.sin_func_equipo,
            base.sin_func_claude,
            base.toca_explicar_funcionamiento,
            base.sin_research,
            base.registry_id
           FROM base
        UNION ALL
         SELECT 'Avatar'::text,
            COALESCE(base.avatar_research, '(sin research)'::text) AS "coalesce",
            base.id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.ad_status,
            base.producto,
            base.batch,
            base.concepto,
            base.variant,
            base.nivel_conciencia,
            base.angulo,
            base.variable_mensaje,
            base.guion,
            base.contenido_visual,
            base.formato,
            base.valencia,
            base.emocion,
            base.tipo_ad,
            base.avatar,
            base.mass_desire,
            base.copy_creativo,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.apuesta,
            base.apuesta_autor,
            base.apuesta_ts,
            base.apuesta_acerto,
            base.apuesta_claude,
            base.apuesta_claude_ts,
            base.funcionamiento,
            base.funcionamiento_autor,
            base.funcionamiento_ts,
            base.funcionamiento_claude,
            base.funcionamiento_claude_ts,
            base.learnings,
            base.gg_status,
            base.veredicto_manual,
            base.veredicto_autor,
            base.veredicto_fecha,
            base.tipo_destino,
            base.destino_url,
            base.destino_detalle,
            base.brief_id,
            base.brief_link,
            base.drive_file_id,
            base.preview_url,
            base.thumb_url,
            base.fecha_lanzamiento,
            base.created_time,
            base.estado,
            base.created_at,
            base.updated_at,
            base.tipo_creacion,
            base.avatar_research,
            base.avatar_codigo,
            base.avatar_compliance,
            base.deseo_research,
            base.angulo_research,
            base.es_brief,
            base.gasto,
            base.facturacion,
            base.compras,
            base.primer_dia,
            base.ultimo_dia,
            base.ultimo_dia_con_gasto,
            base.dias_con_gasto,
            base.dias_vida,
            base.dias_sin_gastar,
            base.roas,
            base.bep,
            base.roas_winning,
            base.dias_revisar,
            base.dias_veredicto,
            base.profit,
            base.veredicto_auto,
            base.veredicto,
            base.veredicto_es_override,
            base.no_gasto,
            base.toca_revisar,
            base.revision_atrasada,
            base.sin_apuesta_equipo,
            base.sin_apuesta_claude,
            base.sin_func_equipo,
            base.sin_func_claude,
            base.toca_explicar_funcionamiento,
            base.sin_research,
            base.registry_id
           FROM base
        UNION ALL
         SELECT 'Awareness'::text,
            bz_norm_con(base.nivel_conciencia) AS bz_norm_con,
            base.id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.ad_status,
            base.producto,
            base.batch,
            base.concepto,
            base.variant,
            base.nivel_conciencia,
            base.angulo,
            base.variable_mensaje,
            base.guion,
            base.contenido_visual,
            base.formato,
            base.valencia,
            base.emocion,
            base.tipo_ad,
            base.avatar,
            base.mass_desire,
            base.copy_creativo,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.apuesta,
            base.apuesta_autor,
            base.apuesta_ts,
            base.apuesta_acerto,
            base.apuesta_claude,
            base.apuesta_claude_ts,
            base.funcionamiento,
            base.funcionamiento_autor,
            base.funcionamiento_ts,
            base.funcionamiento_claude,
            base.funcionamiento_claude_ts,
            base.learnings,
            base.gg_status,
            base.veredicto_manual,
            base.veredicto_autor,
            base.veredicto_fecha,
            base.tipo_destino,
            base.destino_url,
            base.destino_detalle,
            base.brief_id,
            base.brief_link,
            base.drive_file_id,
            base.preview_url,
            base.thumb_url,
            base.fecha_lanzamiento,
            base.created_time,
            base.estado,
            base.created_at,
            base.updated_at,
            base.tipo_creacion,
            base.avatar_research,
            base.avatar_codigo,
            base.avatar_compliance,
            base.deseo_research,
            base.angulo_research,
            base.es_brief,
            base.gasto,
            base.facturacion,
            base.compras,
            base.primer_dia,
            base.ultimo_dia,
            base.ultimo_dia_con_gasto,
            base.dias_con_gasto,
            base.dias_vida,
            base.dias_sin_gastar,
            base.roas,
            base.bep,
            base.roas_winning,
            base.dias_revisar,
            base.dias_veredicto,
            base.profit,
            base.veredicto_auto,
            base.veredicto,
            base.veredicto_es_override,
            base.no_gasto,
            base.toca_revisar,
            base.revision_atrasada,
            base.sin_apuesta_equipo,
            base.sin_apuesta_claude,
            base.sin_func_equipo,
            base.sin_func_claude,
            base.toca_explicar_funcionamiento,
            base.sin_research,
            base.registry_id
           FROM base
        UNION ALL
         SELECT 'Mass Desire'::text,
            COALESCE(base.deseo_research, '(sin research)'::text) AS "coalesce",
            base.id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.ad_status,
            base.producto,
            base.batch,
            base.concepto,
            base.variant,
            base.nivel_conciencia,
            base.angulo,
            base.variable_mensaje,
            base.guion,
            base.contenido_visual,
            base.formato,
            base.valencia,
            base.emocion,
            base.tipo_ad,
            base.avatar,
            base.mass_desire,
            base.copy_creativo,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.apuesta,
            base.apuesta_autor,
            base.apuesta_ts,
            base.apuesta_acerto,
            base.apuesta_claude,
            base.apuesta_claude_ts,
            base.funcionamiento,
            base.funcionamiento_autor,
            base.funcionamiento_ts,
            base.funcionamiento_claude,
            base.funcionamiento_claude_ts,
            base.learnings,
            base.gg_status,
            base.veredicto_manual,
            base.veredicto_autor,
            base.veredicto_fecha,
            base.tipo_destino,
            base.destino_url,
            base.destino_detalle,
            base.brief_id,
            base.brief_link,
            base.drive_file_id,
            base.preview_url,
            base.thumb_url,
            base.fecha_lanzamiento,
            base.created_time,
            base.estado,
            base.created_at,
            base.updated_at,
            base.tipo_creacion,
            base.avatar_research,
            base.avatar_codigo,
            base.avatar_compliance,
            base.deseo_research,
            base.angulo_research,
            base.es_brief,
            base.gasto,
            base.facturacion,
            base.compras,
            base.primer_dia,
            base.ultimo_dia,
            base.ultimo_dia_con_gasto,
            base.dias_con_gasto,
            base.dias_vida,
            base.dias_sin_gastar,
            base.roas,
            base.bep,
            base.roas_winning,
            base.dias_revisar,
            base.dias_veredicto,
            base.profit,
            base.veredicto_auto,
            base.veredicto,
            base.veredicto_es_override,
            base.no_gasto,
            base.toca_revisar,
            base.revision_atrasada,
            base.sin_apuesta_equipo,
            base.sin_apuesta_claude,
            base.sin_func_equipo,
            base.sin_func_claude,
            base.toca_explicar_funcionamiento,
            base.sin_research,
            base.registry_id
           FROM base
        UNION ALL
         SELECT 'Ángulo research'::text,
            COALESCE(base.angulo_research, '(sin research)'::text) AS "coalesce",
            base.id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.ad_status,
            base.producto,
            base.batch,
            base.concepto,
            base.variant,
            base.nivel_conciencia,
            base.angulo,
            base.variable_mensaje,
            base.guion,
            base.contenido_visual,
            base.formato,
            base.valencia,
            base.emocion,
            base.tipo_ad,
            base.avatar,
            base.mass_desire,
            base.copy_creativo,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.apuesta,
            base.apuesta_autor,
            base.apuesta_ts,
            base.apuesta_acerto,
            base.apuesta_claude,
            base.apuesta_claude_ts,
            base.funcionamiento,
            base.funcionamiento_autor,
            base.funcionamiento_ts,
            base.funcionamiento_claude,
            base.funcionamiento_claude_ts,
            base.learnings,
            base.gg_status,
            base.veredicto_manual,
            base.veredicto_autor,
            base.veredicto_fecha,
            base.tipo_destino,
            base.destino_url,
            base.destino_detalle,
            base.brief_id,
            base.brief_link,
            base.drive_file_id,
            base.preview_url,
            base.thumb_url,
            base.fecha_lanzamiento,
            base.created_time,
            base.estado,
            base.created_at,
            base.updated_at,
            base.tipo_creacion,
            base.avatar_research,
            base.avatar_codigo,
            base.avatar_compliance,
            base.deseo_research,
            base.angulo_research,
            base.es_brief,
            base.gasto,
            base.facturacion,
            base.compras,
            base.primer_dia,
            base.ultimo_dia,
            base.ultimo_dia_con_gasto,
            base.dias_con_gasto,
            base.dias_vida,
            base.dias_sin_gastar,
            base.roas,
            base.bep,
            base.roas_winning,
            base.dias_revisar,
            base.dias_veredicto,
            base.profit,
            base.veredicto_auto,
            base.veredicto,
            base.veredicto_es_override,
            base.no_gasto,
            base.toca_revisar,
            base.revision_atrasada,
            base.sin_apuesta_equipo,
            base.sin_apuesta_claude,
            base.sin_func_equipo,
            base.sin_func_claude,
            base.toca_explicar_funcionamiento,
            base.sin_research,
            base.registry_id
           FROM base
        UNION ALL
         SELECT 'Ángulo (texto)'::text,
            COALESCE(base.angulo, '(sin mapear)'::text) AS "coalesce",
            base.id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.ad_status,
            base.producto,
            base.batch,
            base.concepto,
            base.variant,
            base.nivel_conciencia,
            base.angulo,
            base.variable_mensaje,
            base.guion,
            base.contenido_visual,
            base.formato,
            base.valencia,
            base.emocion,
            base.tipo_ad,
            base.avatar,
            base.mass_desire,
            base.copy_creativo,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.apuesta,
            base.apuesta_autor,
            base.apuesta_ts,
            base.apuesta_acerto,
            base.apuesta_claude,
            base.apuesta_claude_ts,
            base.funcionamiento,
            base.funcionamiento_autor,
            base.funcionamiento_ts,
            base.funcionamiento_claude,
            base.funcionamiento_claude_ts,
            base.learnings,
            base.gg_status,
            base.veredicto_manual,
            base.veredicto_autor,
            base.veredicto_fecha,
            base.tipo_destino,
            base.destino_url,
            base.destino_detalle,
            base.brief_id,
            base.brief_link,
            base.drive_file_id,
            base.preview_url,
            base.thumb_url,
            base.fecha_lanzamiento,
            base.created_time,
            base.estado,
            base.created_at,
            base.updated_at,
            base.tipo_creacion,
            base.avatar_research,
            base.avatar_codigo,
            base.avatar_compliance,
            base.deseo_research,
            base.angulo_research,
            base.es_brief,
            base.gasto,
            base.facturacion,
            base.compras,
            base.primer_dia,
            base.ultimo_dia,
            base.ultimo_dia_con_gasto,
            base.dias_con_gasto,
            base.dias_vida,
            base.dias_sin_gastar,
            base.roas,
            base.bep,
            base.roas_winning,
            base.dias_revisar,
            base.dias_veredicto,
            base.profit,
            base.veredicto_auto,
            base.veredicto,
            base.veredicto_es_override,
            base.no_gasto,
            base.toca_revisar,
            base.revision_atrasada,
            base.sin_apuesta_equipo,
            base.sin_apuesta_claude,
            base.sin_func_equipo,
            base.sin_func_claude,
            base.toca_explicar_funcionamiento,
            base.sin_research,
            base.registry_id
           FROM base
        UNION ALL
         SELECT 'Tipo de Ad'::text,
            COALESCE(base.tipo_ad, '(sin mapear)'::text) AS "coalesce",
            base.id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.ad_status,
            base.producto,
            base.batch,
            base.concepto,
            base.variant,
            base.nivel_conciencia,
            base.angulo,
            base.variable_mensaje,
            base.guion,
            base.contenido_visual,
            base.formato,
            base.valencia,
            base.emocion,
            base.tipo_ad,
            base.avatar,
            base.mass_desire,
            base.copy_creativo,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.apuesta,
            base.apuesta_autor,
            base.apuesta_ts,
            base.apuesta_acerto,
            base.apuesta_claude,
            base.apuesta_claude_ts,
            base.funcionamiento,
            base.funcionamiento_autor,
            base.funcionamiento_ts,
            base.funcionamiento_claude,
            base.funcionamiento_claude_ts,
            base.learnings,
            base.gg_status,
            base.veredicto_manual,
            base.veredicto_autor,
            base.veredicto_fecha,
            base.tipo_destino,
            base.destino_url,
            base.destino_detalle,
            base.brief_id,
            base.brief_link,
            base.drive_file_id,
            base.preview_url,
            base.thumb_url,
            base.fecha_lanzamiento,
            base.created_time,
            base.estado,
            base.created_at,
            base.updated_at,
            base.tipo_creacion,
            base.avatar_research,
            base.avatar_codigo,
            base.avatar_compliance,
            base.deseo_research,
            base.angulo_research,
            base.es_brief,
            base.gasto,
            base.facturacion,
            base.compras,
            base.primer_dia,
            base.ultimo_dia,
            base.ultimo_dia_con_gasto,
            base.dias_con_gasto,
            base.dias_vida,
            base.dias_sin_gastar,
            base.roas,
            base.bep,
            base.roas_winning,
            base.dias_revisar,
            base.dias_veredicto,
            base.profit,
            base.veredicto_auto,
            base.veredicto,
            base.veredicto_es_override,
            base.no_gasto,
            base.toca_revisar,
            base.revision_atrasada,
            base.sin_apuesta_equipo,
            base.sin_apuesta_claude,
            base.sin_func_equipo,
            base.sin_func_claude,
            base.toca_explicar_funcionamiento,
            base.sin_research,
            base.registry_id
           FROM base
        UNION ALL
         SELECT 'Formato'::text,
            COALESCE(base.formato, '(sin mapear)'::text) AS "coalesce",
            base.id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.ad_status,
            base.producto,
            base.batch,
            base.concepto,
            base.variant,
            base.nivel_conciencia,
            base.angulo,
            base.variable_mensaje,
            base.guion,
            base.contenido_visual,
            base.formato,
            base.valencia,
            base.emocion,
            base.tipo_ad,
            base.avatar,
            base.mass_desire,
            base.copy_creativo,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.apuesta,
            base.apuesta_autor,
            base.apuesta_ts,
            base.apuesta_acerto,
            base.apuesta_claude,
            base.apuesta_claude_ts,
            base.funcionamiento,
            base.funcionamiento_autor,
            base.funcionamiento_ts,
            base.funcionamiento_claude,
            base.funcionamiento_claude_ts,
            base.learnings,
            base.gg_status,
            base.veredicto_manual,
            base.veredicto_autor,
            base.veredicto_fecha,
            base.tipo_destino,
            base.destino_url,
            base.destino_detalle,
            base.brief_id,
            base.brief_link,
            base.drive_file_id,
            base.preview_url,
            base.thumb_url,
            base.fecha_lanzamiento,
            base.created_time,
            base.estado,
            base.created_at,
            base.updated_at,
            base.tipo_creacion,
            base.avatar_research,
            base.avatar_codigo,
            base.avatar_compliance,
            base.deseo_research,
            base.angulo_research,
            base.es_brief,
            base.gasto,
            base.facturacion,
            base.compras,
            base.primer_dia,
            base.ultimo_dia,
            base.ultimo_dia_con_gasto,
            base.dias_con_gasto,
            base.dias_vida,
            base.dias_sin_gastar,
            base.roas,
            base.bep,
            base.roas_winning,
            base.dias_revisar,
            base.dias_veredicto,
            base.profit,
            base.veredicto_auto,
            base.veredicto,
            base.veredicto_es_override,
            base.no_gasto,
            base.toca_revisar,
            base.revision_atrasada,
            base.sin_apuesta_equipo,
            base.sin_apuesta_claude,
            base.sin_func_equipo,
            base.sin_func_claude,
            base.toca_explicar_funcionamiento,
            base.sin_research,
            base.registry_id
           FROM base
        UNION ALL
         SELECT 'Emoción'::text,
            COALESCE(base.emocion, '(sin mapear)'::text) AS "coalesce",
            base.id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.ad_status,
            base.producto,
            base.batch,
            base.concepto,
            base.variant,
            base.nivel_conciencia,
            base.angulo,
            base.variable_mensaje,
            base.guion,
            base.contenido_visual,
            base.formato,
            base.valencia,
            base.emocion,
            base.tipo_ad,
            base.avatar,
            base.mass_desire,
            base.copy_creativo,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.apuesta,
            base.apuesta_autor,
            base.apuesta_ts,
            base.apuesta_acerto,
            base.apuesta_claude,
            base.apuesta_claude_ts,
            base.funcionamiento,
            base.funcionamiento_autor,
            base.funcionamiento_ts,
            base.funcionamiento_claude,
            base.funcionamiento_claude_ts,
            base.learnings,
            base.gg_status,
            base.veredicto_manual,
            base.veredicto_autor,
            base.veredicto_fecha,
            base.tipo_destino,
            base.destino_url,
            base.destino_detalle,
            base.brief_id,
            base.brief_link,
            base.drive_file_id,
            base.preview_url,
            base.thumb_url,
            base.fecha_lanzamiento,
            base.created_time,
            base.estado,
            base.created_at,
            base.updated_at,
            base.tipo_creacion,
            base.avatar_research,
            base.avatar_codigo,
            base.avatar_compliance,
            base.deseo_research,
            base.angulo_research,
            base.es_brief,
            base.gasto,
            base.facturacion,
            base.compras,
            base.primer_dia,
            base.ultimo_dia,
            base.ultimo_dia_con_gasto,
            base.dias_con_gasto,
            base.dias_vida,
            base.dias_sin_gastar,
            base.roas,
            base.bep,
            base.roas_winning,
            base.dias_revisar,
            base.dias_veredicto,
            base.profit,
            base.veredicto_auto,
            base.veredicto,
            base.veredicto_es_override,
            base.no_gasto,
            base.toca_revisar,
            base.revision_atrasada,
            base.sin_apuesta_equipo,
            base.sin_apuesta_claude,
            base.sin_func_equipo,
            base.sin_func_claude,
            base.toca_explicar_funcionamiento,
            base.sin_research,
            base.registry_id
           FROM base
        UNION ALL
         SELECT 'Valencia'::text,
            COALESCE(base.valencia, '(sin mapear)'::text) AS "coalesce",
            base.id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.ad_status,
            base.producto,
            base.batch,
            base.concepto,
            base.variant,
            base.nivel_conciencia,
            base.angulo,
            base.variable_mensaje,
            base.guion,
            base.contenido_visual,
            base.formato,
            base.valencia,
            base.emocion,
            base.tipo_ad,
            base.avatar,
            base.mass_desire,
            base.copy_creativo,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.apuesta,
            base.apuesta_autor,
            base.apuesta_ts,
            base.apuesta_acerto,
            base.apuesta_claude,
            base.apuesta_claude_ts,
            base.funcionamiento,
            base.funcionamiento_autor,
            base.funcionamiento_ts,
            base.funcionamiento_claude,
            base.funcionamiento_claude_ts,
            base.learnings,
            base.gg_status,
            base.veredicto_manual,
            base.veredicto_autor,
            base.veredicto_fecha,
            base.tipo_destino,
            base.destino_url,
            base.destino_detalle,
            base.brief_id,
            base.brief_link,
            base.drive_file_id,
            base.preview_url,
            base.thumb_url,
            base.fecha_lanzamiento,
            base.created_time,
            base.estado,
            base.created_at,
            base.updated_at,
            base.tipo_creacion,
            base.avatar_research,
            base.avatar_codigo,
            base.avatar_compliance,
            base.deseo_research,
            base.angulo_research,
            base.es_brief,
            base.gasto,
            base.facturacion,
            base.compras,
            base.primer_dia,
            base.ultimo_dia,
            base.ultimo_dia_con_gasto,
            base.dias_con_gasto,
            base.dias_vida,
            base.dias_sin_gastar,
            base.roas,
            base.bep,
            base.roas_winning,
            base.dias_revisar,
            base.dias_veredicto,
            base.profit,
            base.veredicto_auto,
            base.veredicto,
            base.veredicto_es_override,
            base.no_gasto,
            base.toca_revisar,
            base.revision_atrasada,
            base.sin_apuesta_equipo,
            base.sin_apuesta_claude,
            base.sin_func_equipo,
            base.sin_func_claude,
            base.toca_explicar_funcionamiento,
            base.sin_research,
            base.registry_id
           FROM base
        UNION ALL
         SELECT 'Batch'::text,
            COALESCE(base.batch, '(sin mapear)'::text) AS "coalesce",
            base.id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.ad_status,
            base.producto,
            base.batch,
            base.concepto,
            base.variant,
            base.nivel_conciencia,
            base.angulo,
            base.variable_mensaje,
            base.guion,
            base.contenido_visual,
            base.formato,
            base.valencia,
            base.emocion,
            base.tipo_ad,
            base.avatar,
            base.mass_desire,
            base.copy_creativo,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.apuesta,
            base.apuesta_autor,
            base.apuesta_ts,
            base.apuesta_acerto,
            base.apuesta_claude,
            base.apuesta_claude_ts,
            base.funcionamiento,
            base.funcionamiento_autor,
            base.funcionamiento_ts,
            base.funcionamiento_claude,
            base.funcionamiento_claude_ts,
            base.learnings,
            base.gg_status,
            base.veredicto_manual,
            base.veredicto_autor,
            base.veredicto_fecha,
            base.tipo_destino,
            base.destino_url,
            base.destino_detalle,
            base.brief_id,
            base.brief_link,
            base.drive_file_id,
            base.preview_url,
            base.thumb_url,
            base.fecha_lanzamiento,
            base.created_time,
            base.estado,
            base.created_at,
            base.updated_at,
            base.tipo_creacion,
            base.avatar_research,
            base.avatar_codigo,
            base.avatar_compliance,
            base.deseo_research,
            base.angulo_research,
            base.es_brief,
            base.gasto,
            base.facturacion,
            base.compras,
            base.primer_dia,
            base.ultimo_dia,
            base.ultimo_dia_con_gasto,
            base.dias_con_gasto,
            base.dias_vida,
            base.dias_sin_gastar,
            base.roas,
            base.bep,
            base.roas_winning,
            base.dias_revisar,
            base.dias_veredicto,
            base.profit,
            base.veredicto_auto,
            base.veredicto,
            base.veredicto_es_override,
            base.no_gasto,
            base.toca_revisar,
            base.revision_atrasada,
            base.sin_apuesta_equipo,
            base.sin_apuesta_claude,
            base.sin_func_equipo,
            base.sin_func_claude,
            base.toca_explicar_funcionamiento,
            base.sin_research,
            base.registry_id
           FROM base
        UNION ALL
         SELECT 'Destino'::text,
            COALESCE(base.tipo_destino, '(sin mapear)'::text) AS "coalesce",
            base.id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.ad_status,
            base.producto,
            base.batch,
            base.concepto,
            base.variant,
            base.nivel_conciencia,
            base.angulo,
            base.variable_mensaje,
            base.guion,
            base.contenido_visual,
            base.formato,
            base.valencia,
            base.emocion,
            base.tipo_ad,
            base.avatar,
            base.mass_desire,
            base.copy_creativo,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.apuesta,
            base.apuesta_autor,
            base.apuesta_ts,
            base.apuesta_acerto,
            base.apuesta_claude,
            base.apuesta_claude_ts,
            base.funcionamiento,
            base.funcionamiento_autor,
            base.funcionamiento_ts,
            base.funcionamiento_claude,
            base.funcionamiento_claude_ts,
            base.learnings,
            base.gg_status,
            base.veredicto_manual,
            base.veredicto_autor,
            base.veredicto_fecha,
            base.tipo_destino,
            base.destino_url,
            base.destino_detalle,
            base.brief_id,
            base.brief_link,
            base.drive_file_id,
            base.preview_url,
            base.thumb_url,
            base.fecha_lanzamiento,
            base.created_time,
            base.estado,
            base.created_at,
            base.updated_at,
            base.tipo_creacion,
            base.avatar_research,
            base.avatar_codigo,
            base.avatar_compliance,
            base.deseo_research,
            base.angulo_research,
            base.es_brief,
            base.gasto,
            base.facturacion,
            base.compras,
            base.primer_dia,
            base.ultimo_dia,
            base.ultimo_dia_con_gasto,
            base.dias_con_gasto,
            base.dias_vida,
            base.dias_sin_gastar,
            base.roas,
            base.bep,
            base.roas_winning,
            base.dias_revisar,
            base.dias_veredicto,
            base.profit,
            base.veredicto_auto,
            base.veredicto,
            base.veredicto_es_override,
            base.no_gasto,
            base.toca_revisar,
            base.revision_atrasada,
            base.sin_apuesta_equipo,
            base.sin_apuesta_claude,
            base.sin_func_equipo,
            base.sin_func_claude,
            base.toca_explicar_funcionamiento,
            base.sin_research,
            base.registry_id
           FROM base
        UNION ALL
         SELECT 'Origen creativo'::text,
            COALESCE(base.tipo_creacion, '(sin mapear)'::text) AS "coalesce",
            base.id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.ad_status,
            base.producto,
            base.batch,
            base.concepto,
            base.variant,
            base.nivel_conciencia,
            base.angulo,
            base.variable_mensaje,
            base.guion,
            base.contenido_visual,
            base.formato,
            base.valencia,
            base.emocion,
            base.tipo_ad,
            base.avatar,
            base.mass_desire,
            base.copy_creativo,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.apuesta,
            base.apuesta_autor,
            base.apuesta_ts,
            base.apuesta_acerto,
            base.apuesta_claude,
            base.apuesta_claude_ts,
            base.funcionamiento,
            base.funcionamiento_autor,
            base.funcionamiento_ts,
            base.funcionamiento_claude,
            base.funcionamiento_claude_ts,
            base.learnings,
            base.gg_status,
            base.veredicto_manual,
            base.veredicto_autor,
            base.veredicto_fecha,
            base.tipo_destino,
            base.destino_url,
            base.destino_detalle,
            base.brief_id,
            base.brief_link,
            base.drive_file_id,
            base.preview_url,
            base.thumb_url,
            base.fecha_lanzamiento,
            base.created_time,
            base.estado,
            base.created_at,
            base.updated_at,
            base.tipo_creacion,
            base.avatar_research,
            base.avatar_codigo,
            base.avatar_compliance,
            base.deseo_research,
            base.angulo_research,
            base.es_brief,
            base.gasto,
            base.facturacion,
            base.compras,
            base.primer_dia,
            base.ultimo_dia,
            base.ultimo_dia_con_gasto,
            base.dias_con_gasto,
            base.dias_vida,
            base.dias_sin_gastar,
            base.roas,
            base.bep,
            base.roas_winning,
            base.dias_revisar,
            base.dias_veredicto,
            base.profit,
            base.veredicto_auto,
            base.veredicto,
            base.veredicto_es_override,
            base.no_gasto,
            base.toca_revisar,
            base.revision_atrasada,
            base.sin_apuesta_equipo,
            base.sin_apuesta_claude,
            base.sin_func_equipo,
            base.sin_func_claude,
            base.toca_explicar_funcionamiento,
            base.sin_research,
            base.registry_id
           FROM base
        )
 SELECT dimension,
    valor,
    count(*) AS ads_lanzados,
    count(*) FILTER (WHERE veredicto = ANY (ARRAY['Winning'::text, 'Losing'::text])) AS ads_juzgados,
    count(*) FILTER (WHERE veredicto = 'Ramp'::text) AS en_ramp,
    count(*) FILTER (WHERE veredicto = 'En revisión'::text) AS en_revision,
    count(*) FILTER (WHERE veredicto = 'Winning'::text) AS winning,
    count(*) FILTER (WHERE veredicto = 'Losing'::text) AS losing,
    count(*) FILTER (WHERE no_gasto) AS sin_gasto,
    round(count(*) FILTER (WHERE veredicto = 'Winning'::text)::numeric / NULLIF(count(*) FILTER (WHERE veredicto = ANY (ARRAY['Winning'::text, 'Losing'::text])), 0)::numeric, 4) AS hit_rate,
        CASE
            WHEN count(*) FILTER (WHERE veredicto = 'Winning'::text) > 0 THEN round(count(*) FILTER (WHERE veredicto = ANY (ARRAY['Winning'::text, 'Losing'::text]))::numeric / count(*) FILTER (WHERE veredicto = 'Winning'::text)::numeric, 1)
            ELSE NULL::numeric
        END AS lanzar_para_1_ganador,
    round(count(*) FILTER (WHERE no_gasto)::numeric / NULLIF(count(*) FILTER (WHERE veredicto = 'Losing'::text), 0)::numeric, 4) AS losing_por_no_gastar,
    sum(gasto) AS gasto,
    sum(facturacion) AS facturacion,
    sum(profit) AS profit,
    round(sum(facturacion) / NULLIF(sum(gasto), 0::numeric), 2) AS roas,
    count(*) FILTER (WHERE NOT sin_apuesta_equipo) AS con_apuesta_equipo,
    round(count(*) FILTER (WHERE NOT sin_apuesta_equipo)::numeric / NULLIF(count(*), 0)::numeric, 4) AS cobertura_apuesta_equipo,
    count(*) FILTER (WHERE NOT sin_apuesta_claude) AS con_apuesta_claude,
    count(*) FILTER (WHERE toca_revisar) AS toca_revisar,
    count(*) FILTER (WHERE revision_atrasada) AS atrasados,
    count(*) FILTER (WHERE toca_explicar_funcionamiento) AS toca_explicar,
    count(*) FILTER (WHERE toca_explicar_funcionamiento AND NOT sin_func_equipo) AS con_func_equipo,
    round(count(*) FILTER (WHERE toca_explicar_funcionamiento AND NOT sin_func_equipo)::numeric / NULLIF(count(*) FILTER (WHERE toca_explicar_funcionamiento), 0)::numeric, 4) AS cobertura_func_equipo,
    count(*) FILTER (WHERE toca_explicar_funcionamiento AND NOT sin_func_claude) AS con_func_claude,
    count(*) FILTER (WHERE NOT sin_research) AS con_research
   FROM d
  GROUP BY dimension, valor
 HAVING count(*) > 0
  ORDER BY dimension, (round(count(*) FILTER (WHERE veredicto = 'Winning'::text)::numeric / NULLIF(count(*) FILTER (WHERE veredicto = ANY (ARRAY['Winning'::text, 'Losing'::text])), 0)::numeric, 4)) DESC NULLS LAST, (count(*)) DESC;

create or replace view public.bz_hit_rate_mensual as
 SELECT date_trunc('month'::text, lanzo::timestamp with time zone)::date AS mes,
    producto,
    count(*) AS ads_lanzados,
    count(*) FILTER (WHERE etiqueta_final = 'breakthrough'::text) AS breakthroughs,
    round(count(*) FILTER (WHERE etiqueta_final = 'breakthrough'::text)::numeric / NULLIF(count(*), 0)::numeric, 4) AS breakthrough_hit_rate,
    round(count(*) FILTER (WHERE etiqueta_final = ANY (ARRAY['breakthrough'::text, 'spend_winner'::text, 'kpi_winner'::text]))::numeric / NULLIF(count(*), 0)::numeric, 4) AS hit_rate_general
   FROM bz_gg_v2
  WHERE NOT archivado AND lanzo IS NOT NULL
  GROUP BY (date_trunc('month'::text, lanzo::timestamp with time zone)::date), producto
  ORDER BY (date_trunc('month'::text, lanzo::timestamp with time zone)::date) DESC, producto;

create or replace view public.bz_hit_rate_v2 as
 WITH base AS (
         SELECT g.registry_id,
            g.ad_id,
            g.ad_name,
            g.campaign_id,
            g.campana,
            g.adset_id,
            g.adset_name,
            g.producto,
            g.archivado,
            g.batch_id,
            g.ad_type,
            g.parent_ad_id,
            g.iteration_n,
            g.avatar_id,
            g.deseo_id,
            g.angulo_id,
            g.nivel_conciencia,
            g.formato,
            g.tipo_destino,
            g.destino_url,
            g.ad_status,
            g.bof_por_diseno,
            g.veredicto_manual,
            g.apuesta,
            g.funcionamiento,
            g.learnings,
            g.thumb_url,
            g.preview_url,
            g.hook_verbatim,
            g.lanzo,
            g.breakeven_roas,
            g.scaling_roas,
            g.roas_objetivo,
            g.dias_vida,
            g.gasto_d7,
            g.compras_d7,
            g.roas_d7,
            g.camp_gasto_d7,
            g.roas_camp_d7,
            g.pct_spend_d7,
            g.crecimiento_campana,
            g.gasto_total,
            g.roas_total,
            g.compras_total,
            g.ultimo_dia_con_gasto,
            g.compras_7dc_d7,
            g.lpv_d7,
            g.clicks_d7,
            g.freq_max,
            g.pct_clics_reales,
            g.spend_significativo,
            g.kpi_ok,
            g.etiqueta_auto,
            g.posible_breakthrough,
            g.data_confiable,
            g.etiqueta_final,
            rav.codigo AS avatar_codigo,
            rav.nombre AS avatar_nombre,
            ran.nombre AS angulo_nombre,
            bt.batch_number,
            bt.metodo
           FROM bz_gg_v2 g
             LEFT JOIN bz_research_avatares rav ON rav.id = g.avatar_id
             LEFT JOIN bz_research_angulos ran ON ran.id = g.angulo_id
             LEFT JOIN bz_batches bt ON bt.id = g.batch_id
          WHERE NOT g.archivado
        ), d AS (
         SELECT 'Global'::text AS dimension,
            'Todos'::text AS valor,
            base.registry_id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.producto,
            base.archivado,
            base.batch_id,
            base.ad_type,
            base.parent_ad_id,
            base.iteration_n,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.nivel_conciencia,
            base.formato,
            base.tipo_destino,
            base.destino_url,
            base.ad_status,
            base.bof_por_diseno,
            base.veredicto_manual,
            base.apuesta,
            base.funcionamiento,
            base.learnings,
            base.thumb_url,
            base.preview_url,
            base.hook_verbatim,
            base.lanzo,
            base.breakeven_roas,
            base.scaling_roas,
            base.roas_objetivo,
            base.dias_vida,
            base.gasto_d7,
            base.compras_d7,
            base.roas_d7,
            base.camp_gasto_d7,
            base.roas_camp_d7,
            base.pct_spend_d7,
            base.crecimiento_campana,
            base.gasto_total,
            base.roas_total,
            base.compras_total,
            base.ultimo_dia_con_gasto,
            base.compras_7dc_d7,
            base.lpv_d7,
            base.clicks_d7,
            base.freq_max,
            base.pct_clics_reales,
            base.spend_significativo,
            base.kpi_ok,
            base.etiqueta_auto,
            base.posible_breakthrough,
            base.data_confiable,
            base.etiqueta_final,
            base.avatar_codigo,
            base.avatar_nombre,
            base.angulo_nombre,
            base.batch_number,
            base.metodo
           FROM base
        UNION ALL
         SELECT 'Producto'::text,
            COALESCE(base.producto, '(sin)'::text) AS "coalesce",
            base.registry_id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.producto,
            base.archivado,
            base.batch_id,
            base.ad_type,
            base.parent_ad_id,
            base.iteration_n,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.nivel_conciencia,
            base.formato,
            base.tipo_destino,
            base.destino_url,
            base.ad_status,
            base.bof_por_diseno,
            base.veredicto_manual,
            base.apuesta,
            base.funcionamiento,
            base.learnings,
            base.thumb_url,
            base.preview_url,
            base.hook_verbatim,
            base.lanzo,
            base.breakeven_roas,
            base.scaling_roas,
            base.roas_objetivo,
            base.dias_vida,
            base.gasto_d7,
            base.compras_d7,
            base.roas_d7,
            base.camp_gasto_d7,
            base.roas_camp_d7,
            base.pct_spend_d7,
            base.crecimiento_campana,
            base.gasto_total,
            base.roas_total,
            base.compras_total,
            base.ultimo_dia_con_gasto,
            base.compras_7dc_d7,
            base.lpv_d7,
            base.clicks_d7,
            base.freq_max,
            base.pct_clics_reales,
            base.spend_significativo,
            base.kpi_ok,
            base.etiqueta_auto,
            base.posible_breakthrough,
            base.data_confiable,
            base.etiqueta_final,
            base.avatar_codigo,
            base.avatar_nombre,
            base.angulo_nombre,
            base.batch_number,
            base.metodo
           FROM base
        UNION ALL
         SELECT 'Sub-avatar'::text,
            COALESCE((base.avatar_codigo || ' · '::text) || base.avatar_nombre, '(sin research)'::text) AS "coalesce",
            base.registry_id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.producto,
            base.archivado,
            base.batch_id,
            base.ad_type,
            base.parent_ad_id,
            base.iteration_n,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.nivel_conciencia,
            base.formato,
            base.tipo_destino,
            base.destino_url,
            base.ad_status,
            base.bof_por_diseno,
            base.veredicto_manual,
            base.apuesta,
            base.funcionamiento,
            base.learnings,
            base.thumb_url,
            base.preview_url,
            base.hook_verbatim,
            base.lanzo,
            base.breakeven_roas,
            base.scaling_roas,
            base.roas_objetivo,
            base.dias_vida,
            base.gasto_d7,
            base.compras_d7,
            base.roas_d7,
            base.camp_gasto_d7,
            base.roas_camp_d7,
            base.pct_spend_d7,
            base.crecimiento_campana,
            base.gasto_total,
            base.roas_total,
            base.compras_total,
            base.ultimo_dia_con_gasto,
            base.compras_7dc_d7,
            base.lpv_d7,
            base.clicks_d7,
            base.freq_max,
            base.pct_clics_reales,
            base.spend_significativo,
            base.kpi_ok,
            base.etiqueta_auto,
            base.posible_breakthrough,
            base.data_confiable,
            base.etiqueta_final,
            base.avatar_codigo,
            base.avatar_nombre,
            base.angulo_nombre,
            base.batch_number,
            base.metodo
           FROM base
        UNION ALL
         SELECT 'Ángulo'::text,
            COALESCE(base.angulo_nombre, '(sin research)'::text) AS "coalesce",
            base.registry_id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.producto,
            base.archivado,
            base.batch_id,
            base.ad_type,
            base.parent_ad_id,
            base.iteration_n,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.nivel_conciencia,
            base.formato,
            base.tipo_destino,
            base.destino_url,
            base.ad_status,
            base.bof_por_diseno,
            base.veredicto_manual,
            base.apuesta,
            base.funcionamiento,
            base.learnings,
            base.thumb_url,
            base.preview_url,
            base.hook_verbatim,
            base.lanzo,
            base.breakeven_roas,
            base.scaling_roas,
            base.roas_objetivo,
            base.dias_vida,
            base.gasto_d7,
            base.compras_d7,
            base.roas_d7,
            base.camp_gasto_d7,
            base.roas_camp_d7,
            base.pct_spend_d7,
            base.crecimiento_campana,
            base.gasto_total,
            base.roas_total,
            base.compras_total,
            base.ultimo_dia_con_gasto,
            base.compras_7dc_d7,
            base.lpv_d7,
            base.clicks_d7,
            base.freq_max,
            base.pct_clics_reales,
            base.spend_significativo,
            base.kpi_ok,
            base.etiqueta_auto,
            base.posible_breakthrough,
            base.data_confiable,
            base.etiqueta_final,
            base.avatar_codigo,
            base.avatar_nombre,
            base.angulo_nombre,
            base.batch_number,
            base.metodo
           FROM base
        UNION ALL
         SELECT 'Awareness'::text,
            COALESCE(base.nivel_conciencia, '(sin)'::text) AS "coalesce",
            base.registry_id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.producto,
            base.archivado,
            base.batch_id,
            base.ad_type,
            base.parent_ad_id,
            base.iteration_n,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.nivel_conciencia,
            base.formato,
            base.tipo_destino,
            base.destino_url,
            base.ad_status,
            base.bof_por_diseno,
            base.veredicto_manual,
            base.apuesta,
            base.funcionamiento,
            base.learnings,
            base.thumb_url,
            base.preview_url,
            base.hook_verbatim,
            base.lanzo,
            base.breakeven_roas,
            base.scaling_roas,
            base.roas_objetivo,
            base.dias_vida,
            base.gasto_d7,
            base.compras_d7,
            base.roas_d7,
            base.camp_gasto_d7,
            base.roas_camp_d7,
            base.pct_spend_d7,
            base.crecimiento_campana,
            base.gasto_total,
            base.roas_total,
            base.compras_total,
            base.ultimo_dia_con_gasto,
            base.compras_7dc_d7,
            base.lpv_d7,
            base.clicks_d7,
            base.freq_max,
            base.pct_clics_reales,
            base.spend_significativo,
            base.kpi_ok,
            base.etiqueta_auto,
            base.posible_breakthrough,
            base.data_confiable,
            base.etiqueta_final,
            base.avatar_codigo,
            base.avatar_nombre,
            base.angulo_nombre,
            base.batch_number,
            base.metodo
           FROM base
        UNION ALL
         SELECT 'Formato'::text,
            COALESCE(base.formato, '(sin)'::text) AS "coalesce",
            base.registry_id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.producto,
            base.archivado,
            base.batch_id,
            base.ad_type,
            base.parent_ad_id,
            base.iteration_n,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.nivel_conciencia,
            base.formato,
            base.tipo_destino,
            base.destino_url,
            base.ad_status,
            base.bof_por_diseno,
            base.veredicto_manual,
            base.apuesta,
            base.funcionamiento,
            base.learnings,
            base.thumb_url,
            base.preview_url,
            base.hook_verbatim,
            base.lanzo,
            base.breakeven_roas,
            base.scaling_roas,
            base.roas_objetivo,
            base.dias_vida,
            base.gasto_d7,
            base.compras_d7,
            base.roas_d7,
            base.camp_gasto_d7,
            base.roas_camp_d7,
            base.pct_spend_d7,
            base.crecimiento_campana,
            base.gasto_total,
            base.roas_total,
            base.compras_total,
            base.ultimo_dia_con_gasto,
            base.compras_7dc_d7,
            base.lpv_d7,
            base.clicks_d7,
            base.freq_max,
            base.pct_clics_reales,
            base.spend_significativo,
            base.kpi_ok,
            base.etiqueta_auto,
            base.posible_breakthrough,
            base.data_confiable,
            base.etiqueta_final,
            base.avatar_codigo,
            base.avatar_nombre,
            base.angulo_nombre,
            base.batch_number,
            base.metodo
           FROM base
        UNION ALL
         SELECT 'Ad type'::text,
            COALESCE(base.ad_type, '(sin)'::text) AS "coalesce",
            base.registry_id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.producto,
            base.archivado,
            base.batch_id,
            base.ad_type,
            base.parent_ad_id,
            base.iteration_n,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.nivel_conciencia,
            base.formato,
            base.tipo_destino,
            base.destino_url,
            base.ad_status,
            base.bof_por_diseno,
            base.veredicto_manual,
            base.apuesta,
            base.funcionamiento,
            base.learnings,
            base.thumb_url,
            base.preview_url,
            base.hook_verbatim,
            base.lanzo,
            base.breakeven_roas,
            base.scaling_roas,
            base.roas_objetivo,
            base.dias_vida,
            base.gasto_d7,
            base.compras_d7,
            base.roas_d7,
            base.camp_gasto_d7,
            base.roas_camp_d7,
            base.pct_spend_d7,
            base.crecimiento_campana,
            base.gasto_total,
            base.roas_total,
            base.compras_total,
            base.ultimo_dia_con_gasto,
            base.compras_7dc_d7,
            base.lpv_d7,
            base.clicks_d7,
            base.freq_max,
            base.pct_clics_reales,
            base.spend_significativo,
            base.kpi_ok,
            base.etiqueta_auto,
            base.posible_breakthrough,
            base.data_confiable,
            base.etiqueta_final,
            base.avatar_codigo,
            base.avatar_nombre,
            base.angulo_nombre,
            base.batch_number,
            base.metodo
           FROM base
        UNION ALL
         SELECT 'Batch'::text,
            COALESCE('B'::text || base.batch_number::text, '(sin batch)'::text) AS "coalesce",
            base.registry_id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.producto,
            base.archivado,
            base.batch_id,
            base.ad_type,
            base.parent_ad_id,
            base.iteration_n,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.nivel_conciencia,
            base.formato,
            base.tipo_destino,
            base.destino_url,
            base.ad_status,
            base.bof_por_diseno,
            base.veredicto_manual,
            base.apuesta,
            base.funcionamiento,
            base.learnings,
            base.thumb_url,
            base.preview_url,
            base.hook_verbatim,
            base.lanzo,
            base.breakeven_roas,
            base.scaling_roas,
            base.roas_objetivo,
            base.dias_vida,
            base.gasto_d7,
            base.compras_d7,
            base.roas_d7,
            base.camp_gasto_d7,
            base.roas_camp_d7,
            base.pct_spend_d7,
            base.crecimiento_campana,
            base.gasto_total,
            base.roas_total,
            base.compras_total,
            base.ultimo_dia_con_gasto,
            base.compras_7dc_d7,
            base.lpv_d7,
            base.clicks_d7,
            base.freq_max,
            base.pct_clics_reales,
            base.spend_significativo,
            base.kpi_ok,
            base.etiqueta_auto,
            base.posible_breakthrough,
            base.data_confiable,
            base.etiqueta_final,
            base.avatar_codigo,
            base.avatar_nombre,
            base.angulo_nombre,
            base.batch_number,
            base.metodo
           FROM base
        UNION ALL
         SELECT 'Método'::text,
            COALESCE(base.metodo, '(sin)'::text) AS "coalesce",
            base.registry_id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.producto,
            base.archivado,
            base.batch_id,
            base.ad_type,
            base.parent_ad_id,
            base.iteration_n,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.nivel_conciencia,
            base.formato,
            base.tipo_destino,
            base.destino_url,
            base.ad_status,
            base.bof_por_diseno,
            base.veredicto_manual,
            base.apuesta,
            base.funcionamiento,
            base.learnings,
            base.thumb_url,
            base.preview_url,
            base.hook_verbatim,
            base.lanzo,
            base.breakeven_roas,
            base.scaling_roas,
            base.roas_objetivo,
            base.dias_vida,
            base.gasto_d7,
            base.compras_d7,
            base.roas_d7,
            base.camp_gasto_d7,
            base.roas_camp_d7,
            base.pct_spend_d7,
            base.crecimiento_campana,
            base.gasto_total,
            base.roas_total,
            base.compras_total,
            base.ultimo_dia_con_gasto,
            base.compras_7dc_d7,
            base.lpv_d7,
            base.clicks_d7,
            base.freq_max,
            base.pct_clics_reales,
            base.spend_significativo,
            base.kpi_ok,
            base.etiqueta_auto,
            base.posible_breakthrough,
            base.data_confiable,
            base.etiqueta_final,
            base.avatar_codigo,
            base.avatar_nombre,
            base.angulo_nombre,
            base.batch_number,
            base.metodo
           FROM base
        UNION ALL
         SELECT 'Destino'::text,
            COALESCE(base.tipo_destino, '(sin)'::text) AS "coalesce",
            base.registry_id,
            base.ad_id,
            base.ad_name,
            base.campaign_id,
            base.campana,
            base.adset_id,
            base.adset_name,
            base.producto,
            base.archivado,
            base.batch_id,
            base.ad_type,
            base.parent_ad_id,
            base.iteration_n,
            base.avatar_id,
            base.deseo_id,
            base.angulo_id,
            base.nivel_conciencia,
            base.formato,
            base.tipo_destino,
            base.destino_url,
            base.ad_status,
            base.bof_por_diseno,
            base.veredicto_manual,
            base.apuesta,
            base.funcionamiento,
            base.learnings,
            base.thumb_url,
            base.preview_url,
            base.hook_verbatim,
            base.lanzo,
            base.breakeven_roas,
            base.scaling_roas,
            base.roas_objetivo,
            base.dias_vida,
            base.gasto_d7,
            base.compras_d7,
            base.roas_d7,
            base.camp_gasto_d7,
            base.roas_camp_d7,
            base.pct_spend_d7,
            base.crecimiento_campana,
            base.gasto_total,
            base.roas_total,
            base.compras_total,
            base.ultimo_dia_con_gasto,
            base.compras_7dc_d7,
            base.lpv_d7,
            base.clicks_d7,
            base.freq_max,
            base.pct_clics_reales,
            base.spend_significativo,
            base.kpi_ok,
            base.etiqueta_auto,
            base.posible_breakthrough,
            base.data_confiable,
            base.etiqueta_final,
            base.avatar_codigo,
            base.avatar_nombre,
            base.angulo_nombre,
            base.batch_number,
            base.metodo
           FROM base
        )
 SELECT dimension,
    valor,
    count(*) AS ads,
    count(*) FILTER (WHERE etiqueta_final = ANY (ARRAY['loser'::text, 'kpi_winner'::text, 'spend_winner'::text, 'breakthrough'::text])) AS juzgados,
    count(*) FILTER (WHERE etiqueta_final = 'ramp'::text) AS en_ramp,
    count(*) FILTER (WHERE etiqueta_final = 'lectura_temprana'::text) AS en_lectura,
    count(*) FILTER (WHERE etiqueta_final = 'breakthrough'::text) AS breakthroughs,
    count(*) FILTER (WHERE etiqueta_final = 'spend_winner'::text) AS spend_winners,
    count(*) FILTER (WHERE etiqueta_final = 'kpi_winner'::text) AS kpi_winners,
    count(*) FILTER (WHERE etiqueta_final = 'loser'::text) AS losers,
    count(*) FILTER (WHERE posible_breakthrough) AS posibles_breakthrough,
    round(count(*) FILTER (WHERE etiqueta_final = 'breakthrough'::text)::numeric / NULLIF(count(*) FILTER (WHERE etiqueta_final = ANY (ARRAY['loser'::text, 'kpi_winner'::text, 'spend_winner'::text, 'breakthrough'::text])), 0)::numeric, 4) AS breakthrough_hit_rate,
    round(count(*) FILTER (WHERE etiqueta_final = ANY (ARRAY['breakthrough'::text, 'spend_winner'::text, 'kpi_winner'::text]))::numeric / NULLIF(count(*) FILTER (WHERE etiqueta_final = ANY (ARRAY['loser'::text, 'kpi_winner'::text, 'spend_winner'::text, 'breakthrough'::text])), 0)::numeric, 4) AS hit_rate_general,
    sum(gasto_total) AS gasto,
    round(sum(gasto_total * COALESCE(roas_total, 0::numeric)), 0) AS facturacion,
    sum(compras_total) AS compras
   FROM d
  GROUP BY dimension, valor
 HAVING count(*) > 0
  ORDER BY dimension, (round(count(*) FILTER (WHERE etiqueta_final = 'breakthrough'::text)::numeric / NULLIF(count(*) FILTER (WHERE etiqueta_final = ANY (ARRAY['loser'::text, 'kpi_winner'::text, 'spend_winner'::text, 'breakthrough'::text])), 0)::numeric, 4)) DESC NULLS LAST, (count(*)) DESC;

create or replace view public.bz_semaforo_adsets as
 WITH g AS (
         SELECT bz_gg_v2.registry_id,
            bz_gg_v2.ad_id,
            bz_gg_v2.ad_name,
            bz_gg_v2.campaign_id,
            bz_gg_v2.campana,
            bz_gg_v2.adset_id,
            bz_gg_v2.adset_name,
            bz_gg_v2.producto,
            bz_gg_v2.archivado,
            bz_gg_v2.batch_id,
            bz_gg_v2.ad_type,
            bz_gg_v2.parent_ad_id,
            bz_gg_v2.iteration_n,
            bz_gg_v2.avatar_id,
            bz_gg_v2.deseo_id,
            bz_gg_v2.angulo_id,
            bz_gg_v2.nivel_conciencia,
            bz_gg_v2.formato,
            bz_gg_v2.tipo_destino,
            bz_gg_v2.destino_url,
            bz_gg_v2.ad_status,
            bz_gg_v2.bof_por_diseno,
            bz_gg_v2.veredicto_manual,
            bz_gg_v2.apuesta,
            bz_gg_v2.funcionamiento,
            bz_gg_v2.learnings,
            bz_gg_v2.thumb_url,
            bz_gg_v2.preview_url,
            bz_gg_v2.hook_verbatim,
            bz_gg_v2.lanzo,
            bz_gg_v2.breakeven_roas,
            bz_gg_v2.scaling_roas,
            bz_gg_v2.roas_objetivo,
            bz_gg_v2.dias_vida,
            bz_gg_v2.gasto_d7,
            bz_gg_v2.compras_d7,
            bz_gg_v2.roas_d7,
            bz_gg_v2.camp_gasto_d7,
            bz_gg_v2.roas_camp_d7,
            bz_gg_v2.pct_spend_d7,
            bz_gg_v2.crecimiento_campana,
            bz_gg_v2.gasto_total,
            bz_gg_v2.roas_total,
            bz_gg_v2.compras_total,
            bz_gg_v2.ultimo_dia_con_gasto,
            bz_gg_v2.compras_7dc_d7,
            bz_gg_v2.lpv_d7,
            bz_gg_v2.clicks_d7,
            bz_gg_v2.freq_max,
            bz_gg_v2.pct_clics_reales,
            bz_gg_v2.spend_significativo,
            bz_gg_v2.kpi_ok,
            bz_gg_v2.etiqueta_auto,
            bz_gg_v2.posible_breakthrough,
            bz_gg_v2.data_confiable,
            bz_gg_v2.etiqueta_final
           FROM bz_gg_v2
          WHERE NOT bz_gg_v2.archivado AND bz_gg_v2.adset_id IS NOT NULL
        ), ags AS (
         SELECT g.adset_id,
            max(g.adset_name) AS adset_name,
            max(g.campaign_id) AS campaign_id,
            max(g.campana) AS campana,
            max(g.producto) AS producto,
            count(*) AS n_ads,
            bool_or(g.ad_status = 'ACTIVE'::text) AS activo,
            min(g.lanzo) AS lanzo,
            max(g.dias_vida) AS dias_vida,
            sum(g.gasto_total) AS gasto,
            sum(g.compras_total) AS compras,
            round(sum(g.gasto_total * COALESCE(g.roas_total, 0::numeric)) / NULLIF(sum(g.gasto_total), 0::numeric), 2) AS roas,
            max(g.freq_max) AS frecuencia,
            max(g.ultimo_dia_con_gasto) AS ultimo_dia_con_gasto,
            count(*) FILTER (WHERE g.etiqueta_final = 'breakthrough'::text) AS breakthroughs,
            count(*) FILTER (WHERE g.etiqueta_final = 'spend_winner'::text) AS spend_winners,
            count(*) FILTER (WHERE g.etiqueta_final = 'kpi_winner'::text) AS kpi_winners
           FROM g
          GROUP BY g.adset_id
        ), rank_camp AS (
         SELECT ags.adset_id,
            ags.adset_name,
            ags.campaign_id,
            ags.campana,
            ags.producto,
            ags.n_ads,
            ags.activo,
            ags.lanzo,
            ags.dias_vida,
            ags.gasto,
            ags.compras,
            ags.roas,
            ags.frecuencia,
            ags.ultimo_dia_con_gasto,
            ags.breakthroughs,
            ags.spend_winners,
            ags.kpi_winners,
            row_number() OVER (PARTITION BY ags.campaign_id ORDER BY ags.gasto DESC) AS rk,
            avg(ags.gasto) OVER (PARTITION BY ags.campaign_id ORDER BY ags.gasto DESC ROWS BETWEEN 1 FOLLOWING AND 3 FOLLOWING) AS gasto_sig3
           FROM ags
        )
 SELECT r.adset_id,
    r.adset_name,
    r.campaign_id,
    r.campana,
    r.producto,
    r.n_ads,
    r.activo,
    r.lanzo,
    r.dias_vida,
    r.gasto,
    r.compras,
    r.roas,
    r.frecuencia,
    r.ultimo_dia_con_gasto,
    r.breakthroughs,
    r.spend_winners,
    r.kpi_winners,
    r.rk,
    r.gasto_sig3,
    kc.roas_objetivo,
    kc.breakeven_roas,
        CASE
            WHEN r.frecuencia <= 1.5 THEN 'prospector (no apagar por ROAS)'::text
            WHEN r.frecuencia >= 5::numeric THEN 'retargeting encubierto (ROAS inflado)'::text
            ELSE 'mixto'::text
        END AS rol_frecuencia,
        CASE
            WHEN r.rk = 1 AND r.gasto_sig3 > 0::numeric THEN round(r.gasto / r.gasto_sig3, 1)
            ELSE NULL::numeric
        END AS multiplo_reemplazo,
        CASE
            WHEN r.dias_vida < 3 THEN '🌱 no decidir (día <3)'::text
            WHEN r.dias_vida >= 14 AND COALESCE(r.gasto, 0::numeric) = 0::numeric THEN '💀 día 14+ sin gasto: apagar y liberar espacio'::text
            WHEN r.dias_vida >= 7 AND COALESCE(r.gasto, 0::numeric) = 0::numeric THEN '⚠️ 7+ días sin gasto y sin KPI: candidato a salir'::text
            WHEN r.dias_vida >= 7 AND COALESCE(r.roas, 0::numeric) < COALESCE(kc.roas_objetivo, 2.0) AND COALESCE(r.gasto, 0::numeric) > 0::numeric AND r.frecuencia <= 1.5 THEN '🔵 bajo KPI pero PROSPECTOR: no apagar por ROAS'::text
            WHEN r.dias_vida >= 7 AND COALESCE(r.roas, 0::numeric) >= COALESCE(kc.roas_objetivo, 2.0) THEN '💪 cumple KPI'::text
            ELSE '👀 observar'::text
        END AS semaforo
   FROM rank_camp r
     LEFT JOIN bz_kpi_config kc ON kc.producto = r.producto
  ORDER BY r.campaign_id, r.gasto DESC NULLS LAST;

-- ===== TRIGGERS =====

-- ===== GRANTS anon/authenticated =====

-- bz_account_config anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_account_config authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_ad_demo anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_ad_demo authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_ad_perf anon: REFERENCES, SELECT, TRIGGER, TRUNCATE

-- bz_ad_perf authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_ads_daily anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_ads_daily authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_adsets anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_adsets authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_adsets_base anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_adsets_base authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_alertas anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_alertas authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_batches anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_batches authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_bitacora_dias anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_bitacora_dias authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_campaign_daily anon: REFERENCES, SELECT, TRIGGER, TRUNCATE

-- bz_campaign_daily authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_creative_registry anon: REFERENCES, SELECT, TRIGGER, TRUNCATE

-- bz_creative_registry authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_cuentas anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_cuentas authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_gg_v2 anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_gg_v2 authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_growth_guide anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_growth_guide authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_growth_guide_base anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_growth_guide_base authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_hit_rate anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_hit_rate authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_hit_rate_mensual anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_hit_rate_mensual authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_hit_rate_v2 anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_hit_rate_v2 authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_kpi_config anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_kpi_config authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_landings anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_landings authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_learnings anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_learnings authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_ops_log anon: INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE

-- bz_ops_log authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_outcomes anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_outcomes authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_research_angulos anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_research_angulos authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_research_avatares anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_research_avatares authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_research_competidores anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_research_competidores authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_research_creencias anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_research_creencias authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_research_deseos anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_research_deseos authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_research_docs anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_research_docs authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_research_mecanismos anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_research_mecanismos authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_research_objeciones anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_research_objeciones authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_research_quotes anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_research_quotes authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_secrets anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_secrets authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_semaforo_adsets anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_semaforo_adsets authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_spine_notas anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_spine_notas authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_status anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_status authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_swipe_ads anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_swipe_ads authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_tests anon: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- bz_tests authenticated: DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE

-- col bz_creative_registry.ad_type anon: UPDATE

-- col bz_creative_registry.angulo_id anon: UPDATE

-- col bz_creative_registry.apuesta anon: UPDATE

-- col bz_creative_registry.apuesta_acerto anon: UPDATE

-- col bz_creative_registry.apuesta_autor anon: UPDATE

-- col bz_creative_registry.apuesta_claude anon: UPDATE

-- col bz_creative_registry.apuesta_claude_ts anon: UPDATE

-- col bz_creative_registry.apuesta_ts anon: UPDATE

-- col bz_creative_registry.avatar_id anon: UPDATE

-- col bz_creative_registry.batch_id anon: UPDATE

-- col bz_creative_registry.bof_por_diseno anon: UPDATE

-- col bz_creative_registry.componentes_plan anon: UPDATE

-- col bz_creative_registry.componentes_real anon: UPDATE

-- col bz_creative_registry.deseo_id anon: UPDATE

-- col bz_creative_registry.destino_d3 anon: UPDATE

-- col bz_creative_registry.funcionamiento anon: UPDATE

-- col bz_creative_registry.funcionamiento_autor anon: UPDATE

-- col bz_creative_registry.funcionamiento_claude anon: UPDATE

-- col bz_creative_registry.funcionamiento_claude_ts anon: UPDATE

-- col bz_creative_registry.funcionamiento_ts anon: UPDATE

-- col bz_creative_registry.gg_status anon: UPDATE

-- col bz_creative_registry.hook_verbatim anon: UPDATE

-- col bz_creative_registry.iteration_n anon: UPDATE

-- col bz_creative_registry.landing_id anon: UPDATE

-- col bz_creative_registry.learnings anon: UPDATE

-- col bz_creative_registry.parent_ad_id anon: UPDATE

-- col bz_creative_registry.tipo_creacion anon: UPDATE

-- col bz_creative_registry.veredicto_autor anon: UPDATE

-- col bz_creative_registry.veredicto_fecha anon: UPDATE

-- col bz_creative_registry.veredicto_manual anon: UPDATE

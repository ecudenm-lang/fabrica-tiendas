-- ============================================================================
-- Marca3 · Schema base del dashboard de ads
-- Generado desde white-label-dashboard. Prefijo de tablas: bz_
-- Correr una vez sobre el proyecto Supabase bodibguonbtagsvfkhxs.
-- ============================================================================

-- ---------------------------------------------------------------------------
-- 1) Performance por ad × día (lo llena el sync desde la Graph API)
-- ---------------------------------------------------------------------------
create table if not exists bz_ad_perf (
  id            bigserial primary key,
  snapshot_date date not null,
  account_id    text,
  product       text,
  campaign_label text,
  campaign_id   text,
  ad_id         text not null,
  ad_name       text,
  spend_clp     numeric,
  purchases     integer,
  cpa_clp       numeric,
  roas          numeric,
  bep_roas      numeric,
  ctr           numeric,
  cpc_clp       numeric,
  cpm_clp       numeric,
  frequency     numeric,
  impressions   integer,
  clicks        integer,
  link_clicks   integer,
  reach         integer,
  adds_to_cart  integer,
  v3s           integer,   -- vistas de 3s (action_type 'video_view') = EL HOOK
  video_plays   integer,   -- reproducciones iniciadas (autoplay) — NO es hook
  thruplay      integer,
  p25 integer, p50 integer, p75 integer, p100 integer,
  hold_rate     numeric,
  compl_rate    numeric,
  estado        text,
  created_at    timestamptz default now(),
  unique (ad_id, snapshot_date)
);
create index if not exists idx_bz_perf_ad   on bz_ad_perf (ad_id);
create index if not exists idx_bz_perf_dia  on bz_ad_perf (snapshot_date);

comment on column bz_ad_perf.v3s is
  'Vistas de 3 segundos. Meta las expone como action_type ''video_view'' DENTRO de actions[], no como campo suelto (video_3_sec_watched_actions esta deprecado y video_continuous_2_sec devuelve 0). ESTE es el hook.';
comment on column bz_ad_perf.video_plays is
  'Reproducciones iniciadas (video_play_actions). Con autoplay tiende a 85-97% en TODOS los ads: no discrimina nada. NO usar como hook — es el error clasico.';

-- ---------------------------------------------------------------------------
-- 2) ADN de cada creativo + Growth Guide (1 fila por ad = 1 apuesta)
-- ---------------------------------------------------------------------------
create table if not exists bz_creative_registry (
  id            bigserial primary key,
  ad_id         text unique,          -- NULL = es un brief: todavia no se lanzo
  ad_name       text,
  campaign_id   text,
  campana       text,
  -- El algoritmo reparte plata entre ADSETS, no entre ads: sin este nivel la
  -- regla de "sin gasto en 72h" se mide en el lugar equivocado y da falsos positivos.
  adset_id      text,
  adset_name    text,
  ad_status     text,                 -- effective_status del AD (ACTIVE/ADSET_PAUSED/...)
  producto      text,
  batch         text,
  concepto      text,
  variant       text,
  -- ADN creativo
  nivel_conciencia text,              -- U | PR | SO | PD | MA
  angulo        text,                 -- texto libre (historico)
  variable_mensaje text,
  guion         text,
  contenido_visual text,
  formato       text,
  valencia      text,
  emocion       text,
  tipo_ad       text,
  avatar        text,                 -- texto libre (historico)
  mass_desire   text,                 -- texto libre (historico)
  copy_creativo text,
  -- Research elegido del catalogo (lo que de verdad se mide)
  avatar_id     bigint,
  deseo_id      bigint,
  angulo_id     bigint,
  -- === LOS DOS MOMENTOS × DOS AUTORES ===
  apuesta       text,                 -- EQUIPO: "por que creo que funcionara" (antes de lanzar)
  apuesta_autor text,
  apuesta_ts    timestamptz,
  apuesta_acerto boolean,             -- lo marca el equipo: la prediccion dio en el clavo?
  apuesta_claude text,                -- propuesta de la IA. NUNCA se copia al campo del equipo.
  apuesta_claude_ts timestamptz,
  funcionamiento text,                -- EQUIPO: "por que funciona" (a los 3-7 dias)
  funcionamiento_autor text,
  funcionamiento_ts timestamptz,
  funcionamiento_claude text,
  funcionamiento_claude_ts timestamptz,
  learnings     text,
  gg_status     text,
  veredicto_manual text,              -- override del veredicto automatico
  veredicto_autor  text,
  veredicto_fecha  timestamptz,
  -- destino / assets
  tipo_destino  text,
  destino_url   text,
  destino_detalle text,
  brief_id      text,
  brief_link    text,
  drive_file_id text,
  preview_url   text,
  thumb_url     text,
  fecha_lanzamiento date,
  created_time  timestamptz,
  estado        text,
  created_at    timestamptz default now(),
  updated_at    timestamptz default now()
);
create index if not exists idx_bz_reg_adset on bz_creative_registry (adset_id);
create index if not exists idx_bz_reg_av    on bz_creative_registry (avatar_id);
create index if not exists idx_bz_reg_an    on bz_creative_registry (angulo_id);

comment on column bz_creative_registry.apuesta is
  'APUESTA DEL EQUIPO: por que creemos que va a funcionar. Se escribe ANTES de lanzar. Solo la escriben los humanos.';
comment on column bz_creative_registry.funcionamiento is
  'FUNCIONAMIENTO (EQUIPO): por que funciona — o por que NO gasto. Se escribe a los 3-7 dias. Solo la escriben los humanos.';
comment on column bz_creative_registry.apuesta_claude is
  'Propuesta de la IA, derivada del ADN. Jamas se copia al campo del equipo: si la IA escribe el criterio, el sistema deja de medir el criterio del equipo y se mide a si mismo.';

-- ---------------------------------------------------------------------------
-- 3) CAPA DE RESEARCH
--    Drive es el ORIGEN (ahi se escribe el research). Aca vive lo parseado para
--    poder cruzarlo con la performance. Cada fila dice de donde vino y si alguien
--    la toco: sin eso, en dos semanas nadie distingue research de corazonada.
-- ---------------------------------------------------------------------------
create table if not exists bz_research_docs (
  id bigserial primary key,
  producto text not null,
  doc_code text not null,
  titulo text,
  drive_file_id text unique not null,
  drive_url text,
  modified_time timestamptz,
  parsed_at timestamptz,
  parsed_by text,
  created_at timestamptz default now()
);

create table if not exists bz_research_avatares (
  id bigserial primary key,
  producto text not null,
  codigo text not null,              -- CORE | A | B | C | D | X1...
  nombre text not null,
  descripcion text,
  rango_edad text,
  nivel_conciencia text,
  que_cree text,
  que_necesita_oir text,             -- el input directo para el copy
  dolor text, deseo text,
  lenguaje text[],
  escepticismo text,
  rol_compra text,
  compliance_flag boolean default false,
  compliance_nota text,
  ev_ids text[],
  doc_id bigint references bz_research_docs(id) on delete set null,
  origen text not null default 'research',   -- research | equipo | claude
  editado boolean not null default false,
  editado_por text, editado_at timestamptz, creado_por text, notas text,
  orden int default 0,
  activo boolean default true,
  created_at timestamptz default now(),
  unique (producto, codigo)
);

create table if not exists bz_research_deseos (
  id bigserial primary key,
  producto text not null,
  texto text not null,
  tipo text,                         -- dolor | driver | miedo
  avatar_codigo text,
  orden_doc int,                     -- ranking del doc. Es ORDEN, no score.
  intensidad numeric,                -- solo si el doc publica un score de verdad
  ev_ids text[],
  doc_id bigint references bz_research_docs(id) on delete set null,
  origen text not null default 'research',
  editado boolean not null default false,
  editado_por text, editado_at timestamptz, creado_por text, notas text,
  activo boolean default true,
  created_at timestamptz default now(),
  unique (producto, texto)
);

create table if not exists bz_research_angulos (
  id bigserial primary key,
  producto text not null,
  numero int,
  nombre text not null,
  eje text,
  hook text,
  puente_ump text,
  formato_sugerido text,
  avatar_codigo text,
  deseo_id bigint references bz_research_deseos(id) on delete set null,
  nivel_conciencia text,
  cta text,
  compliance_flag boolean default false,
  compliance_nota text,
  ev_ids text[],
  doc_id bigint references bz_research_docs(id) on delete set null,
  origen text not null default 'research',
  editado boolean not null default false,
  editado_por text, editado_at timestamptz, creado_por text, notas text,
  activo boolean default true,
  created_at timestamptz default now(),
  unique (producto, nombre)
);

create table if not exists bz_research_objeciones (
  id bigserial primary key,
  producto text not null,
  nombre text not null,
  pi_score numeric,
  origen_texto text,
  como_se_vence text,
  ev_ids text[],
  doc_id bigint references bz_research_docs(id) on delete set null,
  created_at timestamptz default now(),
  unique (producto, nombre)
);

create table if not exists bz_research_mecanismos (
  id bigserial primary key,
  producto text not null,
  tipo text not null,                -- UMP | UMS | USP
  titulo text,
  cuerpo text,
  sustanciacion text,
  doc_id bigint references bz_research_docs(id) on delete set null,
  created_at timestamptz default now(),
  unique (producto, tipo, titulo)
);

-- FKs del registry al catalogo (se agregan despues de crear las tablas de research)
do $$ begin
  alter table bz_creative_registry
    add constraint fk_bz_av foreign key (avatar_id) references bz_research_avatares(id) on delete set null;
exception when duplicate_object then null; end $$;
do $$ begin
  alter table bz_creative_registry
    add constraint fk_bz_de foreign key (deseo_id) references bz_research_deseos(id) on delete set null;
exception when duplicate_object then null; end $$;
do $$ begin
  alter table bz_creative_registry
    add constraint fk_bz_an foreign key (angulo_id) references bz_research_angulos(id) on delete set null;
exception when duplicate_object then null; end $$;

-- ---------------------------------------------------------------------------
-- 4) Bitacora, diario y estado
-- ---------------------------------------------------------------------------
create table if not exists bz_ops_log (
  id bigserial primary key,
  fecha date not null default current_date,
  tipo text,                -- Presupuesto | Lanzamiento | CRO (sistema) · Nota (equipo)
  producto text, titulo text, detalle text, link text, autor text,
  created_at timestamptz default now()
);
comment on table bz_ops_log is
  'Bitacora. Los eventos (Presupuesto/Lanzamiento/CRO) los escribe el sistema; las Notas las escribe el equipo desde el dashboard. RLS: anon solo puede insertar tipo=Nota — si pudiera escribir eventos, alguien podria inventar un cambio de presupuesto que nunca paso.';

create table if not exists bz_diario (
  id bigserial primary key,
  fecha date not null default current_date,
  autor text, que_hice text, por_que text, aprendizaje text, hipotesis text,
  created_at timestamptz default now()
);

create table if not exists bz_status (
  key text primary key, value text, updated_at timestamptz default now()
);

create table if not exists bz_secrets (
  key text primary key, value text, updated_at timestamptz default now()
);
alter table bz_secrets enable row level security;  -- sin politicas: solo service_role

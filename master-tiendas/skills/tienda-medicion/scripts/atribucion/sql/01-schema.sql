-- Atribución real · Marca2 Chile (07-oct-2026). Vive en la base de la Growth Guide Marca2 (lsdeiygbpyrbsiujkpzq).
-- Pedidos de Shopify con su primera y última visita (utm). SIN datos del cliente (ni nombre, ni correo, ni dirección).
create table if not exists public.vt_orders (
  id            bigint primary key,          -- legacyResourceId del pedido
  name          text,                         -- #VT59208
  created_at    timestamptz not null,
  dia           date not null,                -- día en hora de Chile
  total_clp     numeric not null default 0,
  cancelado     boolean not null default false,
  early         boolean not null default false,   -- trae el producto Cyber Early Access
  productos     text,
  cliente_pedidos int,                        -- pedidos que lleva el cliente (1 = nuevo)
  dias_conv     int,
  momentos      int,
  hay_visita    boolean not null default false,
  l_at timestamptz, l_source text, l_medium text, l_campaign text, l_content text, l_term text, l_landing text, l_ref text,
  f_at timestamptz, f_source text, f_medium text, f_campaign text, f_content text, f_term text, f_landing text, f_ref text,
  updated_at    timestamptz not null default now()
);
create index if not exists vt_orders_dia on public.vt_orders (dia);
alter table public.vt_orders enable row level security;   -- sin políticas: solo la edge (service role) y las funciones

create table if not exists public.vt_attr_status (
  id int primary key default 1, ultimo_ok timestamptz, ultimo_run timestamptz, error text, leidos int,
  ultimo_manual timestamptz
);
insert into public.vt_attr_status (id) values (1) on conflict do nothing;
alter table public.vt_attr_status enable row level security;

create table if not exists public.vt_attr_config (
  id int primary key default 1, fx_clp_usd numeric not null default 940
);
insert into public.vt_attr_config (id) values (1) on conflict do nothing;
alter table public.vt_attr_config enable row level security;

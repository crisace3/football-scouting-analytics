-- Recruitment pipeline: one stage and analyst note per player. Additive and idempotent.
create table if not exists public.player_pipeline (
  player_id bigint primary key references public.players(id) on delete cascade,
  stage text not null default 'identificado'
    check (stage in ('identificado','seguimiento','video','informe','recomendado','descartado')),
  note text not null default '',
  updated_at timestamptz not null default now()
);
alter table public.player_pipeline enable row level security;
revoke all privileges on public.player_pipeline from anon, authenticated;
grant select, insert, update, delete on public.player_pipeline to service_role;

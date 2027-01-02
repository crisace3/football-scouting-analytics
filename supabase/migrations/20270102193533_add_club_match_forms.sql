create table if not exists public.club_form_links (
  token text primary key,
  club_id text not null,
  team text not null,
  pin text not null,
  active boolean not null default true,
  created_at timestamptz not null default now()
);
create unique index if not exists club_form_links_one_active on public.club_form_links (club_id, team) where active;

create table if not exists public.club_match_reports (
  id bigint generated always as identity primary key,
  club_id text not null,
  team text not null,
  jornada integer not null check (jornada between 1 and 60),
  rival text not null,
  condicion text not null,
  goals_for integer not null check (goals_for between 0 and 99),
  goals_against integer not null check (goals_against between 0 and 99),
  coach text not null default '',
  lineup jsonb not null,
  status text not null default 'pendiente' check (status in ('pendiente', 'aprobado', 'descartado')),
  created_at timestamptz not null default now()
);
create index if not exists club_match_reports_club on public.club_match_reports (club_id, status);

create table if not exists public.club_observed_players (
  id bigint generated always as identity primary key,
  report_id bigint not null references public.club_match_reports (id) on delete cascade,
  club_id text not null,
  team text not null,
  rival text not null,
  name text not null,
  position text not null default '',
  shirt integer,
  comment text not null default '',
  created_at timestamptz not null default now()
);
create index if not exists club_observed_players_club on public.club_observed_players (club_id);
create index if not exists club_observed_players_report on public.club_observed_players (report_id);

-- Solo la app (clave de servidor) puede leer o escribir.
alter table public.club_form_links enable row level security;
alter table public.club_match_reports enable row level security;
alter table public.club_observed_players enable row level security;
revoke all privileges on public.club_form_links, public.club_match_reports, public.club_observed_players from anon, authenticated;
grant select, insert, update, delete on public.club_form_links, public.club_match_reports, public.club_observed_players to service_role;

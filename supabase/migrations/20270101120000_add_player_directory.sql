-- European directory: read-only base built from public match sheets. Additive.
create table if not exists public.player_directory (
  espn_id text primary key,
  nombre text not null,
  equipo text not null default '',
  liga text not null default '',
  pais text not null default '',
  posicion text not null default 'Otro',
  grupo text not null default '',
  fecha_nacimiento date,
  edad integer check (edad is null or edad between 13 and 55),
  comprobacion_fecha text not null default 'sin dato',
  identificacion text not null default '',
  pie text not null default '',
  temporada text not null default '',
  partidos_liga integer, titularidades_liga integer, minutos_liga integer,
  goles_liga integer, asistencias_liga integer, tiros_liga integer, tiros_puerta_liga integer,
  faltas_cometidas_liga integer, faltas_recibidas_liga integer, amarillas_liga integer, rojas_liga integer,
  paradas_liga integer, goles_encajados_liga integer,
  partidos_total integer, minutos_total integer, goles_total integer, asistencias_total integer,
  ultimo_partido date,
  fuente_estadisticas text not null default '',
  fecha_corte date not null,
  comprobacion_estadisticas text not null default '',
  ficha_completa text not null default 'no',
  idx_titularidad numeric, idx_gol numeric, idx_asistencia numeric, idx_tiro numeric, idx_punteria numeric,
  idx_faltas_recibidas numeric, idx_disciplina numeric, idx_paradas numeric, idx_goles_encajados numeric
);
alter table public.player_directory enable row level security;
revoke all privileges on public.player_directory from anon, authenticated;
grant select, insert, update, delete on public.player_directory to service_role;

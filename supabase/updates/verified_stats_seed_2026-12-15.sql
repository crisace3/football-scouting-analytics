-- Seed of season statistics supported by direct provider pages.
-- Run only after player_audit_and_season_stats_2026-12-15.sql and after the
-- corresponding players exist in public.players. Safe to re-run.
-- Figures are competition-specific; do not aggregate league and UCL rows.

insert into public.player_season_stats
(player_id, season, competition, team, appearances, starts, minutes, goals, assists,
 saves, clean_sheets, metric_set, provider, source_url, retrieved_at, sample_scope)
select p.id, '2026/27', 'First Division A', 'KRC Genk',
       13, 13, 1170, 0, 0, 25, 4,
       '{"shots_on_target_faced":39,"goals_conceded":14,"save_percentage":64.1}'::jsonb,
       'Opta Analyst',
       'https://theanalyst.com/players/15023/lucca-brughmans',
       '2026-12-15T00:00:00Z', 'league'
from public.players p where p.name = 'Lucca Brughmans'
on conflict (player_id, season, competition, provider, sample_scope)
do update set team=excluded.team, appearances=excluded.appearances,
 starts=excluded.starts, minutes=excluded.minutes, goals=excluded.goals,
 assists=excluded.assists, saves=excluded.saves, clean_sheets=excluded.clean_sheets,
 metric_set=excluded.metric_set, source_url=excluded.source_url,
 retrieved_at=excluded.retrieved_at;

insert into public.player_season_stats
(player_id, season, competition, team, appearances, starts, minutes, goals, assists,
 metric_set, provider, source_url, retrieved_at, sample_scope)
select p.id, '2026/27', 'Bundesliga', 'Borussia Dortmund',
       9, 5, 392, 0, 3,
       '{"substitute_appearances":4,"last_verified_match_date":"2026-11-29"}'::jsonb,
       'Opta Analyst',
       'https://theanalyst.com/players/15021/konstantinos-karetsas/stats',
       '2026-12-15T00:00:00Z', 'league'
from public.players p where p.name = 'Konstantinos Karetsas'
on conflict (player_id, season, competition, provider, sample_scope)
do update set team=excluded.team, appearances=excluded.appearances,
 starts=excluded.starts, minutes=excluded.minutes, goals=excluded.goals,
 assists=excluded.assists, metric_set=excluded.metric_set,
 source_url=excluded.source_url, retrieved_at=excluded.retrieved_at;

insert into public.player_season_stats
(player_id, season, competition, team, appearances, starts, minutes, goals, assists,
 metric_set, provider, source_url, retrieved_at, sample_scope)
select p.id, '2026/27', 'UEFA Champions League', 'Borussia Dortmund',
       4, 2, 169, 1, 0,
       '{"substitute_appearances":2}'::jsonb,
       'Opta Analyst',
       'https://theanalyst.com/players/15021/konstantinos-karetsas/stats',
       '2026-12-15T00:00:00Z', 'international'
from public.players p where p.name = 'Konstantinos Karetsas'
on conflict (player_id, season, competition, provider, sample_scope)
do update set team=excluded.team, appearances=excluded.appearances,
 starts=excluded.starts, minutes=excluded.minutes, goals=excluded.goals,
 assists=excluded.assists, metric_set=excluded.metric_set,
 source_url=excluded.source_url, retrieved_at=excluded.retrieved_at;

-- Report what was actually inserted; zero rows means the player is not in DB yet.
select p.name, s.season, s.competition, s.appearances, s.minutes, s.goals,
       s.assists, s.saves, s.clean_sheets, s.provider, s.source_url
from public.player_season_stats s
join public.players p on p.id=s.player_id
where p.name in ('Lucca Brughmans','Konstantinos Karetsas')
order by p.name, s.competition;


-- Additional sourced lines from the second audit pass (15-12-2026).
-- Competition scopes remain separate and inserts are idempotent.
insert into public.player_season_stats
(player_id, season, competition, team, appearances, starts, minutes, goals, assists,
 metric_set, provider, source_url, retrieved_at, sample_scope)
select p.id, '2026/27', 'Premier League', 'Sunderland',
       8, null, 623, 3, 0,
       '{"source_scope":"league","retrieved_cutoff":"2026-12-15"}'::jsonb,
       'Opta Analyst',
       'https://theanalyst.com/players/6847/brian-brobbey',
       '2026-12-15T00:00:00Z', 'league'
from public.players p where p.name = 'Brian Brobbey'
on conflict (player_id, season, competition, provider, sample_scope)
do update set team=excluded.team, appearances=excluded.appearances,
 minutes=excluded.minutes, goals=excluded.goals, assists=excluded.assists,
 metric_set=excluded.metric_set, source_url=excluded.source_url,
 retrieved_at=excluded.retrieved_at;

insert into public.player_season_stats
(player_id, season, competition, team, appearances, starts, minutes, goals, assists,
 metric_set, provider, source_url, retrieved_at, sample_scope)
select p.id, '2026/27', 'Bundesliga', 'RB Leipzig',
       1, 1, 34, 0, 0,
       '{"data_source":"FBref match logs","minutes_scope":"competition"}'::jsonb,
       'FBref',
       'https://fbref.com/en/players/75e6fc2f/matchlogs/2026-2027/Assan-Ouedraogo-Match-Logs',
       '2026-12-15T00:00:00Z', 'league'
from public.players p where p.name = 'Assan Ouédraogo'
on conflict (player_id, season, competition, provider, sample_scope)
do update set team=excluded.team, appearances=excluded.appearances,
 starts=excluded.starts, minutes=excluded.minutes, goals=excluded.goals,
 assists=excluded.assists, metric_set=excluded.metric_set,
 source_url=excluded.source_url, retrieved_at=excluded.retrieved_at;

insert into public.player_season_stats
(player_id, season, competition, team, appearances, starts, minutes, goals, assists,
 metric_set, provider, source_url, retrieved_at, sample_scope)
select p.id, '2026/27', 'UEFA Champions League', 'RB Leipzig',
       1, 0, 31, 0, 0,
       '{"data_source":"FBref match logs","minutes_scope":"competition"}'::jsonb,
       'FBref',
       'https://fbref.com/en/players/75e6fc2f/matchlogs/2026-2027/Assan-Ouedraogo-Match-Logs',
       '2026-12-15T00:00:00Z', 'international'
from public.players p where p.name = 'Assan Ouédraogo'
on conflict (player_id, season, competition, provider, sample_scope)
do update set team=excluded.team, appearances=excluded.appearances,
 starts=excluded.starts, minutes=excluded.minutes, goals=excluded.goals,
 assists=excluded.assists, metric_set=excluded.metric_set,
 source_url=excluded.source_url, retrieved_at=excluded.retrieved_at;

select p.name, s.season, s.competition, s.appearances, s.starts, s.minutes,
       s.goals, s.assists, s.provider, s.source_url
from public.player_season_stats s
join public.players p on p.id=s.player_id
where p.name in ('Brian Brobbey','Assan Ouédraogo')
order by p.name, s.competition;


-- Verified replacement candidate for the ineligible left-back profile.
insert into public.player_season_stats
(player_id, season, competition, team, appearances, starts, minutes, goals, assists,
 metric_set, provider, source_url, retrieved_at, sample_scope)
select p.id, '2026/27', 'EFL Championship', 'Millwall',
       19, null, 1546, 0, 1,
       '{"preferred_position":"Left-back","preferred_foot":"Left","dob":"2004-06-15"}'::jsonb,
       'Opta Analyst',
       'https://theanalyst.com/players/5708/zak-sturge',
       '2026-12-15T00:00:00Z', 'league'
from public.players p where p.name = 'Zak Sturge'
on conflict (player_id, season, competition, provider, sample_scope)
do update set team=excluded.team, appearances=excluded.appearances,
 minutes=excluded.minutes, goals=excluded.goals, assists=excluded.assists,
 metric_set=excluded.metric_set, source_url=excluded.source_url,
 retrieved_at=excluded.retrieved_at;

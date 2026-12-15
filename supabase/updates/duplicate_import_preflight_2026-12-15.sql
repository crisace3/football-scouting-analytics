-- READ-ONLY preflight before cleaning a repeated CSV import.
-- This script does not delete or update anything.
-- Review the results before deciding which IDs, if any, should be removed.

-- 1) Overall player count and ID range.
select
  count(*) as players_total,
  min(id) as min_player_id,
  max(id) as max_player_id,
  count(*) filter (where id >= 101) as players_with_id_101_or_higher
from public.players;

-- 2) Exact duplicate names (case-insensitive, trimmed).
select
  lower(trim(name)) as normalized_name,
  count(*) as copies,
  array_agg(id order by id) as player_ids,
  array_agg(team order by id) as teams
from public.players
group by lower(trim(name))
having count(*) > 1
order by copies desc, normalized_name;

-- 3) Full review of records from ID 101 onwards.
-- Do not infer that every record here is disposable: check which IDs are
-- legitimate, and whether any child records are attached before deletion.
select id, name, team, position, age, foot, competition, created_at
from public.players
where id >= 101
order by id;

-- 4) Count of records by import range.
select
  case when id < 101 then 'id < 101' else 'id >= 101' end as id_range,
  count(*) as players
from public.players
group by 1
order by 1;

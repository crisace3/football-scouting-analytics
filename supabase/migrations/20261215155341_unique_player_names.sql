-- Enforce case-insensitive unique player names at database level.
create unique index if not exists players_name_lower_unique
  on public.players (lower(btrim(name)));

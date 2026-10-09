
create table if not exists public.player_count_snapshots (
    id bigint generated always as identity primary key,
    app_id integer not null,
    game_name text not null,
    player_count integer not null check (player_count >= 0),
    recorded_at timestamptz not null
);

create index if not exists
    idx_player_count_snapshots_app_recorded
on public.player_count_snapshots (app_id, recorded_at desc);

create index if not exists
    idx_player_count_snapshots_recorded
on public.player_count_snapshots (recorded_at desc);

alter table public.player_count_snapshots enable row level security;
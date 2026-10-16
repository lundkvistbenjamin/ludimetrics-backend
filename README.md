# LudiMetrics

LudiMetrics is a Steam player-count analytics dashboard that tracks the current top games and builds a rolling 30-day history of player activity.

## Planned features

- Discover and track Steam's leading games by current player count.
- Collect player-count snapshots twice daily.
- Store historical snapshots in Supabase.
- Automatically delete snapshots older than 30 days.
- Display rankings, player-count history, and changes over time.
- Identify games with notable increases or decreases in player activity.

## Architecture

- **Data source:** Steam player-count data and a verified source for game rankings.
- **Backend:** Python and Flask.
- **Database:** Supabase.
- **Scheduled jobs:** GitHub Actions.
- **Frontend:** Lightweight HTML, CSS, and JavaScript.

## Data retention

Raw player-count snapshots are intended to be retained for 30 days. A scheduled cleanup job will remove older snapshots.

## Development status

LudiMetrics is under development. Features will be documented as they are implemented and tested.

# Ludimetrics Backend

**Live API:** https://ludimetrics-frontend.vercel.app

**Frontend Repository:** https://github.com/lundkvistbenjamin/ludimetrics-frontend

Ludimetrics is a Steam player activity monitoring platform that collects, stores, and serves concurrent player statistics for popular Steam games. The backend provides a REST API for retrieving the latest player-count snapshots and historical player activity.

The application uses Steam data collection, Supabase PostgreSQL for persistent storage, and a Flask API to make the collected statistics available to the frontend.

## Core Features

### Steam Player Activity Collection

The backend retrieves player statistics for the Steam Top 100 games, including game names, application IDs, current concurrent player counts, rankings, and peak player counts.

Game information is processed and structured before being stored for historical analysis.

### Automated Data Ingestion

A scheduled GitHub Actions workflow runs the telemetry collection process independently of frontend activity.

The ingestion pipeline retrieves Steam player statistics and stores the resulting snapshots in Supabase. This allows the application to maintain historical records without requiring users to trigger data collection manually.

### Persistent Historical Storage

Supabase PostgreSQL is used to store player-count snapshots for individual games.

Each record includes the Steam application ID, game name, player count, peak player count, rank, and recording timestamp.

This provides the historical dataset used to track changes in concurrent player activity over time.

### REST API

The Flask backend exposes endpoints for retrieving the latest stored player statistics and historical player-count records.

The API separates data collection from data presentation, allowing the frontend to request stored telemetry without directly communicating with Steam or Supabase.

### Historical Player Statistics

The backend provides historical player-count data for individual games through an application ID-based endpoint.

Historical records are returned in chronological order to support time-series visualizations in the frontend.

### Automated Testing

The project includes tests covering player statistics, Steam data retrieval, telemetry storage, and historical player-count functionality.

## Tech Stack

### Backend

- Python
- Flask
- Flask-CORS
- Requests

### Database

- Supabase PostgreSQL
- Supabase REST API

### Data Infrastructure

- Steam player statistics
- Automated Python ingestion pipeline
- GitHub Actions (scheduled telemetry collection)

### Testing

- pytest

### Deployment

- Vercel

## API Endpoints

### Health Check

`GET /`

Returns the backend service status.

### Latest Player Statistics

`GET /api/player-stats`

Returns the latest stored player statistics, including the total number of active players and the collected game records.

Example response structure:

```json
{
  "status": "OK",
  "total_active_players": 123456,
  "games": [
    {
      "app_id": 730,
      "game_name": "Counter-Strike 2",
      "player_count": 123456,
      "rank": 1,
      "peak_player_count": 123456,
      "recorded_at": "2026-11-25T12:00:00"
    }
  ]
}
```

The endpoint can also return a `PARTIAL` status when the collection contains incomplete data.

### Historical Player Statistics

`GET /api/player-stats/history`

Retrieves historical player-count records for a specific Steam application.

Query parameters:

- `app_id` — Required Steam application ID.
- `limit` — Optional maximum number of records to return. Defaults to 100 and accepts values between 1 and 1000.

Example:

`/api/player-stats/history?app_id=730&limit=100`

The response contains the requested application's historical player-count records in chronological order.

## Project Structure

```
.
├── .github/
│   └── workflows/
│       └── telemetry-cron.yml
├── app/
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── health.py
│   │   └── players.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── steam.py
│   │   └── telemetry.py
│   └── __init__.py
├── supabase/
│   └── schema.sql
├── tests/
│   ├── __init__.py
│   ├── test_player_history.py
│   ├── test_players.py
│   ├── test_steam.py
│   └── test_telemetry_history.py
├── .env.example
├── .gitignore
├── ingest.py
├── requirements.txt
├── run.py
├── wsgi.py
└── README.md
```

## Data Collection Architecture

The backend separates scheduled data ingestion from API requests.

The collection pipeline follows this process:

```
Steam Player Statistics
         |
         v
Python Ingestion Pipeline
         |
         v
Supabase PostgreSQL
         |
         v
Flask REST API
         |
         v
Ludimetrics Frontend
```

The scheduled ingestion workflow retrieves Steam player statistics and stores snapshots in Supabase.

The Flask API retrieves previously collected records and makes them available to the frontend.

Frontend requests do not initiate new Steam data collection.

## Performance & Reliability

The backend is designed around a lightweight data collection and retrieval architecture.

Key characteristics include:

- Scheduled data collection independent of frontend traffic
- Persistent storage of historical player statistics
- REST API endpoints for latest snapshots and historical records
- Separation of ingestion, database operations, and API routes
- Automated tests for core backend functionality
- CORS support for frontend API communication

By serving stored snapshots rather than collecting Steam statistics on every request, the API avoids unnecessary external requests and provides a consistent dataset to the frontend.

## Data & Limitations

Steam player statistics represent concurrent player activity at the time of collection.

The latest player statistics displayed by Ludimetrics therefore reflect the most recently stored snapshot, not necessarily live Steam activity at the exact moment a user visits the website.

Historical coverage depends on the number of successful collection runs and the availability of previously stored records.

The `peak_player_count` field represents the peak concurrent player count supplied by Steam. It should not automatically be interpreted as a historical peak calculated by Ludimetrics.

The project is intended as a portfolio application demonstrating API development, automated data ingestion, database integration, and historical data processing.

## Configuration

The backend uses environment variables for external service configuration.

Create a local `.env` file using `.env.example` as a reference.

Required configuration:

- `SUPABASE_URL` — Supabase project URL.
- `SUPABASE_KEY` — Supabase API key used by the backend.

Never commit `.env` files, database credentials, or other private configuration values to version control.

## Local Development

Install the project dependencies:

```bash
pip install -r requirements.txt
```

Configure the required environment variables in `.env`.

Start the Flask development server:

```bash
python run.py
```

The API will be available at:

`http://127.0.0.1:8000`

## License

This project is licensed under the MIT License. See the **LICENSE** file for more information.

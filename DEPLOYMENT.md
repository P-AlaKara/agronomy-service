# Deployment Guide

This app is a FastAPI service that serves both the API and the farmer-facing HTML report pages.

## 1. Local Setup

Install Python 3.12, then create a virtual environment:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements-dev.txt
```

Run tests:

```bash
pytest
```

Start the app:

```bash
uvicorn app.main:app --reload
```

Open:

```text
http://127.0.0.1:8000
```

The app creates a local SQLite database at `agronomy.db` on startup and seeds the reference variety and pest/disease tables automatically.

## 2. Environment Variables

Local defaults work without a `.env` file. For deployment, use:

```env
APP_ENV=production
DATABASE_URL=postgresql://...
BASE_URL=https://your-render-service.onrender.com
NOMINATIM_USER_AGENT=potato-agronomy-report-service/1.0
```

Notes:

- `DATABASE_URL` is optional locally. If omitted, SQLite is used.
- Render supplies `DATABASE_URL` automatically when using the included `render.yaml`.
- The app accepts Render-style `postgres://` and standard `postgresql://` URLs.
- `BASE_URL` is currently informational, but keep it set for future absolute report links.

## 3. Deploy To Render

The repo includes `render.yaml`, so the easiest path is Render Blueprint deployment.

1. Push this project to a GitHub repository.
2. In Render, choose **New** → **Blueprint**.
3. Select the repository.
4. Render will detect `render.yaml`.
5. Confirm creation of:
   - Web service: `potato-agronomy-report-service`
   - PostgreSQL database: `potato-agronomy-db`
6. Set `BASE_URL` after the service URL is assigned.
7. Deploy.

Render runs:

```bash
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

On first startup, the app creates tables and seeds reference data automatically.

## 4. Smoke Test

After deployment, open the service URL in a browser and submit the form.

You can also test the API:

```bash
curl -X POST "https://your-render-service.onrender.com/api/v1/reports" \
  -H "Content-Type: application/json" \
  -d '{
    "variety": "Shangi",
    "location": "Nakuru, Kenya",
    "planting_date": "2026-07-20",
    "seed_source": "certified",
    "previous_crop": "maize",
    "priority": "yield"
  }'
```

Expected response:

```json
{
  "report_id": "uuid",
  "status": "ready",
  "report_url": "/api/v1/reports/uuid"
}
```

Then open:

```text
https://your-render-service.onrender.com/api/v1/reports/{report_id}
```

For structured JSON:

```text
https://your-render-service.onrender.com/api/v1/reports/{report_id}.json
```

## 5. Operational Notes

- Report generation is synchronous.
- Live geocoding uses Nominatim.
- Live weather uses Open-Meteo.
- If either external API fails, the app falls back to curated Kenyan coordinates or typical-condition weather estimates.
- Reports are stored with the generated payload, so old reports do not need to be recomputed.
- The HTML report is print-ready; users can use browser print to save as PDF.

## 6. Current Limitations

- No authentication.
- No recurring alerts or scheduled updates.
- No server-side PDF renderer.
- Starter agronomy reference data should be reviewed by a Kenya potato agronomist before production use.

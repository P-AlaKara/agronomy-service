# Potato Agronomy Report Service

FastAPI service for generating one-time, print-ready potato agronomy reports for Kenyan locations.

## Run Locally

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`.

## API

- `POST /api/v1/reports` generates a report.
- `GET /api/v1/reports/{id}` returns the farmer-facing HTML report.
- `GET /api/v1/reports/{id}.json` returns structured report JSON.
- `GET /api/v1/varieties` returns supported varieties.

The service uses live Nominatim and Open-Meteo data when available, then falls back to curated Kenyan location coordinates and generated climate-normal estimates if those calls fail.

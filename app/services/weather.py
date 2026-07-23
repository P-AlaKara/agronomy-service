from datetime import date, timedelta
import math

import httpx

from app.core.config import get_settings


async def fetch_weather(lat: float, lon: float, planting_date: date, today: date | None = None) -> dict:
    today = today or date.today()
    start = min(planting_date, today)
    forecast_end = today + timedelta(days=14)
    settings = get_settings()

    try:
        async with httpx.AsyncClient(timeout=settings.http_timeout_seconds) as client:
            response = await client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": lat,
                    "longitude": lon,
                    "start_date": start.isoformat(),
                    "end_date": forecast_end.isoformat(),
                    "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,relative_humidity_2m_mean",
                    "timezone": "Africa/Nairobi",
                },
            )
            response.raise_for_status()
            daily = _normalize_daily(response.json().get("daily", {}), source="open-meteo")
            if daily:
                return {"source": "open-meteo", "forecast_available": True, "daily": daily}
    except Exception:
        pass

    return {"source": "climate-normal-fallback", "forecast_available": False, "daily": _fallback_daily(lat, start, forecast_end)}


def extend_with_normals(weather: dict, lat: float, until: date) -> list[dict]:
    daily = list(weather["daily"])
    if not daily:
        return _fallback_daily(lat, date.today(), until)
    last = date.fromisoformat(daily[-1]["date"])
    if last >= until:
        return daily
    daily.extend(_fallback_daily(lat, last + timedelta(days=1), until))
    return daily


def _normalize_daily(data: dict, source: str) -> list[dict]:
    dates = data.get("time") or []
    maxes = data.get("temperature_2m_max") or []
    mins = data.get("temperature_2m_min") or []
    precip = data.get("precipitation_sum") or []
    humidity = data.get("relative_humidity_2m_mean") or []
    rows = []
    for idx, item_date in enumerate(dates):
        if idx >= len(maxes) or idx >= len(mins):
            continue
        rows.append(
            {
                "date": item_date,
                "temp_max_c": round(float(maxes[idx]), 1),
                "temp_min_c": round(float(mins[idx]), 1),
                "precip_mm": round(float(precip[idx] if idx < len(precip) and precip[idx] is not None else 0), 1),
                "humidity_pct": round(float(humidity[idx] if idx < len(humidity) and humidity[idx] is not None else 72), 1),
                "source": source,
            }
        )
    return rows


def _fallback_daily(lat: float, start: date, end: date) -> list[dict]:
    rows = []
    span = (end - start).days + 1
    highland_adjustment = min(4.0, abs(lat) * 0.3)
    for offset in range(max(span, 0)):
        day = start + timedelta(days=offset)
        seasonal = math.sin((day.timetuple().tm_yday / 365) * math.tau)
        temp_max = 23.5 + seasonal * 1.8 - highland_adjustment
        temp_min = 10.5 + seasonal * 1.2 - highland_adjustment / 2
        wet_month = day.month in {3, 4, 5, 10, 11, 12}
        rows.append(
            {
                "date": day.isoformat(),
                "temp_max_c": round(temp_max, 1),
                "temp_min_c": round(temp_min, 1),
                "precip_mm": 5.0 if wet_month else 1.0,
                "humidity_pct": 82 if wet_month else 68,
                "source": "climate-normal-fallback",
            }
        )
    return rows

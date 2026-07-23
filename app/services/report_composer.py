from datetime import UTC, date, datetime
from difflib import get_close_matches

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import DiseasePest, Variety
from app.schemas.reports import ReportCreate
from app.services.gdd import build_timeline
from app.services.geocoding import geocode_location
from app.services.risk import score_watchlist, weather_alerts
from app.services.weather import fetch_weather


async def compose_report(db: Session, report_id: str, request: ReportCreate) -> tuple[dict, dict, Variety]:
    variety = _find_variety(db, request.variety)
    location_input = request.location.model_dump() if hasattr(request.location, "model_dump") else request.location
    location = await geocode_location(location_input)
    weather = await fetch_weather(location.lat, location.lon, request.planting_date)
    timeline_data = build_timeline(variety, request.planting_date, weather, location.lat)
    disease_pests = list(db.scalars(select(DiseasePest)).all())
    watchlist = score_watchlist(
        disease_pests=disease_pests,
        variety=variety,
        timeline=timeline_data["timeline"],
        weather=weather,
        seed_source=request.seed_source,
        previous_crop=request.previous_crop,
    )

    payload = {
        "report_id": report_id,
        "generated_at": datetime.now(UTC).isoformat(),
        "inputs": {
            "variety": variety.name,
            "requested_variety": request.variety,
            "location": {"raw": location.raw, "label": location.label, "lat": location.lat, "lon": location.lon, "source": location.source},
            "planting_date": request.planting_date.isoformat(),
            "field_size_ha": request.field_size_ha,
            "irrigation_type": request.irrigation_type,
            "seed_source": request.seed_source,
            "previous_crop": request.previous_crop,
            "priority": request.priority,
        },
        "season_overview": {
            "maturity_class": variety.maturity_class,
            "maturity_days_min": variety.maturity_days_min,
            "maturity_days_max": variety.maturity_days_max,
            "estimated_harvest_window": timeline_data["harvest_window"],
            "current_stage": timeline_data["current_stage"],
        },
        "timeline": timeline_data["timeline"],
        "practices_by_stage": timeline_data["practices_by_stage"],
        "disease_pest_watchlist": watchlist,
        "weather": {
            "source": weather["source"],
            "forecast_14day": weather["daily"][:14],
            "alerts": weather_alerts(weather["daily"]),
            "note": "Live forecast data used." if weather["forecast_available"] else "Weather sections use typical-condition fallback data.",
        },
        "narrative_summary": None,
        "content_note": "Starter agronomy content should be reviewed by a Kenya potato agronomist before production use.",
    }
    return payload, weather, variety


def _find_variety(db: Session, name: str) -> Variety:
    varieties = list(db.scalars(select(Variety)).all())
    lookup = {variety.name.lower(): variety for variety in varieties}
    if name.lower() in lookup:
        return lookup[name.lower()]
    matches = get_close_matches(name.lower(), lookup.keys(), n=1, cutoff=0.65)
    if matches:
        return lookup[matches[0]]
    return Variety(
        id=None,
        name=f"Unlisted variety ({name})",
        maturity_class="mid",
        maturity_days_min=90,
        maturity_days_max=120,
        gdd_base_temp_c=7,
        gdd_to_maturity=1450,
        disease_resistance={},
        storage_suitability="unknown",
        typical_use="unknown",
    )

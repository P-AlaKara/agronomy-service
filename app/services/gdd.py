from datetime import date, timedelta

from app.models import Variety
from app.services.weather import extend_with_normals


STAGE_THRESHOLDS = [
    ("emergence", 125),
    ("vegetative", 225),
    ("tuber_initiation", 425),
    ("tuber_bulking", 650),
    ("senescence", None),
]


PRACTICES = {
    "pre-planting": [
        "Use clean, preferably certified seed and avoid fields with recent potato, tomato, or other solanaceous crops.",
        "Prepare ridges with good drainage; potato roots are sensitive to waterlogging.",
    ],
    "emergence": [
        "Confirm plant stand and replant only where gaps are large and seed is still available.",
        "Scout for cut stems, uneven emergence, and early virus symptoms.",
    ],
    "vegetative": [
        "Time hilling before the canopy closes so developing stolons and tubers stay covered.",
        "Keep nitrogen applications moderate; excessive late nitrogen can delay maturity.",
    ],
    "tuber_initiation": [
        "Avoid moisture stress during tuber initiation to reduce tuber defects and common scab risk.",
        "Begin closer late blight scouting as canopy humidity increases.",
    ],
    "tuber_bulking": [
        "Maintain even soil moisture where irrigation is available, especially during dry spells.",
        "Continue scouting twice weekly in wet, cool, or foggy conditions.",
    ],
    "senescence": [
        "Reduce irrigation near maturity where practical and plan harvest for dry soil conditions.",
        "Handle tubers gently and cure before storage if the crop is intended for keeping.",
    ],
}


def build_timeline(variety: Variety, planting_date: date, weather: dict, lat: float) -> dict:
    season_end = planting_date + timedelta(days=max(variety.maturity_days_max or 130, 160))
    daily = extend_with_normals(weather, lat, season_end)
    cumulative = 0.0
    thresholds = [(stage, variety.gdd_to_maturity if gdd is None else gdd) for stage, gdd in STAGE_THRESHOLDS]
    hits: dict[str, dict] = {}

    forecast_last = max(date.fromisoformat(row["date"]) for row in weather["daily"]) if weather["daily"] else date.today()
    for row in daily:
        current_date = date.fromisoformat(row["date"])
        cumulative += daily_gdd(row["temp_max_c"], row["temp_min_c"], variety.gdd_base_temp_c)
        for stage, target in thresholds:
            if stage not in hits and cumulative >= target:
                hits[stage] = {
                    "stage": stage,
                    "estimated_date": current_date.isoformat(),
                    "confidence": "forecast" if current_date <= forecast_last and weather.get("forecast_available") else "estimated",
                    "gdd_target": int(target),
                }

    for stage, target in thresholds:
        if stage not in hits:
            extra_days = int(max(1, (target - cumulative) / 12))
            estimated = season_end + timedelta(days=extra_days)
            hits[stage] = {
                "stage": stage,
                "estimated_date": estimated.isoformat(),
                "confidence": "estimated",
                "gdd_target": int(target),
            }

    timeline = [hits[stage] for stage, _ in thresholds]
    senescence = date.fromisoformat(hits["senescence"]["estimated_date"])
    return {
        "timeline": timeline,
        "harvest_window": {
            "start": senescence.isoformat(),
            "end": (senescence + timedelta(days=14)).isoformat(),
            "confidence": hits["senescence"]["confidence"],
        },
        "practices_by_stage": [{"stage": stage, "actions": actions} for stage, actions in PRACTICES.items()],
        "current_stage": current_stage_for_date(timeline, date.today()),
    }


def daily_gdd(temp_max_c: float, temp_min_c: float, base_temp_c: float) -> float:
    return max(0.0, ((temp_max_c + temp_min_c) / 2) - base_temp_c)


def current_stage_for_date(timeline: list[dict], today: date) -> str:
    current = "pre-planting"
    for item in timeline:
        if date.fromisoformat(item["estimated_date"]) <= today:
            current = item["stage"]
    return current

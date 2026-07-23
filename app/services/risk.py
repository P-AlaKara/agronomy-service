from datetime import date, timedelta

from app.models import DiseasePest, Variety


RESISTANCE_FACTOR = {"high": -1, "moderate": 0, "low": 1}
RISK_LABELS = {0: "low", 1: "moderate", 2: "high"}


def score_watchlist(
    diseases_pests: list[DiseasePest],
    variety: Variety,
    timeline: list[dict],
    weather: dict,
    seed_source: str | None,
    previous_crop: str | None,
) -> list[dict]:
    soon_stages = _stages_in_window(timeline)
    rows = []
    for item in diseases_pests:
        score = 0
        reasons = []
        if set(item.affected_stages).intersection(soon_stages):
            score += 1
            reasons.append("crop is in or near a susceptible stage")

        slug = _slug(item.name)
        resistance = variety.disease_resistance.get(slug)
        if resistance:
            score += RESISTANCE_FACTOR.get(resistance, 0)
            reasons.append(f"variety resistance is {resistance}")

        weather_score, weather_reason = _weather_trigger(item.trigger_conditions, weather["daily"][:14])
        score += weather_score
        if weather_reason:
            reasons.append(weather_reason)

        if seed_source == "farm_saved" and item.name in {"Potato Virus Y", "Bacterial Wilt"}:
            score += 1
            reasons.append("farm-saved seed can raise seed-borne disease risk")

        if previous_crop and previous_crop.lower() in {"potato", "tomato", "capsicum", "eggplant"}:
            if item.name in {"Bacterial Wilt", "Common Scab"}:
                score += 1
                reasons.append("recent solanaceous crop increases rotation-related pressure")

        score = min(2, max(0, score))
        rows.append(
            {
                "name": item.name,
                "type": item.type,
                "risk": RISK_LABELS[score],
                "reason": "; ".join(reasons) if reasons else "no strong trigger in the current inputs",
                "scouting_notes": item.scouting_notes,
                "management_notes": item.management_notes,
            }
        )

    return sorted(rows, key=lambda row: {"high": 0, "moderate": 1, "low": 2}[row["risk"]])


def weather_alerts(daily: list[dict]) -> list[dict]:
    alerts = []
    for row in daily[:14]:
        if row["temp_min_c"] <= 3:
            alerts.append({"type": "frost_risk", "date": row["date"], "detail": "Night temperature is low enough to watch for frost pockets."})
        if row["precip_mm"] >= 25:
            alerts.append({"type": "heavy_rain", "date": row["date"], "detail": "Heavy rain may increase erosion, waterlogging, and foliar disease pressure."})
        if row["temp_max_c"] >= 29:
            alerts.append({"type": "heat_stress", "date": row["date"], "detail": "High daytime temperature may reduce tuber bulking efficiency."})
    return alerts


def _stages_in_window(timeline: list[dict]) -> set[str]:
    today = date.today()
    end = today + timedelta(days=21)
    stages = {"pre-planting"}
    for item in timeline:
        stage_date = date.fromisoformat(item["estimated_date"])
        if stage_date <= end:
            stages.add(item["stage"])
    return stages


def _weather_trigger(conditions: dict, daily: list[dict]) -> tuple[int, str | None]:
    if not daily:
        return 0, None

    if "min_humidity" in conditions and "temp_range_c" in conditions:
        low, high = conditions["temp_range_c"]
        streak = 0
        needed = conditions.get("consecutive_days", 2)
        for row in daily:
            if row["humidity_pct"] >= conditions["min_humidity"] and low <= row["temp_max_c"] <= high:
                streak += 1
            else:
                streak = 0
            if streak >= needed:
                return 1, f"forecast has {needed}+ humid days in a favorable temperature range"

    if conditions.get("wet_soil") and sum(row["precip_mm"] for row in daily[:7]) >= 20:
        return 1, "recent or forecast rainfall may keep soils wet"

    if conditions.get("dry_spell_days"):
        dry_days = sum(1 for row in daily[:7] if row["precip_mm"] < 1)
        if dry_days >= conditions["dry_spell_days"]:
            return 1, "forecast includes a dry spell"

    if conditions.get("dry_tuber_initiation"):
        dry_days = sum(1 for row in daily[:10] if row["precip_mm"] < 1)
        if dry_days >= 5:
            return 1, "dry conditions may overlap tuber initiation"

    return 0, None


def _slug(name: str) -> str:
    return name.lower().replace(" ", "_")

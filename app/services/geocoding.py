from dataclasses import dataclass

import httpx

from app.core.config import get_settings


@dataclass(frozen=True)
class GeocodedLocation:
    raw: str
    lat: float
    lon: float
    label: str
    source: str


KENYA_LOCATIONS = {
    "nakuru": (-0.3031, 36.08, "Nakuru, Kenya"),
    "nyandarua": (-0.1804, 36.5229, "Nyandarua County, Kenya"),
    "kiambu": (-1.0314, 36.8681, "Kiambu County, Kenya"),
    "meru": (0.047, 37.6498, "Meru, Kenya"),
    "nyeri": (-0.4201, 36.9476, "Nyeri, Kenya"),
    "bomet": (-0.7813, 35.3416, "Bomet, Kenya"),
    "narok": (-1.0783, 35.8601, "Narok, Kenya"),
    "nandi": (0.1836, 35.1269, "Nandi County, Kenya"),
    "kericho": (-0.3677, 35.2831, "Kericho, Kenya"),
    "eldoret": (0.5143, 35.2698, "Eldoret, Kenya"),
}


async def geocode_location(location: str | dict) -> GeocodedLocation:
    if isinstance(location, dict):
        return GeocodedLocation(
            raw=f"{location['lat']}, {location['lon']}",
            lat=float(location["lat"]),
            lon=float(location["lon"]),
            label="Provided coordinates, Kenya",
            source="input",
        )

    raw = location.strip()
    match = _fallback_match(raw)
    settings = get_settings()
    try:
        async with httpx.AsyncClient(timeout=settings.http_timeout_seconds) as client:
            response = await client.get(
                "https://nominatim.openstreetmap.org/search",
                params={"q": raw, "format": "jsonv2", "countrycodes": "ke", "limit": 1},
                headers={"User-Agent": settings.nominatim_user_agent},
            )
            response.raise_for_status()
            data = response.json()
            if data:
                item = data[0]
                return GeocodedLocation(
                    raw=raw,
                    lat=float(item["lat"]),
                    lon=float(item["lon"]),
                    label=item.get("display_name", raw),
                    source="nominatim",
                )
    except Exception:
        pass

    if match:
        return match
    return GeocodedLocation(raw=raw, lat=-0.3031, lon=36.08, label=f"{raw} (fallback: Nakuru)", source="fallback")


def _fallback_match(raw: str) -> GeocodedLocation | None:
    text = raw.lower()
    for name, (lat, lon, label) in KENYA_LOCATIONS.items():
        if name in text:
            return GeocodedLocation(raw=raw, lat=lat, lon=lon, label=label, source="curated")
    return None

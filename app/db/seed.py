from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import DiseasePest, Variety


VARIETIES = [
    {
        "name": "Shangi",
        "maturity_class": "early",
        "maturity_days_min": 75,
        "maturity_days_max": 95,
        "gdd_base_temp_c": 7,
        "gdd_to_maturity": 1250,
        "disease_resistance": {"late_blight": "low", "bacterial_wilt": "low", "pvy": "moderate"},
        "storage_suitability": "fair",
        "typical_use": "table",
    },
    {
        "name": "Tigoni",
        "maturity_class": "mid",
        "maturity_days_min": 90,
        "maturity_days_max": 120,
        "gdd_base_temp_c": 7,
        "gdd_to_maturity": 1450,
        "disease_resistance": {"late_blight": "moderate", "bacterial_wilt": "moderate", "pvy": "moderate"},
        "storage_suitability": "good",
        "typical_use": "table",
    },
    {
        "name": "Asante",
        "maturity_class": "mid",
        "maturity_days_min": 90,
        "maturity_days_max": 110,
        "gdd_base_temp_c": 7,
        "gdd_to_maturity": 1400,
        "disease_resistance": {"late_blight": "moderate", "bacterial_wilt": "moderate", "pvy": "moderate"},
        "storage_suitability": "fair",
        "typical_use": "table",
    },
    {
        "name": "Kenya Mpya",
        "maturity_class": "mid",
        "maturity_days_min": 90,
        "maturity_days_max": 120,
        "gdd_base_temp_c": 7,
        "gdd_to_maturity": 1450,
        "disease_resistance": {"late_blight": "moderate", "bacterial_wilt": "moderate", "pvy": "moderate"},
        "storage_suitability": "good",
        "typical_use": "table",
    },
    {
        "name": "Dutch Robijn",
        "maturity_class": "late",
        "maturity_days_min": 110,
        "maturity_days_max": 140,
        "gdd_base_temp_c": 7,
        "gdd_to_maturity": 1650,
        "disease_resistance": {"late_blight": "low", "bacterial_wilt": "moderate", "pvy": "moderate"},
        "storage_suitability": "good",
        "typical_use": "processing",
    },
    {
        "name": "Kenya Baraka",
        "maturity_class": "late",
        "maturity_days_min": 110,
        "maturity_days_max": 140,
        "gdd_base_temp_c": 7,
        "gdd_to_maturity": 1650,
        "disease_resistance": {"late_blight": "moderate", "bacterial_wilt": "moderate", "pvy": "moderate"},
        "storage_suitability": "good",
        "typical_use": "table",
    },
    {
        "name": "Markies",
        "maturity_class": "late",
        "maturity_days_min": 115,
        "maturity_days_max": 145,
        "gdd_base_temp_c": 7,
        "gdd_to_maturity": 1700,
        "disease_resistance": {"late_blight": "moderate", "bacterial_wilt": "moderate", "pvy": "moderate"},
        "storage_suitability": "good",
        "typical_use": "processing",
    },
]


DISEASES_PESTS = [
    {
        "name": "Late Blight",
        "type": "disease",
        "trigger_conditions": {"min_humidity": 85, "temp_range_c": [10, 24], "consecutive_days": 2},
        "affected_stages": ["vegetative", "tuber_initiation", "tuber_bulking"],
        "scouting_notes": "Check lower leaves and shaded canopy areas for water-soaked lesions, pale margins, or rapid leaf collapse.",
        "management_notes": "Maintain protective fungicide coverage where local guidance recommends it, improve airflow, and remove volunteer potatoes nearby.",
    },
    {
        "name": "Bacterial Wilt",
        "type": "disease",
        "trigger_conditions": {"min_temp_c": 20, "wet_soil": True},
        "affected_stages": ["vegetative", "tuber_initiation", "tuber_bulking"],
        "scouting_notes": "Watch for one-sided wilting during warm periods and check suspect stems for bacterial streaming in clean water.",
        "management_notes": "Use certified seed, rogue affected plants carefully, avoid moving soil from affected plots, and rotate out of solanaceous crops.",
    },
    {
        "name": "Potato Virus Y",
        "type": "disease",
        "trigger_conditions": {"seed_borne": True},
        "affected_stages": ["emergence", "vegetative"],
        "scouting_notes": "Look for mosaic, leaf distortion, and uneven growth soon after emergence.",
        "management_notes": "Prefer certified seed, remove symptomatic plants early, and control aphid pressure where it is locally significant.",
    },
    {
        "name": "Cutworms",
        "type": "pest",
        "trigger_conditions": {"dry_spell_days": 4},
        "affected_stages": ["emergence", "vegetative"],
        "scouting_notes": "Inspect missing plants and soil around stems for cut seedlings, especially after dry nights.",
        "management_notes": "Keep field edges clean before planting and spot-treat only where scouting confirms active damage.",
    },
    {
        "name": "Common Scab",
        "type": "disease",
        "trigger_conditions": {"dry_tuber_initiation": True},
        "affected_stages": ["tuber_initiation"],
        "scouting_notes": "Scab is confirmed at harvest, but risk rises when soils are dry around tuber initiation.",
        "management_notes": "Avoid moisture stress during tuber initiation, use clean seed, and avoid short rotations from potato or other host crops.",
    },
]


def seed_reference_data(db: Session) -> None:
    if not db.scalar(select(Variety.id).limit(1)):
        db.add_all(Variety(**item) for item in VARIETIES)
    if not db.scalar(select(DiseasePest.id).limit(1)):
        db.add_all(DiseasePest(**item) for item in DISEASES_PESTS)
    db.commit()

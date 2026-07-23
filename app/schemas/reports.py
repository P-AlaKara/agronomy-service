from datetime import date
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator


IrrigationType = Literal["rainfed", "drip", "sprinkler"]
SeedSource = Literal["certified", "farm_saved"]
Priority = Literal["yield", "storage", "fresh_market"]


class Coordinates(BaseModel):
    lat: float = Field(ge=-5.0, le=5.5)
    lon: float = Field(ge=33.0, le=42.5)


class ReportCreate(BaseModel):
    variety: str = Field(min_length=1, max_length=120)
    location: str | Coordinates = Field(..., description="Kenyan place name or coordinates")
    planting_date: date
    field_size_ha: float | None = Field(default=None, gt=0)
    irrigation_type: IrrigationType | None = None
    seed_source: SeedSource | None = None
    previous_crop: str | None = Field(default=None, max_length=80)
    priority: Priority | None = None
    contact_email: EmailStr | None = None

    @field_validator("variety", "previous_crop", mode="before")
    @classmethod
    def strip_optional_text(cls, value):
        return value.strip() if isinstance(value, str) else value


class ReportCreated(BaseModel):
    report_id: str
    status: Literal["ready"] = "ready"
    report_url: str


class VarietyOut(BaseModel):
    id: int
    name: str
    maturity_class: str
    maturity_days_min: int | None
    maturity_days_max: int | None
    typical_use: str | None

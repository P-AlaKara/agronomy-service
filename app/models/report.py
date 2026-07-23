import uuid
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON, TypeDecorator

from app.db.session import Base


class GUID(TypeDecorator):
    impl = String
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == "postgresql":
            return dialect.type_descriptor(PG_UUID(as_uuid=True))
        return dialect.type_descriptor(String(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if dialect.name == "postgresql":
            return value if isinstance(value, uuid.UUID) else uuid.UUID(str(value))
        return str(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        return value if isinstance(value, uuid.UUID) else uuid.UUID(str(value))


class Variety(Base):
    __tablename__ = "varieties"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    maturity_class: Mapped[str] = mapped_column(String(20), nullable=False)
    maturity_days_min: Mapped[int | None] = mapped_column(Integer)
    maturity_days_max: Mapped[int | None] = mapped_column(Integer)
    gdd_base_temp_c: Mapped[float] = mapped_column(Float, default=7.0)
    gdd_to_maturity: Mapped[int] = mapped_column(Integer, default=1450)
    disease_resistance: Mapped[dict] = mapped_column(JSON, default=dict)
    storage_suitability: Mapped[str | None] = mapped_column(String(20))
    typical_use: Mapped[str | None] = mapped_column(String(40))


class DiseasePest(Base):
    __tablename__ = "diseases_pests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    type: Mapped[str] = mapped_column(String(20), nullable=False)
    trigger_conditions: Mapped[dict] = mapped_column(JSON, default=dict)
    affected_stages: Mapped[list[str]] = mapped_column(JSON, default=list)
    scouting_notes: Mapped[str] = mapped_column(Text, nullable=False)
    management_notes: Mapped[str] = mapped_column(Text, nullable=False)


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    variety_id: Mapped[int | None] = mapped_column(ForeignKey("varieties.id"), nullable=True)
    location_raw: Mapped[str] = mapped_column(Text, nullable=False)
    latitude: Mapped[float | None] = mapped_column(Float)
    longitude: Mapped[float | None] = mapped_column(Float)
    planting_date: Mapped[date] = mapped_column(Date, nullable=False)
    field_size_ha: Mapped[float | None] = mapped_column(Float)
    irrigation_type: Mapped[str | None] = mapped_column(String(30))
    seed_source: Mapped[str | None] = mapped_column(String(30))
    previous_crop: Mapped[str | None] = mapped_column(String(80))
    priority: Mapped[str | None] = mapped_column(String(40))
    contact_email: Mapped[str | None] = mapped_column(String(255))
    report_payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    weather_snapshot: Mapped[dict | None] = mapped_column(JSON)

    variety: Mapped[Variety | None] = relationship()

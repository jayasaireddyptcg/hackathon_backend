import uuid
from datetime import datetime, timezone

from sqlalchemy import String, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class Encounter(Base):
    __tablename__ = "encounters"

    id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    tenant_id: Mapped[str] = mapped_column(String, index=True)

    patient_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("patients.id"),
        index=True
    )

    doctor_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("users.id"),
        index=True
    )

    encounter_type: Mapped[str] = mapped_column(String)
    # outpatient | inpatient | telehealth

    status: Mapped[str] = mapped_column(String)
    # scheduled | in_progress | completed

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True
    )

    ended_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )
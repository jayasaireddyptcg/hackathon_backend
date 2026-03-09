import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import String, Text, DateTime, ForeignKey, JSON, Date
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class DischargeSummary(Base):

    __tablename__ = "discharge_summaries"

    id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    encounter_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("encounters.id"),
        index=True
    )

    doctor_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("users.id"),
        index=True
    )

    tenant_id: Mapped[str] = mapped_column(String, index=True)

    status: Mapped[str] = mapped_column(String, default="pending")

    admission_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    discharge_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    chief_complaint: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    hospital_course: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    discharge_diagnosis: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    discharge_condition: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    discharge_disposition: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    discharge_instructions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    medications: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

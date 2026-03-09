import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class PriorAuth(Base):

    __tablename__ = "prior_auth"

    id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    encounter_id: Mapped[Optional[str]] = mapped_column(
        String,
        ForeignKey("encounters.id"),
        nullable=True,
        index=True
    )

    doctor_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("users.id"),
        index=True
    )

    tenant_id: Mapped[str] = mapped_column(String, index=True)

    patient_name: Mapped[str] = mapped_column(String)
    patient_dob: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    
    insurance_provider: Mapped[str] = mapped_column(String)
    insurance_member_id: Mapped[str] = mapped_column(String)
    
    procedure_code: Mapped[str] = mapped_column(String)
    procedure_description: Mapped[str] = mapped_column(Text)
    
    diagnosis_codes: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    clinical_rationale: Mapped[str] = mapped_column(Text)
    
    status: Mapped[str] = mapped_column(String, default="pending")
    generated_letter: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )
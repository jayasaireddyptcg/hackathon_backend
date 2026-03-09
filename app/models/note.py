import uuid
from datetime import datetime, timezone

from sqlalchemy import String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class Note(Base):

    __tablename__ = "notes"

    id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    tenant_id: Mapped[str] = mapped_column(String, index=True)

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

    status: Mapped[str] = mapped_column(String)
    # pending | review | approved | failed

    input_type: Mapped[str] = mapped_column(String)
    # audio | text

    text_content: Mapped[str | None] = mapped_column(Text, nullable=True)

    soap_subjective: Mapped[str | None] = mapped_column(Text, nullable=True)
    soap_objective: Mapped[str | None] = mapped_column(Text, nullable=True)
    soap_assessment: Mapped[str | None] = mapped_column(Text, nullable=True)
    soap_plan: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )
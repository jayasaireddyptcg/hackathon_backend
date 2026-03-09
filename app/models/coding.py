import uuid
from datetime import datetime, timezone

from sqlalchemy import String, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class Coding(Base):

    __tablename__ = "codings"

    id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    note_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("notes.id"),
        index=True
    )

    code_type: Mapped[str] = mapped_column(String)
    # ICD10 or CPT

    code: Mapped[str] = mapped_column(String)

    description: Mapped[str] = mapped_column(String)

    confidence: Mapped[str] = mapped_column(String)

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )
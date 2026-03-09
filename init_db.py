"""Create all tables and seed a default admin + doctor user."""
import asyncio
import uuid
from datetime import datetime

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from app.core.config import settings
from app.infrastructure.database.base import Base
from app.infrastructure.database.session import AsyncSessionLocal
from app.core.security import hash_password

# Import all models so Base.metadata knows about them
from app.models.user import User
from app.models.patient import Patient
from app.models.encounter import Encounter
from app.models.note import Note
from app.models.coding import Coding
from app.models.discharge import Discharge
from app.models.discharge_summary import DischargeSummary
from app.models.prior_auth import PriorAuth
from app.models.audit_log import AuditLog


async def init():
    engine = create_async_engine(settings.DATABASE_URL, echo=False)

    print("Creating all tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✓ All tables created")

    await engine.dispose()

    async with AsyncSessionLocal() as db:
        from sqlalchemy import select

        # Seed admin user
        result = await db.execute(select(User).where(User.email == "admin@medai.com"))
        if not result.scalar_one_or_none():
            db.add(User(
                id=str(uuid.uuid4()),
                tenant_id="default-clinic",
                email="admin@medai.com",
                password_hash=hash_password("admin123"),
                first_name="Admin",
                last_name="User",
                role="admin",
                is_active=True,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            ))
            await db.commit()
            print("✓ Admin user created  →  admin@medai.com / admin123")
        else:
            print("✓ Admin user already exists")

        # Seed doctor user
        result = await db.execute(select(User).where(User.email == "doctor@medai.com"))
        if not result.scalar_one_or_none():
            db.add(User(
                id=str(uuid.uuid4()),
                tenant_id="default-clinic",
                email="doctor@medai.com",
                password_hash=hash_password("doctor123"),
                first_name="Demo",
                last_name="Doctor",
                role="doctor",
                npi_number="1234567890",
                is_active=True,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            ))
            await db.commit()
            print("✓ Doctor user created  →  doctor@medai.com / doctor123")
        else:
            print("✓ Doctor user already exists")

    print("\n✓ Database ready.")


if __name__ == "__main__":
    asyncio.run(init())

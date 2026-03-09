from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.patient import Patient


class PatientRepository:

    async def create(self, db: AsyncSession, patient: Patient):

        db.add(patient)
        await db.commit()
        await db.refresh(patient)

        return patient


    async def get_by_id(self, db: AsyncSession, patient_id: str):

        result = await db.execute(
            select(Patient).where(Patient.id == patient_id)
        )

        return result.scalar_one_or_none()


    async def list(self, db: AsyncSession):

        result = await db.execute(select(Patient))

        return result.scalars().all()
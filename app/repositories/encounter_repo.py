from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.encounter import Encounter


class EncounterRepository:

    async def create(self, db: AsyncSession, encounter: Encounter):

        db.add(encounter)
        await db.commit()
        await db.refresh(encounter)

        return encounter


    async def get_by_id(self, db: AsyncSession, encounter_id: str):

        result = await db.execute(
            select(Encounter).where(Encounter.id == encounter_id)
        )

        return result.scalar_one_or_none()


    async def list(self, db: AsyncSession):

        result = await db.execute(select(Encounter))

        return result.scalars().all()
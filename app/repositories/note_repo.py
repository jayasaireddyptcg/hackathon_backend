from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.note import Note


class NoteRepository:

    async def create(self, db: AsyncSession, note: Note):

        db.add(note)
        await db.commit()
        await db.refresh(note)

        return note


    async def get_by_id(self, db: AsyncSession, note_id: str):

        result = await db.execute(
            select(Note).where(Note.id == note_id)
        )

        return result.scalar_one_or_none()
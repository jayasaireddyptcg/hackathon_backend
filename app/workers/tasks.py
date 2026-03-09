import asyncio
from app.workers.celery_app import celery
from app.jobs.soap_job import SOAPJob
from app.infrastructure.database.session import AsyncSessionLocal
from app.repositories.note_repo import NoteRepository


@celery.task
def generate_soap(note_id):

    async def _run():
        async with AsyncSessionLocal() as db:
            repo = NoteRepository()
            note = await repo.get_by_id(db, note_id)
            if note:
                job = SOAPJob()
                await job.run(db, note)

    asyncio.run(_run())
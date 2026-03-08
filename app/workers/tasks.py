from app.workers.celery_app import celery
from app.jobs.soap_job import SOAPJob


@celery.task
def generate_soap(note_id):

    job = SOAPJob()

    job.run(note_id)
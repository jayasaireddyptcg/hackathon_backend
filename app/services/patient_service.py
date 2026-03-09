import uuid
from app.models.patient import Patient
from app.repositories.patient_repo import PatientRepository


class PatientService:

    def __init__(self):
        self.repo = PatientRepository()


    async def create_patient(self, db, payload, tenant_id):

        patient = Patient(
            id=str(uuid.uuid4()),
            tenant_id=tenant_id,
            mrn=payload.mrn,
            first_name=payload.first_name,
            last_name=payload.last_name,
            gender=payload.gender,
            date_of_birth=payload.date_of_birth,
            phone=payload.phone,
            email=payload.email,
            address=payload.address
        )

        return await self.repo.create(db, patient)


    async def get_patient(self, db, patient_id):

        return await self.repo.get_by_id(db, patient_id)


    async def list_patients(self, db):

        return await self.repo.list(db)
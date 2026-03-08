from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.schemas.patient_schema import PatientCreate, PatientResponse
from app.services.patient_service import PatientService

router = APIRouter(prefix="/patients", tags=["patients"])

service = PatientService()


@router.post("/", response_model=PatientResponse)
async def create_patient(
    payload: PatientCreate,
    db: AsyncSession = Depends(get_db)
):

    patient = await service.create_patient(
        db,
        payload,
        tenant_id="default-clinic"
    )

    return patient


@router.get("/")
async def list_patients(
    db: AsyncSession = Depends(get_db)
):

    return await service.list_patients(db)


@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient(
    patient_id: str,
    db: AsyncSession = Depends(get_db)
):

    patient = await service.get_patient(db, patient_id)

    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    return patient
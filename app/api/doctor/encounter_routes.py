from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_current_user
from app.api.deps import get_db
from app.schemas.encounter_schema import (
    EncounterCreate,
    EncounterResponse
)
from app.services.encounter_service import EncounterService


router = APIRouter(prefix="/encounters", tags=["encounters"])

service = EncounterService()


@router.post("/", response_model=EncounterResponse)
async def create_encounter(
    payload: EncounterCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):

    encounter = await service.create_encounter(
        db,
        payload,
        doctor_id=current_user["id"],
        tenant_id=current_user["tenant_id"]
    )

    return encounter


@router.get("/")
async def list_encounters(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):

    return await service.list_encounters(db)


@router.get("/{encounter_id}", response_model=EncounterResponse)
async def get_encounter(
    encounter_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):

    encounter = await service.get_encounter(db, encounter_id)

    if not encounter:
        raise HTTPException(status_code=404, detail="Encounter not found")

    return encounter
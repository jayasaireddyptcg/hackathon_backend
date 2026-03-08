from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone
import uuid

from app.api.deps import get_db, get_current_user
from app.models.discharge_summary import DischargeSummary
from app.models.encounter import Encounter

router = APIRouter(prefix="/doctor/discharge", tags=["discharge"])


@router.post("/generate")
async def generate_discharge_summary(
    payload: dict,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Generate a discharge summary for an encounter"""
    
    encounter_id = payload.get("encounter_id")
    if not encounter_id:
        raise HTTPException(status_code=400, detail="encounter_id is required")
    
    # Check if encounter exists
    encounter_result = await db.execute(
        select(Encounter).where(Encounter.id == encounter_id)
    )
    encounter = encounter_result.scalar_one_or_none()
    if not encounter:
        raise HTTPException(status_code=404, detail="Encounter not found")
    
    # Create discharge summary
    discharge = DischargeSummary(
        id=str(uuid.uuid4()),
        encounter_id=encounter_id,
        doctor_id=current_user["id"],
        tenant_id=current_user["tenant_id"],
        status="completed",
        admission_date=encounter.created_at,
        discharge_date=datetime.now(timezone.utc),
        chief_complaint="Generated from encounter",
        hospital_course="AI-generated hospital course summary",
        discharge_diagnosis="Primary diagnosis from encounter",
        discharge_condition="Stable",
        discharge_disposition="Home",
        discharge_instructions="Follow up with primary care physician in 1-2 weeks",
        medications=[],
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    
    db.add(discharge)
    await db.commit()
    await db.refresh(discharge)
    
    return {
        "id": discharge.id,
        "status": "completed",
        "poll_url": f"/doctor/discharge/{discharge.id}"
    }


@router.get("/{discharge_id}")
async def get_discharge_summary(
    discharge_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Get a discharge summary by ID"""
    
    result = await db.execute(
        select(DischargeSummary).where(DischargeSummary.id == discharge_id)
    )
    discharge = result.scalar_one_or_none()
    
    if not discharge:
        raise HTTPException(status_code=404, detail="Discharge summary not found")
    
    return {
        "id": discharge.id,
        "encounter_id": discharge.encounter_id,
        "status": discharge.status,
        "admission_date": discharge.admission_date.isoformat() if discharge.admission_date else None,
        "discharge_date": discharge.discharge_date.isoformat() if discharge.discharge_date else None,
        "chief_complaint": discharge.chief_complaint,
        "hospital_course": discharge.hospital_course,
        "discharge_diagnosis": discharge.discharge_diagnosis,
        "discharge_condition": discharge.discharge_condition,
        "discharge_disposition": discharge.discharge_disposition,
        "discharge_instructions": discharge.discharge_instructions,
        "medications": discharge.medications or [],
        "created_at": discharge.created_at.isoformat() if discharge.created_at else None,
    }


@router.post("/{discharge_id}/finalize")
async def finalize_discharge_summary(
    discharge_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Finalize a discharge summary"""
    
    result = await db.execute(
        select(DischargeSummary).where(DischargeSummary.id == discharge_id)
    )
    discharge = result.scalar_one_or_none()
    
    if not discharge:
        raise HTTPException(status_code=404, detail="Discharge summary not found")
    
    discharge.status = "finalized"
    discharge.updated_at = datetime.utcnow()
    await db.commit()
    
    return {
        "id": discharge.id,
        "status": "finalized",
        "download_url": f"/api/discharge/{discharge_id}/pdf",
        "finalized_at": datetime.utcnow().isoformat()
    }

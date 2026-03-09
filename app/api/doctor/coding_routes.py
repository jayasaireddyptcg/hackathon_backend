from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

from app.api.deps import get_db, get_current_user
from app.models.coding import Coding
from app.models.note import Note

router = APIRouter(prefix="/doctor/codings", tags=["codings"])


@router.get("/{encounter_id}")
async def get_codings(
    encounter_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Get coding suggestions for an encounter"""
    
    # Get the most recent note for this encounter
    note_result = await db.execute(
        select(Note)
        .where(Note.encounter_id == encounter_id)
        .order_by(Note.created_at.desc())
        .limit(1)
    )
    note = note_result.scalar_one_or_none()
    
    if not note:
        return {
            "encounter_id": encounter_id,
            "icd_codes": [],
            "cpt_codes": [],
            "status": "pending"
        }
    
    # Get all codings for this note
    codings_result = await db.execute(
        select(Coding).where(Coding.note_id == note.id)
    )
    codings = codings_result.scalars().all()
    
    # Aggregate codes by type
    icd_codes = []
    cpt_codes = []
    
    for coding in codings:
        code_entry = {
            "code": coding.code,
            "description": coding.description,
            "confidence": float(coding.confidence) if coding.confidence else 0.0
        }
        
        if coding.code_type == "ICD10":
            icd_codes.append(code_entry)
        elif coding.code_type == "CPT":
            cpt_codes.append(code_entry)
    
    return {
        "encounter_id": encounter_id,
        "icd_codes": icd_codes,
        "cpt_codes": cpt_codes,
        "status": "completed" if codings else "pending",
        "created_at": codings[0].created_at.isoformat() if codings else None
    }


@router.post("/{encounter_id}/submit")
async def submit_coding(
    encounter_id: str,
    payload: dict,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Submit approved coding for an encounter"""
    
    # Get the note for this encounter
    note_result = await db.execute(
        select(Note).where(Note.encounter_id == encounter_id)
    )
    note = note_result.scalar_one_or_none()
    
    if not note:
        raise HTTPException(status_code=404, detail="Note not found for encounter")
    
    # For now, just return success - in a real system we'd update the codes
    return {
        "id": note.id,
        "status": "submitted",
        "submitted_at": datetime.utcnow().isoformat()
    }
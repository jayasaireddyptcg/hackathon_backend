from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timedelta, timezone

from app.api.deps import get_db, get_current_user
from app.models.note import Note
from app.models.encounter import Encounter
from app.models.patient import Patient

router = APIRouter(prefix="/doctor/dashboard", tags=["dashboard"])


@router.get("/overview")
async def get_dashboard_overview(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Get dashboard overview statistics for the current doctor"""
    
    doctor_id = current_user["id"]
    
    # Get total patients (count distinct patients from encounters)
    patients_result = await db.execute(
        select(func.count(func.distinct(Encounter.patient_id)))
        .where(Encounter.doctor_id == doctor_id)
    )
    total_patients = patients_result.scalar() or 0
    
    # Get encounters in last 30 days
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    encounters_result = await db.execute(
        select(func.count(Encounter.id))
        .where(Encounter.doctor_id == doctor_id)
        .where(Encounter.created_at >= thirty_days_ago)
    )
    recent_encounters = encounters_result.scalar() or 0
    
    # Get notes statistics
    notes_result = await db.execute(
        select(Note).where(Note.doctor_id == doctor_id)
    )
    all_notes = notes_result.scalars().all()
    total_notes = len(all_notes)
    pending_notes = sum(1 for n in all_notes if n.status == "pending")
    approved_notes = sum(1 for n in all_notes if n.status == "approved")
    
    # Get recent notes
    recent_notes_result = await db.execute(
        select(Note)
        .where(Note.doctor_id == doctor_id)
        .order_by(Note.created_at.desc())
        .limit(5)
    )
    recent_notes = recent_notes_result.scalars().all()
    
    return {
        "stats": {
            "total_patients": total_patients,
            "recent_encounters": recent_encounters,
            "total_notes": total_notes,
            "pending_notes": pending_notes,
            "approved_notes": approved_notes,
            "approval_rate": round((approved_notes / total_notes * 100), 1) if total_notes > 0 else 0,
        },
        "recent_notes": [
            {
                "id": n.id,
                "encounter_id": n.encounter_id,
                "patient_name": "Patient",
                "status": n.status,
                "created_at": n.created_at.isoformat() if n.created_at else None,
                "input_type": n.input_type,
            }
            for n in recent_notes
        ],
        "ai_pipeline_status": {
            "active_jobs": 0,
            "queue_length": 0,
            "avg_processing_time_sec": 45,
        }
    }

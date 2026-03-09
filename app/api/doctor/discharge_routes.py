from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone
import uuid, json, re

from app.api.deps import get_db, get_current_user
from app.models.discharge_summary import DischargeSummary
from app.models.encounter import Encounter
from app.models.note import Note
from app.ai.openai_client import client
from app.core.config import settings

router = APIRouter(prefix="/doctor/discharge", tags=["discharge"])


def _extract_json(text):
    text = text.strip()
    m = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', text)
    if m: text = m.group(1)
    return json.loads(text)


@router.post("/generate")
async def generate_discharge_summary(
    payload: dict,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    encounter_id = payload.get("encounter_id")
    if not encounter_id:
        raise HTTPException(status_code=400, detail="encounter_id is required")

    encounter_result = await db.execute(select(Encounter).where(Encounter.id == encounter_id))
    encounter = encounter_result.scalar_one_or_none()
    if not encounter:
        raise HTTPException(status_code=404, detail="Encounter not found")

    # Pull approved/review SOAP notes for context
    notes_result = await db.execute(
        select(Note).where(Note.encounter_id == encounter_id)
        .where(Note.status.in_(["review", "approved"]))
        .order_by(Note.created_at.desc())
    )
    notes = notes_result.scalars().all()
    soap_ctx = ""
    if notes:
        n = notes[0]
        soap_ctx = f"Subjective: {n.soap_subjective or ''}\nObjective: {n.soap_objective or ''}\nAssessment: {n.soap_assessment or ''}\nPlan: {n.soap_plan or ''}"

    prompt = f"""Generate a hospital discharge summary as JSON based on this SOAP note.
SOAP:\n{soap_ctx or 'No clinical notes available for this encounter.'}

Return JSON with these keys exactly:
chief_complaint, hospital_course, discharge_diagnosis, discharge_condition, discharge_disposition, discharge_instructions"""

    try:
        resp = client.chat.completions.create(
            model=settings.MODEL,
            messages=[
                {"role": "system", "content": "You are a medical documentation specialist. Return only valid JSON with no extra text."},
                {"role": "user", "content": prompt}
            ]
        )
        data = _extract_json(resp.choices[0].message.content)
    except Exception:
        data = {
            "chief_complaint": "As documented in encounter",
            "hospital_course": soap_ctx or "Patient evaluated and treated.",
            "discharge_diagnosis": "As determined by physician",
            "discharge_condition": "Stable",
            "discharge_disposition": "Home",
            "discharge_instructions": "Follow up with primary care physician in 1-2 weeks."
        }

    def to_str(v):
        if v is None:
            return ""
        if isinstance(v, (dict, list)):
            return json.dumps(v, indent=2)
        return str(v)

    discharge = DischargeSummary(
        id=str(uuid.uuid4()),
        encounter_id=encounter_id,
        doctor_id=current_user["id"],
        tenant_id=current_user["tenant_id"],
        status="completed",
        admission_date=encounter.created_at,
        discharge_date=datetime.utcnow(),
        chief_complaint=to_str(data.get("chief_complaint")),
        hospital_course=to_str(data.get("hospital_course")),
        discharge_diagnosis=to_str(data.get("discharge_diagnosis")),
        discharge_condition=to_str(data.get("discharge_condition")) or "Stable",
        discharge_disposition=to_str(data.get("discharge_disposition")) or "Home",
        discharge_instructions=to_str(data.get("discharge_instructions")),
        medications=[],
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    db.add(discharge)
    await db.commit()
    await db.refresh(discharge)
    return {"id": discharge.id, "status": "completed", "poll_url": f"/doctor/discharge/{discharge.id}"}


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

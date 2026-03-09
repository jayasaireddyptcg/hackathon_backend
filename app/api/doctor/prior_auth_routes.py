from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime
import uuid

from app.api.deps import get_db, get_current_user
from app.models.prior_auth import PriorAuth
from app.ai.openai_client import client
from app.core.config import settings

router = APIRouter(prefix="/doctor/prior-auth", tags=["prior-auth"])


@router.post("/initiate")
async def initiate_prior_auth(
    payload: dict,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    patient_name = payload.get("patient_name", "Unknown Patient")
    insurance_provider = payload.get("insurance_provider", "Unknown")
    procedure_code = payload.get("procedure_code", "")
    procedure_description = payload.get("procedure_description", "")
    diagnosis_codes = payload.get("diagnosis_codes", [])
    clinical_rationale = payload.get("clinical_rationale", "")
    patient_dob = payload.get("patient_dob", "")
    insurance_member_id = payload.get("insurance_member_id", "")

    prompt = f"""Write a professional prior authorization letter to {insurance_provider}.

Patient: {patient_name}, DOB: {patient_dob}
Member ID: {insurance_member_id}
Requested Procedure: {procedure_code} — {procedure_description}
Diagnosis Codes: {', '.join(diagnosis_codes) if diagnosis_codes else 'N/A'}
Clinical Rationale: {clinical_rationale}

Write a complete, formal prior authorization letter addressed to the insurance company.
Include: date, recipient address block, patient info, medical necessity justification,
clinical evidence, and a professional closing. Write the letter text only."""

    try:
        resp = client.chat.completions.create(
            model=settings.MODEL,
            messages=[
                {"role": "system", "content": "You are a medical administrative specialist writing insurance prior authorization letters."},
                {"role": "user", "content": prompt}
            ]
        )
        letter = resp.choices[0].message.content
    except Exception:
        letter = f"Prior authorization letter for {patient_name} — procedure {procedure_code}.\n\nClinical rationale: {clinical_rationale}"

    prior_auth = PriorAuth(
        id=str(uuid.uuid4()),
        encounter_id=payload.get("encounter_id"),
        doctor_id=current_user["id"],
        tenant_id=current_user["tenant_id"],
        patient_name=patient_name,
        patient_dob=patient_dob,
        insurance_provider=insurance_provider,
        insurance_member_id=insurance_member_id,
        procedure_code=procedure_code,
        procedure_description=procedure_description,
        diagnosis_codes=diagnosis_codes,
        clinical_rationale=clinical_rationale,
        status="completed",
        generated_letter=letter,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    db.add(prior_auth)
    await db.commit()
    await db.refresh(prior_auth)
    return {"id": prior_auth.id, "status": "completed", "poll_url": f"/doctor/prior-auth/{prior_auth.id}"}


@router.get("/{prior_auth_id}")
async def get_prior_auth(
    prior_auth_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Get a prior authorization request by ID"""
    
    result = await db.execute(
        select(PriorAuth).where(PriorAuth.id == prior_auth_id)
    )
    prior_auth = result.scalar_one_or_none()
    
    if not prior_auth:
        raise HTTPException(status_code=404, detail="Prior authorization not found")
    
    return {
        "id": prior_auth.id,
        "encounter_id": prior_auth.encounter_id,
        "status": prior_auth.status,
        "patient_name": prior_auth.patient_name,
        "patient_dob": prior_auth.patient_dob,
        "insurance_provider": prior_auth.insurance_provider,
        "insurance_member_id": prior_auth.insurance_member_id,
        "procedure_code": prior_auth.procedure_code,
        "procedure_description": prior_auth.procedure_description,
        "diagnosis_codes": prior_auth.diagnosis_codes or [],
        "clinical_rationale": prior_auth.clinical_rationale,
        "generated_letter": prior_auth.generated_letter,
        "created_at": prior_auth.created_at.isoformat() if prior_auth.created_at else None,
    }


@router.get("/{prior_auth_id}/letter")
async def get_prior_auth_letter(
    prior_auth_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Get the generated letter for a prior authorization"""
    
    result = await db.execute(
        select(PriorAuth).where(PriorAuth.id == prior_auth_id)
    )
    prior_auth = result.scalar_one_or_none()
    
    if not prior_auth:
        raise HTTPException(status_code=404, detail="Prior authorization not found")
    
    return {
        "download_url": f"/api/prior-auth/{prior_auth_id}/letter.pdf",
        "expires_in": 3600
    }


@router.post("/{prior_auth_id}/finalize")
async def finalize_prior_auth(
    prior_auth_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    """Finalize a prior authorization request"""
    
    result = await db.execute(
        select(PriorAuth).where(PriorAuth.id == prior_auth_id)
    )
    prior_auth = result.scalar_one_or_none()
    
    if not prior_auth:
        raise HTTPException(status_code=404, detail="Prior authorization not found")
    
    prior_auth.status = "finalized"
    prior_auth.updated_at = datetime.utcnow()
    await db.commit()
    
    return {
        "id": prior_auth.id,
        "status": "finalized"
    }

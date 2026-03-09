from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.schemas.note_schema import NoteCreate, NoteResponse
from app.services.note_service import NoteService


router = APIRouter(prefix="/doctor/notes", tags=["notes"])

service = NoteService()


@router.get("/")
async def list_notes(
    status: str | None = None,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    from sqlalchemy import select
    from app.models.note import Note

    query = select(Note).where(Note.doctor_id == current_user["id"])
    if status:
        query = query.where(Note.status == status)
    query = query.order_by(Note.created_at.desc())

    result = await db.execute(query)
    notes = result.scalars().all()

    return {
        "data": [
            {
                "id": n.id,
                "encounter_id": n.encounter_id,
                "status": n.status,
                "input_type": n.input_type,
                "soap_subjective": n.soap_subjective,
                "soap_objective": n.soap_objective,
                "soap_assessment": n.soap_assessment,
                "soap_plan": n.soap_plan,
                "created_at": n.created_at.isoformat() if n.created_at else None,
            }
            for n in notes
        ],
        "total": len(notes),
        "page": 1,
        "limit": 100,
    }


@router.post("/", response_model=NoteResponse)
async def create_note(
    payload: NoteCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):

    note = await service.create_note(
        db,
        payload,
        doctor_id=current_user["id"],
        tenant_id=current_user["tenant_id"]
    )

    return note


@router.get("/{note_id}", response_model=NoteResponse)
async def get_note(
    note_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):

    note = await service.get_note(db, note_id)

    if not note:
        raise HTTPException(status_code=404)

    return note

@router.patch("/{note_id}/approve")
async def approve_note(
    note_id: str,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):

    note = await service.get_note(db, note_id)

    if not note:
        raise HTTPException(status_code=404)

    note.status = "approved"

    await db.commit()

    return {"status": "approved"}
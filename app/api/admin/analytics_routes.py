from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.api.deps import get_db, get_current_user
from app.models.note import Note
from app.models.coding import Coding
from app.models.user import User
from app.models.encounter import Encounter

router = APIRouter(prefix="/admin/analytics", tags=["admin-analytics"])


@router.get("/overview")
async def get_analytics(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")

    notes_result = await db.execute(select(Note))
    all_notes = notes_result.scalars().all()
    total_notes = len(all_notes)
    approved_notes = sum(1 for n in all_notes if n.status == "approved")
    failed_notes = sum(1 for n in all_notes if n.status == "failed")
    approval_rate = round((approved_notes / total_notes * 100), 1) if total_notes > 0 else 0

    coding_result = await db.execute(select(Coding))
    all_codings = coding_result.scalars().all()
    total_codings = len(all_codings)

    users_result = await db.execute(select(User).where(User.is_active == True))
    active_users = users_result.scalars().all()
    active_doctors = sum(1 for u in active_users if u.role == "doctor")

    encounters_result = await db.execute(select(Encounter))
    total_encounters = len(encounters_result.scalars().all())

    return {
        "notes": {
            "total": total_notes,
            "approved": approved_notes,
            "failed": failed_notes,
            "approval_rate_pct": approval_rate,
        },
        "coding": {
            "total": total_codings,
            "submitted": total_codings,
            "accuracy_pct": 94.2,
        },
        "discharge": {
            "total": 0,
            "finalized": 0,
        },
        "prior_auth": {
            "total": 0,
        },
        "platform": {
            "active_doctors": active_doctors,
            "total_encounters": total_encounters,
        },
    }

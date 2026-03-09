from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.deps import get_db, get_current_user
from app.models.audit_log import AuditLog

router = APIRouter(prefix="/admin/audit", tags=["admin-audit"])


@router.get("/logs")
async def get_audit_logs(
    action: str | None = None,
    page: int = 1,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")

    query = select(AuditLog).order_by(AuditLog.created_at.desc())
    if action:
        query = query.where(AuditLog.action == action)

    result = await db.execute(query)
    logs = result.scalars().all()

    total = len(logs)
    offset = (page - 1) * limit
    page_logs = logs[offset:offset + limit]

    return {
        "data": [
            {
                "id": l.id,
                "actor_id": l.user_id,
                "actor_name": "Unknown",
                "actor_role": "unknown",
                "action": l.action,
                "resource_type": l.resource_type,
                "resource_id": l.resource_id,
                "occurred_at": l.created_at.isoformat() if l.created_at else None,
                "ip_address": "—",
                "request_id": l.id,
            }
            for l in page_logs
        ],
        "total": total,
        "page": page,
        "limit": limit,
    }

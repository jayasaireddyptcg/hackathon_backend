from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt

from app.core.config import settings
from app.infrastructure.database.session import AsyncSessionLocal

security = HTTPBearer()


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):

    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALGORITHM]
        )

        return {
            "id": payload.get("sub"),
            "tenant_id": payload.get("tenant_id"),
            "role": payload.get("role")
        }

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication credentials"
        )
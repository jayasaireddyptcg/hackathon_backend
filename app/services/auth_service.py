import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.user_repo import UserRepository
from app.models.user import User
from app.core.security import verify_password, create_access_token, hash_password


class AuthService:

    def __init__(self):
        self.user_repo = UserRepository()

    async def login(
        self,
        db: AsyncSession,
        email: str,
        password: str
    ):

        user = await self.user_repo.get_by_email(db, email)

        if not user:
            return None

        if not verify_password(password, user.password_hash):
            return None

        token = create_access_token(
            {
                "sub": user.id,
                "tenant_id": user.tenant_id,
                "role": user.role
            }
        )

        return {
            "token": token,
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "role": user.role,
                "tenant_id": user.tenant_id
            }
        }

    async def register(
        self,
        db: AsyncSession,
        email: str,
        password: str,
        first_name: str,
        last_name: str,
        role: str
    ):

        existing = await self.user_repo.get_by_email(db, email)

        if existing:
            return None

        user = User(
            id=str(uuid.uuid4()),
            tenant_id="default-clinic",
            email=email,
            password_hash=hash_password(password),
            first_name=first_name,
            last_name=last_name,
            role=role,
        )

        return await self.user_repo.create_user(db, user)
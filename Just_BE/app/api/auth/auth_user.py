from fastapi import APIRouter,Depends,HTTPException

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select


from app.db.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate
from app.api.auth.security import hash_password
from fastapi import HTTPException
import traceback

router=APIRouter()

@router.post("/register")
async def register(
    payload: UserCreate,
    db:AsyncSession=Depends(get_db),):

    try:
        result = await db.execute(
            select(User).where(User.username == payload.username)
        )

        existing_user = result.scalar_one_or_none()

        if existing_user:
            raise HTTPException(status_code=400, detail="Username already exists")

        user = User(
            username=payload.username,
            email=payload.email,
            password_hash=hash_password(payload.password)
        )

        db.add(user)
        await db.commit()
        await db.refresh(user)

        return {"message": "User Registered Successfully"}

    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


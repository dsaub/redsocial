from fastapi import APIRouter, HTTPException, Depends
from ..auth.dependencies import get_current_user
from ..pmodels import LoginSchema, TokenSchema, StatusModel, ChangePasswordSchema
from ..models import User
from ..database import engine
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..settings import SECRET_KEY
import jwt
router = APIRouter(
    prefix="/api/login",
    tags=["Autenticación"]
)

@router.post("/")
async def login(data: LoginSchema) -> TokenSchema:
    async with AsyncSession(engine) as session:
        query = select(User).where(User.username == data.username).limit(1)
        results = await session.execute(query)
        user = results.scalar_one_or_none()
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="User/Password Incorrect")
    if user.verify_password(data.password):
        encoded_jwt = jwt.encode({"username": user.username, "pwd_v": user.password_version}, SECRET_KEY, algorithm="HS256")
        return TokenSchema(
            access_token=encoded_jwt
        )
    else:
        raise HTTPException(status_code=401, detail="User/Password Incorrect")

@router.post("/set-password",
             description = "Establece otra contraseña (requiere la anterior)",
             summary = "Cambia la contraseña")
async def set_password(data: ChangePasswordSchema, user: User = Depends(get_current_user)) -> StatusModel:
    async with AsyncSession(engine) as session:
        result = await session.execute(select(User).where(User.id == user.id).with_for_update())
        db_user = result.scalar_one()
        if not db_user.verify_password(data.old_password):
            raise HTTPException(status_code=401, detail="Invalid Password")
        db_user.set_password(data.new_password)
        await session.commit()
    return StatusModel()

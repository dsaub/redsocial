from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from ..pmodels import SetAvatarSchema, pUser, pUserWithPassword
from ..models import Image, User
from ..database import engine
from ..auth.dependencies import get_current_user

router = APIRouter(
    prefix="/api/users",
    tags=["Usuarios"],
    responses = {
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Token invalido o ausente",
            "content": {
                "application/json": {
                    "example": {"detail": "Not authenticated"}
                }
            }
        }
    }
)

@router.get("/", description="Obtener una lista con todos los usuarios", summary="Obtener una lista con todos los usuarios")
async def get_users(user: User = Depends(get_current_user)) -> list[pUser]:
    async with AsyncSession(engine) as session:
        statement = select(User).options(selectinload(User.avatar))
        results = await session.execute(statement)
        return [pUser.model_validate(user) for user in results.scalars().all()]
    
@router.get("/me")
async def me(user: User = Depends(get_current_user)) -> pUser:
    return pUser.model_validate(user)

@router.get("/by-id/{user_id}",
            description="Obtener un usuario en especifico en base a su ID",
            summary = "Obtiene un usuario")
async def get_user(user_id: int, user: User = Depends(get_current_user)) -> pUser:
    async with AsyncSession(engine) as session:
        usuario: User = await session.get(User, user_id, options=[selectinload(User.avatar)])
        if not usuario:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        return pUser.model_validate(usuario)

@router.get("/by-user/{username}",
            description="Obtener un usuario especifico en base a su username",
            summary="Obtener un usuario")
async def get_user_username(username: str):
    async with AsyncSession(engine) as session:
        query = select(User).where(User.username == username).limit(1)
        result = await session.execute(query)
        usuario: User | None = result.scalar_one_or_none()
    if usuario is None:
       raise HTTPException(status=status.HTTP_404_NOT_FOUND, detail="User not found")
    return pUser.model_validate(usuario)

@router.post("/")
async def register(data: pUserWithPassword) -> pUser:
    user = User(
        username = data.username,
        email = data.email,
        full_name = data.full_name,
        bio = data.bio,
        created_at = data.created_at,
        is_active = False
    )

    user.set_password(data.password)


    async with AsyncSession(engine) as session:
        query = select(User).where(User.username == data.username)
        result = await session.execute(query)
        if len(result.scalars().all()) > 0:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Account already exists")

        session.add(user)
        await session.commit()
        await session.refresh(user)
    return pUser.model_validate(user)

@router.post("/set-avatar")
async def set_avatar(data: SetAvatarSchema, user: User = Depends(get_current_user)) -> pUser:
    async with AsyncSession(engine) as session:
        user = await session.get(User, data.user_id, options=[selectinload(User.avatar)])
        image = await session.get(Image, data.image_id)
    
        user.avatar = image
        session.add(user)
        await session.commit()
        await session.refresh(user)
    return pUser.model_validate(user)
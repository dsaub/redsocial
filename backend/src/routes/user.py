import hashlib
import hmac

from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy import select, func, delete
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from ..pmodels import ClaimAdminSchema, RegisterSchema, SetAvatarSchema, pUserMe, pUserPublic
from ..models import Image, SiteSetting, User
from ..database import engine
from ..auth.dependencies import get_current_user

ADMIN_CLAIM_KEY = "admin_claim_code_hash"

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
async def get_users(user: User = Depends(get_current_user)) -> list[pUserPublic]:
    async with AsyncSession(engine) as session:
        statement = select(User).options(selectinload(User.avatar))
        results = await session.execute(statement)
        return [pUserPublic.model_validate(user) for user in results.scalars().all()]
    
@router.get("/me")
async def me(user: User = Depends(get_current_user)) -> pUserMe:
    return pUserMe.model_validate(user)

@router.get("/by-id/{user_id}",
            description="Obtener un usuario en especifico en base a su ID",
            summary = "Obtiene un usuario")
async def get_user(user_id: int, user: User = Depends(get_current_user)) -> pUserPublic:
    async with AsyncSession(engine) as session:
        usuario: User = await session.get(User, user_id, options=[selectinload(User.avatar)])
        if not usuario:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
        return pUserPublic.model_validate(usuario)

@router.get("/by-user/{username}",
            description="Obtener un usuario especifico en base a su username",
            summary="Obtener un usuario")
async def get_user_username(username: str) -> pUserPublic:
    async with AsyncSession(engine) as session:
        query = select(User).options(selectinload(User.avatar)).where(User.username == username).limit(1)
        result = await session.execute(query)
        usuario: User | None = result.scalar_one_or_none()
        if usuario is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        return pUserPublic.model_validate(usuario)

@router.post("/", status_code=status.HTTP_201_CREATED)
async def register(data: RegisterSchema) -> pUserMe:
    user = User(
        username = data.username,
        email = data.email,
        full_name = data.full_name,
        bio = data.bio,
        is_active = True,
        is_staff = False,
        is_superuser = False,
    )
    user.set_password(data.password)

    async with AsyncSession(engine) as session:
        result = await session.execute(select(User.id).where(User.username == data.username).limit(1))
        if result.first() is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already exists")
        result = await session.execute(select(User.id).where(func.lower(User.email) == data.email.lower()).limit(1))
        if result.first() is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already exists")

        session.add(user)
        try:
            await session.flush()
            user_id = user.id
            await session.commit()
        except IntegrityError as exc:
            await session.rollback()
            # Condición de carrera: otra petición creó el mismo username/email
            constraint = str(exc.orig).lower()
            detail = "Email already exists" if "email" in constraint else "Username already exists"
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)
        result = await session.execute(
            select(User).options(selectinload(User.avatar)).where(User.id == user_id).execution_options(populate_existing=True)
        )
        return pUserMe.model_validate(result.scalar_one())

@router.post("/me/claim-admin",
             description="Canjea el código de administrador impreso en el primer arranque",
             summary="Obtener permisos de administrador")
async def claim_admin(data: ClaimAdminSchema, current: User = Depends(get_current_user)) -> pUserMe:
    invalid = HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid admin code")
    async with AsyncSession(engine) as session:
        setting = await session.get(SiteSetting, ADMIN_CLAIM_KEY, with_for_update=True)
        if setting is None:
            raise invalid
        given = hashlib.sha256(data.code.strip().encode("utf-8")).hexdigest()
        if not hmac.compare_digest(given, setting.value):
            raise invalid
        user = await session.get(User, current.id, options=[selectinload(User.avatar)])
        user.is_superuser = True
        user.is_staff = True
        await session.execute(delete(SiteSetting).where(SiteSetting.key == ADMIN_CLAIM_KEY))
        await session.commit()
        await session.refresh(user)
        await session.refresh(user, attribute_names=["avatar"])
        return pUserMe.model_validate(user)

@router.post("/set-avatar")
async def set_avatar(data: SetAvatarSchema, user: User = Depends(get_current_user)) -> pUserMe:
    if data.user_id is not None and data.user_id != user.id:
        raise HTTPException(status_code=403, detail="Cannot change another user's avatar")
    async with AsyncSession(engine) as session:
        current = await session.get(User, user.id, options=[selectinload(User.avatar)])
        image = await session.get(Image, data.image_id)
        if image is None:
            raise HTTPException(status_code=404, detail="Image not found")
        if image.uploader_id != user.id:
            raise HTTPException(status_code=403, detail="Image belongs to another user")
        current.avatar = image
        await session.commit()
        await session.refresh(current)
        await session.refresh(current, attribute_names=["avatar"])
        return pUserMe.model_validate(current)

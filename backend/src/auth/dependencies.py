from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from ..database import engine
from ..models import User
import jwt
from ..settings import SECRET_KEY
security = HTTPBearer()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        username = payload["username"]
        pwd_v = payload["pwd_v"]
    except (jwt.PyJWTError, KeyError):
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = "Credenciales invalidas"
        )
    async with AsyncSession(engine) as session:
        query = select(User).options(selectinload(User.avatar)).where(User.username == username).limit(1)
        result = await session.execute(query)
        user: User = result.scalar_one_or_none()
        if user is None or not user.is_active:
            raise HTTPException(
                status_code = status.HTTP_401_UNAUTHORIZED,
                detail="Credenciales invalidas"
            )
        if user.password_version != pwd_v:
            raise HTTPException(
                status_code = status.HTTP_401_UNAUTHORIZED,
                detail = "Credenciales invalidas"
            )
    return user

def get_staff_user(user: User = Depends(get_current_user)) -> User:
    if not user.is_staff:
        raise HTTPException(
            status_code = status.HTTP_403_FORBIDDEN,
            detail = "This user needs to be an Staff to access this resource"
        )
    return user

import base64
import filetype
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from ..models import User, Image
from ..pmodels import ImageBase64Schema
from ..auth.dependencies import get_current_user

from ..clients import r2_client
from .. import settings
from ..database import engine
router = APIRouter(
    prefix="/api/images",
    tags=["Imagenes"],
    responses={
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

@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_image(payload: ImageBase64Schema, user: User = Depends(get_current_user)):
    if r2_client is None:
        raise HTTPException(
            status_code = status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unavailable due to r2 config not complete"
        )
    try:
        string_puro = payload.base64_string
        if "," in string_puro:
            string_puro = string_puro.split(",")[1]
        
        image_bytes = base64.b64decode(string_puro)
        kind = filetype.guess(image_bytes)

        if kind is None or not kind.mime.startswith("image/"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El contenido enviado no corresponde a una imagén valida."
            )
        extension = kind.extension
        nombre_archivo = f"{settings.UPLOAD_DIR}/{uuid.uuid4()}.{extension}"  
        r2_client.put_object(
            Bucket=settings.BUCKET_NAME,
            Key=nombre_archivo,
            Body=image_bytes,
            ContentType=kind.mime
        )
        async with AsyncSession(engine) as session:
            nueva_imagen = Image(image_path=nombre_archivo, uploader=user)
            session.add(nueva_imagen)
            await session.commit()
            await session.refresh(nueva_imagen)

            return {
                "status": "ok",
                "image_id": nueva_imagen.id,
                "url": f"{settings.CUSTOM_MEDIA_URL}/{nueva_imagen.image_path}"
            }

    except HTTPException as he:
        raise he
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error al procesar la imagén"
        )
@router.get("get/{image_id}")
async def get_image(image_id: int):
    async with AsyncSession(engine) as session:
        imagen: Image = await session.get(Image, image_id)
        return {
            "id": imagen.id,
            "url": f"{settings.CUSTOM_MEDIA_URL}/{imagen.image_path}"
        }
        

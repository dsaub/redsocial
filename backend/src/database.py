from sqlalchemy.ext.asyncio import create_async_engine
from . import settings

if not settings.DATABASE_URL:
    raise RuntimeError("La variable de entorno DATABASE_URL no esta configurada")

engine = create_async_engine(settings.DATABASE_URL, echo=False)
"""Genera el código de administrador del primer arranque.

Uso: ``uv run python -m src.bootstrap`` (lo llama entrypoint.sh tras las migraciones).
Si no existe ningún superusuario, crea un código de un solo uso, guarda solo su
hash SHA-256 en ``site_setting`` y lo imprime por stdout.
"""
import asyncio
import hashlib
import secrets

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from .database import engine
from .models import SiteSetting, User

ADMIN_CLAIM_KEY = "admin_claim_code_hash"


def _new_code() -> str:
    raw = secrets.token_hex(8).upper()
    return "-".join(raw[i:i + 4] for i in range(0, 16, 4))


async def main() -> None:
    async with AsyncSession(engine) as session:
        superusers = await session.scalar(
            select(func.count()).select_from(User).where(User.is_superuser.is_(True))
        )
        if superusers:
            await session.execute(delete(SiteSetting).where(SiteSetting.key == ADMIN_CLAIM_KEY))
            await session.commit()
            print("[bootstrap] Ya existe un superusuario: no hay código de administrador pendiente.", flush=True)
            return

        code = _new_code()
        digest = hashlib.sha256(code.encode("utf-8")).hexdigest()
        await session.execute(delete(SiteSetting).where(SiteSetting.key == ADMIN_CLAIM_KEY))
        session.add(SiteSetting(key=ADMIN_CLAIM_KEY, value=digest))
        await session.commit()

    bar = "=" * 64
    print(bar, flush=True)
    print("  CÓDIGO DE ADMINISTRADOR (un solo uso)", flush=True)
    print(f"  {code}", flush=True)
    print("  Introdúcelo en Perfil → Configuración para obtener", flush=True)
    print("  permisos de administrador.", flush=True)
    print(bar, flush=True)


async def run() -> None:
    try:
        await main()
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(run())

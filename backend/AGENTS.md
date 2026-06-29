# AGENTS.md

## Comandos

```bash
# Servidor de desarrollo (recarga automática)
DEBUG=True uv run python main.py

# Producción (gunicorn + uvicorn workers)
uv run python main.py

# Alembic — migraciones
uv run alembic revision --autogenerate -m "descripción"
uv run alembic upgrade head
uv run alembic downgrade -1
uv run alembic current
uv run alembic history

# Formateo / lint (si están configurados)
uv run ruff check src/
uv run ruff format src/
```

## Variables de entorno

| Variable | Descripción |
|---|---|
| `DB_URL` | URL de conexión a BD (postgresql+asyncpg://...) |
| `DEBUG` | `True` para recarga automática |
| `SECRET_KEY` | Clave para firmar JWT |

Para desarrollo local: definir en `.env` (cargado vía `python-dotenv`).  
En Docker: pasar directamente como variables de entorno (`-e DB_URL=...`).

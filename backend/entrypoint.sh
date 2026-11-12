#!/bin/bash

uv run alembic upgrade head

# Una sola vez por arranque (no por worker): genera el código de administrador
uv run python -m src.bootstrap

uv run python main.py

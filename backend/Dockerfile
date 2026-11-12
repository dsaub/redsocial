FROM python:3.14-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
ENV UV_NO_DEV=1

# psycopg2 no publica wheels para Linux: hace falta compilarlo
RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc libc6-dev libpq-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY pyproject.toml uv.lock /app/

RUN uv sync --locked

COPY alembic.ini entrypoint.sh main.py /app/
COPY src /app/src
COPY migrations /app/migrations

RUN chmod +x /app/entrypoint.sh

CMD ["/app/entrypoint.sh"]

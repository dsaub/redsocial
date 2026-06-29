FROM python:3.14-slim
COPY --from=ghcr.io/astral-sh/uv:alpine /uv /uvx /bin/
ENV UV_NO_DEV=1
RUN mkdir -pv /app

WORKDIR /app

COPY pyproject.toml uv.lock /app/

RUN uv sync --locked

COPY src alembic.ini entrypoint.sh main.py migrations /app/

RUN chmod +x /app/entrypoint.sh

CMD ["/app/entrypoint.sh"]
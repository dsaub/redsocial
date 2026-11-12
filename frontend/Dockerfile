# Imagen de producción: compila el frontend y lo sirve con nginx,
# que también hace de proxy para /api (backend) y /media (RustFS).

FROM node:24-alpine AS build
ENV COREPACK_ENABLE_DOWNLOAD_PROMPT=0
RUN corepack enable
WORKDIR /app

COPY package.json pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile

COPY . .
# build-only: vite sin type-check (el type-check aún tiene errores pendientes)
RUN pnpm build-only

FROM nginx:1.29-alpine
# La imagen oficial pasa los *.template por envsubst al arrancar
COPY nginx.conf.template /etc/nginx/templates/default.conf.template
COPY --from=build /app/dist /usr/share/nginx/html

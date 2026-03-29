FROM node:20-alpine AS build

WORKDIR /app

RUN corepack enable

COPY web/package.json web/pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile

COPY web/ ./

ARG VITE_MONOLITH_URL=/
ARG VITE_SANITY_PROJECT_ID=
ARG VITE_SANITY_DATASET=production
ARG VITE_SANITY_API_VERSION=2024-01-01
ARG VITE_SANITY_TOKEN=

ENV VITE_MONOLITH_URL=${VITE_MONOLITH_URL}
ENV VITE_SANITY_PROJECT_ID=${VITE_SANITY_PROJECT_ID}
ENV VITE_SANITY_DATASET=${VITE_SANITY_DATASET}
ENV VITE_SANITY_API_VERSION=${VITE_SANITY_API_VERSION}
ENV VITE_SANITY_TOKEN=${VITE_SANITY_TOKEN}

RUN pnpm build

FROM nginx:1.27-alpine

COPY docker/local/nginx-web.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]


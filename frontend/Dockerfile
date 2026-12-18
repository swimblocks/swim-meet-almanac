# The website's image: Next.js's standalone server. Built from the repository's root, since
# the site uses the API's TypeScript client in api/typescript:
#
#   docker build -f frontend/Dockerfile -t almanac-frontend .
#
# Published by .github/workflows/release.yml.

FROM node:24-slim AS build
WORKDIR /app
COPY api/typescript ./api/typescript
COPY frontend/package.json frontend/package-lock.json frontend/.npmrc ./frontend/
RUN npm ci --prefix frontend --no-audit --no-fund
COPY frontend ./frontend
ENV NEXT_TELEMETRY_DISABLED=1
RUN npm run --prefix frontend build


FROM gcr.io/distroless/nodejs24-debian12:nonroot
WORKDIR /app
COPY --from=build /app/frontend/.next/standalone ./
COPY --from=build /app/frontend/.next/static ./.next/static

ARG REVISION=unknown
ENV NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1 \
    HOSTNAME=0.0.0.0 \
    PORT=8080 \
    ALMANAC_FRONTEND_REVISION=$REVISION
EXPOSE 8080
CMD ["server.js"]

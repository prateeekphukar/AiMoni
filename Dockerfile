# The AiMoni website, served by nginx as a non-root user on port 8080.
#   docker run -d -p 8080:8080 ghcr.io/prateeekphukar/aimoni
# Then open http://localhost:8080 and sign in. Only the public website files are inside.

FROM --platform=$BUILDPLATFORM alpine:3.25 AS build
WORKDIR /src
COPY index.html confirmed.html download.html privacy.html terms.html contact.html help.html press.html site.js 404.html robots.txt sitemap.xml manifest.json sw.js ./
COPY icons ./icons
COPY blog ./blog
COPY status ./status
COPY .well-known ./.well-known
COPY docs/screens.png docs/social-preview.png ./docs/
COPY scripts/build-site.sh ./scripts/
RUN sh scripts/build-site.sh && rm dist/_headers

FROM nginxinc/nginx-unprivileged:1.31-alpine
LABEL org.opencontainers.image.title="AiMoni" \
      org.opencontainers.image.description="See your Claude 5-hour and weekly limits live: the dashboard website, ready to self-host." \
      org.opencontainers.image.source="https://github.com/prateeekphukar/AiMoni" \
      org.opencontainers.image.url="https://aimoni.dpdns.org/" \
      org.opencontainers.image.licenses="MIT"
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY docker/security-headers.inc /etc/nginx/conf.d/security-headers.inc
COPY --from=build /src/dist /usr/share/nginx/html
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s CMD wget -qO- http://127.0.0.1:8080/healthz >/dev/null || exit 1

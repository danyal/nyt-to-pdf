# Deployment uses the previously verified installed Codex image, pinned by ID.
# This context must be worker/; authentication and project data are never copied.
ARG CODEX_BASE=codex-worker-base:verified
FROM ${CODEX_BASE}
ARG WORKER_REVISION=unknown
LABEL org.opencontainers.image.source="https://github.com/danyal/nyt-to-pdf" \
      org.opencontainers.image.revision="${WORKER_REVISION}" \
      org.opencontainers.image.description="Persistent project-scoped Codex worker"
USER root
COPY shared_runner.mjs /opt/codex-worker/shared_runner.mjs
USER node
ENV WORKER_ROOT=/data
ENTRYPOINT ["node", "/opt/codex-worker/shared_runner.mjs"]
CMD []
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 CMD ["node", "/opt/codex-worker/shared_runner.mjs", "health"]

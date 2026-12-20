FROM python:3.14-slim-trixie AS runner
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /uvx /bin/

ENV UV_NO_DEV=1
ENV UV_PROJECT_ENVIRONMENT=/app/.venv

COPY workers/validator/ /app/workers/validator/
COPY common/argus/ /app/common/argus/
COPY common/argus_schemas/ /app/common/argus_schemas/
COPY common/jira/ /app/common/jira/
COPY common/jive_logging/ /app/common/jive_logging/
COPY common/jive_i18n/ /app/common/jive_i18n/
COPY common/worker_base/ /app/common/worker_base/

WORKDIR /app

RUN uv sync --locked --directory workers/validator

ENV PATH="/app/.venv/bin:$PATH"

RUN mkdir -p /app/logs 

# Run as a non-root user
RUN useradd --create-home --no-log-init jive
RUN chown -R jive:jive /app/logs 
USER jive

CMD ["python", "-m", "validator.main"]


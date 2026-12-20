ARG PYTHON_IMAGE=python:3.10-slim-bookworm


FROM ${PYTHON_IMAGE} AS build

COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /uvx /bin/

WORKDIR /app

COPY README.md LICENSE.md pyproject.toml uv.lock .
COPY aioheleket/ ./aioheleket/
COPY tests/ ./tests/

ENV UV_PROJECT_ENVIRONMENT=/opt/.venv \
    UV_COMPILE_BYTECODE=1 \
    UV_PYTHON_DOWNLOADS=0

RUN uv sync --locked --no-cache --group dev


# ----------------------------------------------------------------------------

FROM ${PYTHON_IMAGE} AS dev

WORKDIR /app

COPY --from=build /bin/uv /bin/uvx /bin/

COPY --from=build /opt/.venv /opt/.venv

COPY --from=build /app /app

ENV VIRTUAL_ENV=/opt/venv \
    UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH="/opt/venv/bin:$PATH"

CMD ["python", "--version"]

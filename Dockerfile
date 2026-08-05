ARG REPOSITORY_URL
FROM ${REPOSITORY_URL:+$REPOSITORY_URL/base/}python:3.12.11-slim AS python-base

ENV PIP_NO_CACHE_DIR=off \
    PYTHONUNBUFFERED=1 \
    LC_ALL=C \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    PIP_DEFAULT_TIMEOUT=100 \
    POETRY_PATH=/opt/poetry \
    VENV_PATH=/app/.venv \
    PYTHONPATH="$PYTHONPATH:/app"
ENV PATH="$POETRY_PATH/bin:$VENV_PATH/bin:$PATH"

FROM python-base AS poetry
RUN apt-get update \
    && apt-get install --no-install-recommends -y \
    curl \
    # deps for building python deps
    build-essential \
    # cleanup
    && rm -rf /var/lib/apt/lists/* \
    && pip install pip==21.2.4 \
    && curl -sSL https://install.python-poetry.org | POETRY_HOME=$POETRY_PATH python3 - \
    && poetry --version \
    && poetry config virtualenvs.in-project true

FROM poetry AS build
WORKDIR /app
COPY pyproject.toml poetry.lock* ./

RUN poetry install --no-interaction --no-ansi --no-root --only main

FROM build AS develop
RUN poetry install --no-interaction --no-ansi --no-root
COPY . ./

FROM python-base AS runtime
WORKDIR /app

COPY --from=build $VENV_PATH $VENV_PATH
COPY . ./

FROM python:3.11-slim

WORKDIR /app

RUN pip install poetry

COPY pyproject.toml poetry.lock ./

RUN poetry config virtualenvs.create false && poetry install --no-interaction --no-ansi --no-root

COPY shared ./shared
COPY enricher ./enricher

CMD ["python", "-m", "enricher.app.scheduler"]

FROM python:3.12-slim-bookworm AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 VOCALIS_DATA=/data
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg gcc g++ && rm -rf /var/lib/apt/lists/*
COPY requirements.txt requirements-dev.txt ./
RUN --mount=type=secret,id=proxy_ca \
    if [ -f /run/secrets/proxy_ca ]; then export PIP_CERT=/run/secrets/proxy_ca; fi && \
    pip install --no-cache-dir -r requirements.txt
RUN useradd --system --uid 10001 vocalis && install -d -o vocalis -g vocalis -m 0700 /data
COPY --chown=vocalis:vocalis vocalis ./vocalis

FROM base AS test
RUN --mount=type=secret,id=proxy_ca \
    if [ -f /run/secrets/proxy_ca ]; then export PIP_CERT=/run/secrets/proxy_ca; fi && \
    pip install --no-cache-dir -r requirements-dev.txt
COPY --chown=vocalis:vocalis tests ./tests
USER vocalis
CMD ["python", "-m", "pytest", "-q", "-p", "no:cacheprovider"]

FROM base AS runtime
USER vocalis
CMD ["python", "-m", "uvicorn", "vocalis.api:app", "--host", "0.0.0.0", "--port", "8000"]

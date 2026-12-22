FROM python:3.13-slim AS builder
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends gcc libsqlite3-dev \
    && useradd --uid 10001 --no-create-home appuser
WORKDIR /build
COPY requirements.txt src/sdk/pyproject.toml ./
RUN pip wheel --no-cache-dir -c requirements.txt -w /wheels fastapi uvicorn regex bcrypt pyjwt email-validator \
    && pip install --no-index --find-links=/wheels --no-compile --no-cache-dir \
       -c requirements.txt fastapi uvicorn regex bcrypt pyjwt email-validator \
    && python -m pip uninstall -y pip

FROM python:3.13-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
ENV API_TOKEN=${API_TOKEN:-dev-token}
WORKDIR /app
RUN useradd --uid 10001 --no-create-home appuser && install -d -o appuser /app/data /app/logs
COPY --from=builder /usr/local/lib/python3.13/site-packages/ /usr/local/lib/python3.13/site-packages/
COPY --from=builder /usr/local/bin/uvicorn /usr/local/bin/uvicorn
COPY src/ ./src/
COPY data/demos/order_cancel.json ./data/demos/order_cancel.json
USER appuser
EXPOSE 8000
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]

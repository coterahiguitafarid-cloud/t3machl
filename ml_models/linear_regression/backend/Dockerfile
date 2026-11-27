# syntax=docker/dockerfile:1
# Tasador de viviendas - FastAPI + frontend estático
# Contexto de build: raíz del repositorio (machinelearning)
FROM python:3.11-slim

LABEL org.opencontainers.image.title="Tasador de viviendas"
LABEL org.opencontainers.image.description="API FastAPI de tasación de inmuebles por área (m²)"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONIOENCODING=utf-8 \
    LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Dependencias del sistema (mínimas)
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
    && rm -rf /var/lib/apt/lists/*

# Instalar dependencias primero (mejor cache)
COPY ml_models/linear_regression/backend/requirements.txt /app/requirements.txt
RUN python -m pip install --upgrade pip && \
    python -m pip install -r /app/requirements.txt

# Copiar código y frontend (rutas relativas a la raíz del repo)
COPY ml_models/linear_regression/backend /app/backend
COPY ml_models/linear_regression/frontend /app/frontend

WORKDIR /app/backend

# Puerto por defecto (Railway/Render inyectan PORT)
EXPOSE 8000

# Healthcheck básico
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request, os; urllib.request.urlopen('http://127.0.0.1:' + os.environ.get('PORT','8000') + '/api/health')" || exit 1

# Arranque: respeta la variable PORT del proveedor
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
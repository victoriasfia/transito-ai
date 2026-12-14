FROM docker.io/library/python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    OMP_NUM_THREADS=1 \
    MKL_NUM_THREADS=1 \
    OPENBLAS_NUM_THREADS=1 \
    APP_ENV=production \
    EMBEDDING_BACKEND=lsa \
    DATA_DIR=/app/data

WORKDIR /app/backend

# Em produção gratuita (Render Free 512MB RAM), utiliza requirements-prod.txt
# com LSA + FAISS (~140MB RAM, build 5x mais rápido e zero risco de Out of Memory)
COPY backend/requirements-prod.txt ./requirements-prod.txt
RUN pip install --upgrade pip && \
    pip install -r requirements-prod.txt

COPY backend/ ./
RUN mkdir -p /app/data/raw /app/data/indices

EXPOSE 8000

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]

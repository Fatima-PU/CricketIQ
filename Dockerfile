FROM python:3.12-slim-bookworm
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 DATA_DIR=/app/data/processed \
    FRONTEND_ORIGIN=http://127.0.0.1:5173,http://localhost:5173 \
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 HOME=/tmp
COPY requirements-api.lock ./
RUN python -m pip install --no-cache-dir --only-binary=:all: --require-hashes -r requirements-api.lock \
    && python -m pip check
COPY analysis/ ./analysis/
COPY backend/ ./backend/
COPY scripts/ ./scripts/
COPY docs/ ./docs/
COPY reports/ ./reports/
COPY knowledge/psl_v1.json knowledge/editions.json ./knowledge/
RUN mkdir -p data/processed/v1 knowledge/index && chown 10001:10001 knowledge/index
USER 10001:10001
RUN python -m scripts.check_retrieval --build && python -m scripts.check_retrieval --check \
    && python -c "from backend.main import app"
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=5s --start-period=30s --retries=3 \
    CMD ["python", "-c", "import http.client,json,sys; c=http.client.HTTPConnection('127.0.0.1',8000,timeout=3); c.request('GET','/health'); r=c.getresponse(); sys.exit(0 if r.status==200 and json.load(r).get('data_version')=='v1' else 1)"]
CMD ["python", "-m", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]

FROM python:3.12-slim
WORKDIR /app
COPY requirements-runtime.txt ./
RUN pip install --no-cache-dir -r requirements-runtime.txt && useradd --uid 10001 --create-home biopulso && mkdir /data && chown biopulso /data
COPY server/ ./server/
ENV PYTHONPATH=/app/server BIOPULSO_DATA_DIR=/data PYTHONUNBUFFERED=1
USER biopulso
EXPOSE 8000
CMD ["uvicorn", "biopulso.app:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]

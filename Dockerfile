FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libgles2 \
    libegl1 \
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender1 \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt /app/backend/requirements.txt

RUN pip install --no-cache-dir -r backend/requirements.txt

COPY backend/ /app/backend/
COPY model/ /app/model/

WORKDIR /app/backend

CMD ["sh", "-c", "gunicorn model_api:app --bind 0.0.0.0:${PORT:-10000}"]

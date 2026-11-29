# API image (FastAPI + retrieval + agent). vLLM, Qdrant and Redis use their official images.
# Build from the repo root:  docker build -f deploy/Dockerfile -t shopping-api .
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

# dependencies first: this layer stays cached until requirements.txt changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# code last (changes most often)
COPY services/ services/
COPY serving/ serving/

# catalog and ERP data are mounted at run time, not baked into the image
EXPOSE 8000
CMD ["uvicorn", "serving.rag_service.main:app", "--host", "0.0.0.0", "--port", "8000"]

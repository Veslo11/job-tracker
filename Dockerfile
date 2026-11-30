FROM python:3.12-slim

WORKDIR /app

ENV DATABASE_URL=sqlite:////data/jobs.db

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .



CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]


# même python qu'en local, épinglé par digest pour que l'image de base ne change plus
FROM docker.io/library/python:3.14.10-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# scripts, réponses, verdicts et dépôt du prof (original/ doit être initialisé avant le build)
COPY . .

CMD ["python", "tables.py"]

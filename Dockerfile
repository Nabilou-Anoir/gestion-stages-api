# ---- Image de base légère avec Python ----
FROM python:3.12-slim

# Bonnes pratiques Python dans un conteneur
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

WORKDIR /app

# 1) Installer les dépendances (couche mise en cache tant que requirements.txt ne change pas)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2) Copier le code de l'application
COPY app ./app

# 3) Exécuter l'application avec un utilisateur non-root (sécurité)
RUN useradd --create-home appuser && mkdir -p /app/data && chown -R appuser /app
USER appuser

# Port exposé (Render injecte la variable PORT au démarrage)
EXPOSE 8000

# 4) Lancer le serveur Uvicorn sur le port fourni par l'environnement
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]

"""Configuration de la base de données SQLite (via SQLAlchemy)."""
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Le chemin de la base peut être surchargé par une variable d'environnement
# (utile pour les tests ou pour monter un volume Docker).
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/stages.db")

if DATABASE_URL.startswith("sqlite:///"):
    db_path = DATABASE_URL.replace("sqlite:///", "", 1)
    db_dir = os.path.dirname(db_path)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)

# check_same_thread=False : nécessaire car FastAPI peut utiliser
# la connexion SQLite depuis plusieurs threads.
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    """Dépendance FastAPI : ouvre une session par requête puis la ferme."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

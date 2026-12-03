"""API REST de gestion des stages - point d'entrée FastAPI.

Documentation interactive :
  - Swagger UI : /docs
  - ReDoc      : /redoc
  - OpenAPI    : /openapi.json
"""
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy.orm import Session

from . import crud, schemas
from .database import Base, engine, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Création des tables au démarrage si elles n'existent pas encore.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="API Gestion des Stages",
    description=(
        "Mini-projet Cloud Computing & Microservices.\n\n"
        "API REST permettant de gérer les stages des étudiants d'une école d'ingénieurs "
        "avec FastAPI et SQLite. L'API est conteneurisée avec Docker pour un déploiement sur Render."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

NOT_FOUND = {404: {"model": schemas.Message, "description": "Stage introuvable"}}


def stage_ou_404(stage_id: int, db: Session):
    stage = crud.obtenir_stage(db, stage_id)
    if stage is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Stage avec l'id {stage_id} introuvable",
        )
    return stage


@app.get("/", tags=["Accueil"])
def accueil():
    return {
        "message": "Bienvenue sur l'API de gestion des stages",
        "documentation": "/docs",
        "endpoints": "/stages",
    }


@app.get("/health", tags=["Accueil"])
def health():
    """Endpoint de supervision (utilisé par Render pour vérifier que le service est en vie)."""
    return {"status": "ok"}


@app.get("/stages", response_model=list[schemas.StageOut], tags=["Stages"])
def lister_stages(
    entreprise: str | None = Query(None, description="Filtrer par entreprise (recherche partielle)"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    """Retourne la liste des stages."""
    return crud.lister_stages(db, entreprise=entreprise, skip=skip, limit=limit)


@app.get("/stages/{stage_id}", response_model=schemas.StageOut, responses=NOT_FOUND, tags=["Stages"])
def obtenir_stage(stage_id: int, db: Session = Depends(get_db)):
    """Retourne un stage à partir de son identifiant."""
    return stage_ou_404(stage_id, db)


@app.post(
    "/stages",
    response_model=schemas.StageOut,
    status_code=status.HTTP_201_CREATED,
    tags=["Stages"],
)
def creer_stage(stage: schemas.StageCreate, db: Session = Depends(get_db)):
    """Crée un nouveau stage."""
    return crud.creer_stage(db, stage)


@app.put("/stages/{stage_id}", response_model=schemas.StageOut, responses=NOT_FOUND, tags=["Stages"])
def modifier_stage(stage_id: int, donnees: schemas.StageUpdate, db: Session = Depends(get_db)):
    """Modifie un stage existant."""
    stage = stage_ou_404(stage_id, db)
    return crud.modifier_stage(db, stage, donnees)


@app.delete("/stages/{stage_id}", response_model=schemas.Message, responses=NOT_FOUND, tags=["Stages"])
def supprimer_stage(stage_id: int, db: Session = Depends(get_db)):
    """Supprime un stage."""
    stage = stage_ou_404(stage_id, db)
    crud.supprimer_stage(db, stage)
    return {"detail": f"Stage {stage_id} supprimé avec succès"}

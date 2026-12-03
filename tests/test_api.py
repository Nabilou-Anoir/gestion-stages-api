"""Tests automatisés de l'API (pytest + TestClient de FastAPI).

Lancer avec :  pytest -v
"""
import os

# Base SQLite dédiée aux tests (doit être défini avant l'import de l'app)
os.environ["DATABASE_URL"] = "sqlite:///./data/test_stages.db"

import pytest
from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app

STAGE = {
    "nom_etudiant": "Etudiant Test",
    "entreprise": "Entreprise Exemple",
    "intitule": "Développement d'une API REST",
    "date_debut": "2026-02-01",
    "date_fin": "2026-07-31",
}


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c


def test_accueil_et_health(client):
    assert client.get("/").status_code == 200
    assert client.get("/health").json() == {"status": "ok"}


def test_creation_stage(client):
    r = client.post("/stages", json=STAGE)
    assert r.status_code == 201
    data = r.json()
    assert data["id"] == 1
    assert data["nom_etudiant"] == STAGE["nom_etudiant"]


def test_liste_stages(client):
    client.post("/stages", json=STAGE)
    client.post("/stages", json={**STAGE, "entreprise": "Autre Société"})
    r = client.get("/stages")
    assert r.status_code == 200
    assert len(r.json()) == 2
    # filtre par entreprise
    r = client.get("/stages", params={"entreprise": "autre"})
    assert len(r.json()) == 1


def test_consultation_stage(client):
    stage_id = client.post("/stages", json=STAGE).json()["id"]
    r = client.get(f"/stages/{stage_id}")
    assert r.status_code == 200
    assert r.json()["intitule"] == STAGE["intitule"]


def test_modification_stage(client):
    stage_id = client.post("/stages", json=STAGE).json()["id"]
    r = client.put(f"/stages/{stage_id}", json={**STAGE, "intitule": "Data Engineering"})
    assert r.status_code == 200
    assert r.json()["intitule"] == "Data Engineering"
    assert client.get(f"/stages/{stage_id}").json()["intitule"] == "Data Engineering"


def test_suppression_stage(client):
    stage_id = client.post("/stages", json=STAGE).json()["id"]
    r = client.delete(f"/stages/{stage_id}")
    assert r.status_code == 200
    assert client.get(f"/stages/{stage_id}").status_code == 404


@pytest.mark.parametrize("methode", ["get", "put", "delete"])
def test_stage_inexistant(client, methode):
    kwargs = {"json": STAGE} if methode == "put" else {}
    r = getattr(client, methode)("/stages/999", **kwargs)
    assert r.status_code == 404
    assert r.json() == {"detail": "Stage avec l'id 999 introuvable"}


def test_validation_dates(client):
    r = client.post("/stages", json={**STAGE, "date_debut": "2026-08-01", "date_fin": "2026-07-01"})
    assert r.status_code == 422


def test_validation_champ_manquant(client):
    incomplet = {k: v for k, v in STAGE.items() if k != "entreprise"}
    assert client.post("/stages", json=incomplet).status_code == 422

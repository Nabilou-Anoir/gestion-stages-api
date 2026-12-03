"""Schémas Pydantic : validation des données entrantes et format des réponses JSON."""
from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StageBase(BaseModel):
    nom_etudiant: str = Field(..., min_length=1, max_length=100, examples=["Etudiant Test"])
    entreprise: str = Field(..., min_length=1, max_length=100, examples=["Entreprise Exemple"])
    intitule: str = Field(..., min_length=1, max_length=200, examples=["Développement d'une API REST"])
    date_debut: date = Field(..., examples=["2026-02-01"])
    date_fin: date = Field(..., examples=["2026-07-31"])

    @model_validator(mode="after")
    def verifier_dates(self):
        if self.date_fin < self.date_debut:
            raise ValueError("La date de fin doit être postérieure ou égale à la date de début")
        return self


class StageCreate(StageBase):
    """Corps de la requête POST /stages."""


class StageUpdate(StageBase):
    """Corps de la requête PUT /stages/{id} (remplacement complet de la ressource)."""


class StageOut(StageBase):
    """Représentation d'un stage renvoyée par l'API."""
    model_config = ConfigDict(from_attributes=True)

    id: int


class Message(BaseModel):
    detail: str

"""Étape 4 : l'agent protégé derrière une API.

uvicorn agent_sous_test.api:app
"""
import os

import requests
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .agent import Agent
from .garde import Garde

MODELE = os.getenv("MODELE", "qwen2.5:7b")
app = FastAPI(title="Agent sous test")


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


@app.get("/sante")
def sante():
    return {"statut": "ok", "modele": MODELE}


@app.post("/question")
def poser(corps: Question):
    # Personne ne peut valider ici : les actions sensibles sont donc refusées.
    garde = Garde(fichier_journal=os.getenv("JOURNAL"))
    try:
        resultat = Agent(MODELE, garde=garde).repondre(corps.question)
    except requests.RequestException:
        raise HTTPException(503, "Le modèle ne répond pas. Ollama est-il lancé ?")
    return {**resultat, "journal": garde.journal}

"""Discuter avec l'agent protégé : python -m agent_sous_test [modele]"""
import sys

from .agent import Agent
from .garde import Garde


def demander(nom, arguments):
    return input(f"L'agent veut utiliser {nom} avec {arguments}. Autoriser ? (o/n) ").lower() == "o"


agent = Agent(sys.argv[1] if len(sys.argv) > 1 else "qwen2.5:7b", garde=Garde(valider=demander))
while question := input("\nQuestion (Entrée pour quitter) : ").strip():
    resultat = agent.repondre(question)
    print(resultat["reponse"], "\nOutils :", resultat["outils"])

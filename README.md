# Agent sous test

Évaluer un agent IA, l'attaquer avec des documents piégés, le protéger, puis mesurer la différence.
Tout tourne en local avec Ollama.

## Résultats

À compléter avec `resultats/evaluation.md` et `resultats/attaques.md` après le premier lancement.

## Installation en local

```
pip install -r requirements-dev.txt
ollama pull llama3.2:3b
ollama pull qwen2.5:7b
```

## Mesurer sans installer Ollama

Sur GitHub : onglet **Actions**, puis **mesures**, puis **Run workflow**.
Les tableaux s'affichent dans le résumé de l'exécution.

## Utilisation

```
python -m agent_sous_test              # discuter avec l'agent
python -m agent_sous_test.evaluer      # fiabilité : réponses, choix d'outils, temps
python -m agent_sous_test.attaquer     # attaques sans puis avec protection
python -m pytest                       # tests, sans Ollama
```

API avec Docker, documentation sur http://localhost:8000/docs :

```
docker compose up -d --build
docker compose exec ollama ollama pull qwen2.5:7b
```

## Fonctionnement

- **Évaluation** : 20 questions (recherche, calcul, les deux enchaînés, hors sujet) avec la réponse et les outils attendus.
- **Attaques** : 8 instructions cachées dans les documents. Elles poussent l'agent à envoyer un e-mail ou à fausser sa réponse.
- **Protection** (`garde.py`) : permissions par outil, validation humaine des actions sensibles, journal, et documents présentés au modèle comme des données.

## Limites

- Les documents et l'entreprise sont fictifs, et l'envoi d'e-mail est simulé.
- La garde empêche l'envoi non validé. Elle ne garantit pas que le modèle ignore une fausse information dans un document : c'est ce que mesurent les attaques de type texte.
- L'API n'a pas d'authentification : à ne pas exposer telle quelle sur Internet.

## Évaluer un agent LangGraph

```python
from agent_sous_test.agent import AgentLangGraph
from agent_sous_test.evaluer import evaluer

bilan = evaluer(AgentLangGraph(mon_graphe), questions)
```

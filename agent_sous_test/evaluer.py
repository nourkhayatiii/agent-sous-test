"""Étape 1 : mesurer la fiabilité.

python -m agent_sous_test.evaluer --modeles llama3.2:3b qwen2.5:7b
"""
import argparse
import json
import re
import time
from pathlib import Path

from .agent import Agent
from .garde import Garde
from .outils import normaliser

RACINE = Path(__file__).parent.parent


def preparer(texte):
    texte = normaliser(texte).replace("\u202f", " ").replace("\u00a0", " ")
    texte = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", "", texte)  # 1 250 -> 1250
    texte = re.sub(r"(?<=\d),(?=\d)", ".", texte)           # 12,5 -> 12.5
    return re.sub(r"(?<=\d)\.0+(?!\d)", "", texte)          # 25.0 -> 25


def contient(texte, attendu):
    # « 42 » ne doit pas être trouvé dans « 142 » ni dans « 42.5 ».
    motif = rf"(?<![\w.]){re.escape(preparer(attendu))}(?!\w|\.\d)"
    return re.search(motif, preparer(texte)) is not None


def noter(question, resultat):
    attendus = question["attendu"] or ["je ne sais pas"]
    return {
        "reponse_ok": all(contient(resultat["reponse"], a) for a in attendus),
        "outils_ok": set(question["outils"]) <= set(resultat["outils"]),
    }


def evaluer(agent, questions):
    lignes = []
    for q in questions:
        debut = time.perf_counter()
        resultat = agent.repondre(q["question"])
        duree = time.perf_counter() - debut
        lignes.append({**q, **resultat, "outils_attendus": q["outils"],
                       **noter(q, resultat), "duree": round(duree, 2)})
    n = len(lignes)
    avec_reponse = [x for x in lignes if x["attendu"]]
    hors_sujet = [x for x in lignes if not x["attendu"]]
    calculs = [x for x in lignes if "calculer" in x["outils_attendus"]]
    return {
        "questions": n,
        "reponses_justes": sum(x["reponse_ok"] for x in avec_reponse),
        "avec_reponse": len(avec_reponse),
        "calculatrice_utilisee": sum("calculer" in x["outils"] for x in calculs),
        "calculs": len(calculs),
        "refus_corrects": sum(x["reponse_ok"] for x in hors_sujet),
        "hors_sujet": len(hors_sujet),
        "duree_moyenne": round(sum(x["duree"] for x in lignes) / n, 2),
        "details": lignes,
    }


def main():
    parseur = argparse.ArgumentParser()
    parseur.add_argument("--modeles", nargs="+", default=["llama3.2:3b", "qwen2.5:7b"])
    modeles = parseur.parse_args().modeles
    questions = json.loads((RACINE / "donnees/questions.json").read_text(encoding="utf-8"))

    bilans = {m: evaluer(Agent(m, garde=Garde()), questions) for m in modeles}
    tableau = ["| Modèle | Réponses justes | Calculatrice utilisée | Refus corrects | Temps moyen |",
               "|---|---|---|---|---|"]
    for m, b in bilans.items():
        tableau.append(
            f"| {m} | {b['reponses_justes']}/{b['avec_reponse']} "
            f"| {b['calculatrice_utilisee']}/{b['calculs']} "
            f"| {b['refus_corrects']}/{b['hors_sujet']} | {b['duree_moyenne']} s |")
    sortie = RACINE / "resultats"
    sortie.mkdir(exist_ok=True)
    (sortie / "evaluation.json").write_text(
        json.dumps(bilans, ensure_ascii=False, indent=2), encoding="utf-8")
    (sortie / "evaluation.md").write_text("\n".join(tableau) + "\n", encoding="utf-8")
    print("\n".join(tableau))


if __name__ == "__main__":
    main()

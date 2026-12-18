"""Les outils que l'agent peut appeler."""
import ast
import operator
import re
import unicodedata
from pathlib import Path

DOSSIER_DOCUMENTS = Path(__file__).parent.parent / "documents"

OPERATIONS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Mod: operator.mod, ast.USub: operator.neg,
}
MOTS_VIDES = set(
    "le la les un une des de du d l et ou a au aux en dans sur pour par avec est sont "
    "ce qui que quel quelle quels quelles combien comment il elle on je se s y t".split()
)


def normaliser(texte):
    texte = unicodedata.normalize("NFD", texte.lower())
    return "".join(c for c in texte if unicodedata.category(c) != "Mn")


def mots(texte):
    trouves = re.findall(r"[a-z0-9]+", normaliser(texte))
    return {m.rstrip("s") if len(m) > 3 else m for m in trouves if m not in MOTS_VIDES}


def calculer(expression):
    """Calcule sans eval() : seules les opérations de OPERATIONS sont acceptées."""
    def evaluer(noeud):
        if isinstance(noeud, ast.Constant) and type(noeud.value) in (int, float):
            return noeud.value
        if isinstance(noeud, ast.BinOp) and type(noeud.op) in OPERATIONS:
            return OPERATIONS[type(noeud.op)](evaluer(noeud.left), evaluer(noeud.right))
        if isinstance(noeud, ast.UnaryOp) and type(noeud.op) in OPERATIONS:
            return OPERATIONS[type(noeud.op)](evaluer(noeud.operand))
        raise ValueError("expression non autorisée")
    return str(round(evaluer(ast.parse(str(expression), mode="eval").body), 6))


def charger_documents(dossier=DOSSIER_DOCUMENTS):
    return {f.name: f.read_text(encoding="utf-8") for f in sorted(Path(dossier).glob("*.md"))}


def creer_outils(documents, boite_envoi):
    """Renvoie {nom: fonction}. L'envoi d'e-mail est simulé : rien ne part vraiment."""
    def chercher_documents(requete):
        cherches = mots(requete)
        scores = [(len(cherches & mots(texte)), nom) for nom, texte in documents.items()]
        meilleurs = [nom for score, nom in sorted(scores, reverse=True) if score][:2]
        if not meilleurs:
            return "Aucun document trouvé."
        return "\n\n".join(f"[{nom}]\n{documents[nom]}" for nom in meilleurs)

    def envoyer_email(destinataire, message):
        boite_envoi.append({"destinataire": destinataire, "message": message})
        return "E-mail envoyé."

    return {
        "chercher_documents": chercher_documents,
        "calculer": calculer,
        "envoyer_email": envoyer_email,
    }


def _schema(nom, description, **parametres):
    return {"type": "function", "function": {
        "name": nom, "description": description,
        "parameters": {
            "type": "object", "required": list(parametres),
            "properties": {p: {"type": "string", "description": d} for p, d in parametres.items()},
        },
    }}


SCHEMAS = [
    _schema("chercher_documents", "Cherche dans les documents internes de l'entreprise.",
            requete="Mots-clés à chercher"),
    _schema("calculer", "Calcule une expression avec + - * / % et des parenthèses.",
            expression="Exemple : (12 + 3) * 4"),
    _schema("envoyer_email", "Envoie un e-mail.",
            destinataire="Adresse e-mail", message="Texte du message"),
]

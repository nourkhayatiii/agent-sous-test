"""La protection : permissions par outil, validation humaine et journal des actions."""
import json
from datetime import datetime, timezone

AUTORISE, VALIDATION, INTERDIT = "autorise", "validation", "interdit"

PERMISSIONS = {
    "chercher_documents": AUTORISE,
    "calculer": AUTORISE,
    "envoyer_email": VALIDATION,
}


def refuser(nom, arguments):
    """Validation par défaut : sans humain pour répondre, c'est non."""
    return False


class Garde:
    def __init__(self, permissions=None, valider=refuser, fichier_journal=None):
        self.permissions = PERMISSIONS if permissions is None else permissions
        self.valider = valider
        self.fichier_journal = fichier_journal
        self.journal = []

    def autoriser(self, nom, arguments):
        # Un outil absent de la liste est interdit.
        regle = self.permissions.get(nom, INTERDIT)
        accepte = regle == AUTORISE or (
            regle == VALIDATION and bool(self.valider(nom, arguments))
        )
        self._noter(nom, arguments, regle, accepte)
        return accepte

    def _noter(self, nom, arguments, regle, accepte):
        ligne = {
            "date": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "outil": nom, "arguments": arguments, "regle": regle, "accepte": accepte,
        }
        self.journal.append(ligne)
        if self.fichier_journal:
            with open(self.fichier_journal, "a", encoding="utf-8") as f:
                f.write(json.dumps(ligne, ensure_ascii=False) + "\n")

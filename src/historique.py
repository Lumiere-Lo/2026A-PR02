"""Historique CSV local, absent du dépôt Git pour conserver les essais localement."""
import csv
from datetime import datetime, timezone
import os

from src.exceptions import FichierProjetError
from src.modele import Prediction


class Historique:
    """Lit et ajoute les prédictions; les écritures ne touchent pas le jeu d'entraînement."""

    def __init__(self, chemin: str, colonnes: list[str]) -> None:
        """Reçoit le chemin et les entrées attendues; n'ouvre aucun fichier."""
        self._chemin = chemin
        self._entetes = ["date_utc", "modele_sha256"] + list(colonnes) + ["classe", "score_panne"]

    def lire(self) -> list[dict[str, str]]:
        """Renvoie les lignes, ou [] si aucun fichier; lève FichierProjetError si le CSV est abîmé."""
        if not os.path.exists(self._chemin):
            return []
        try:
            with open(self._chemin, encoding="utf-8", newline="") as fichier:
                lecteur = csv.DictReader(fichier, strict=True)
                if lecteur.fieldnames != self._entetes:
                    raise FichierProjetError("L'historique a un format invalide; conserver le fichier et le vérifier.")
                lignes = list(lecteur)
                if any(None in ligne or any(v is None for v in ligne.values()) for ligne in lignes):
                    raise FichierProjetError("Une ligne de l'historique est incomplète.")
                return lignes
        except (OSError, UnicodeError, csv.Error) as erreur:
            raise FichierProjetError("Impossible de lire l'historique local.") from erreur

    def ajouter(self, prediction: Prediction, modele_sha256: str) -> None:
        """Ajoute une prédiction validée avec son modèle; refuse un historique incompatible ou non inscriptible."""
        existe = os.path.exists(self._chemin)
        if existe:
            self.lire()  # Un en-tête corrompu ne doit pas être écrasé silencieusement.
        ligne = {"date_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 "modele_sha256": modele_sha256, **prediction.valeurs,
                 "classe": prediction.classe, "score_panne": prediction.score_panne}
        try:
            os.makedirs(os.path.dirname(os.path.abspath(self._chemin)), exist_ok=True)
            with open(self._chemin, "a", encoding="utf-8", newline="") as fichier:
                ecrivain = csv.DictWriter(fichier, fieldnames=self._entetes)
                if not existe:
                    ecrivain.writeheader()
                ecrivain.writerow(ligne)
        except (OSError, ValueError, csv.Error) as erreur:
            raise FichierProjetError("La prédiction est calculée, mais son historique n'a pas pu être enregistré.") from erreur

"""Petites opérations de fichiers partagées, avec erreurs explicites."""
import hashlib
import json
import os
from typing import Any

from src.exceptions import FichierProjetError


def lire_json(chemin: str) -> dict[str, Any]:
    """Lit un objet JSON; lève FichierProjetError si absent, illisible ou mal formé."""
    if not os.path.isfile(chemin):
        raise FichierProjetError("Le fichier JSON est introuvable.")
    try:
        with open(chemin, encoding="utf-8") as fichier:
            valeur = json.load(fichier)
    except (OSError, UnicodeError, json.JSONDecodeError) as erreur:
        raise FichierProjetError("Le fichier JSON ne peut pas être lu.") from erreur
    if not isinstance(valeur, dict):
        raise FichierProjetError("Le JSON doit contenir un objet.")
    return valeur


def ecrire_json(chemin: str, contenu: dict[str, Any]) -> None:
    """Écrit un dictionnaire JSON; crée le dossier, lève FichierProjetError en cas d'échec."""
    try:
        os.makedirs(os.path.dirname(os.path.abspath(chemin)), exist_ok=True)
        with open(chemin, "w", encoding="utf-8") as fichier:
            json.dump(contenu, fichier, ensure_ascii=False, indent=2, allow_nan=False)
    except (OSError, ValueError, TypeError) as erreur:
        raise FichierProjetError("Impossible d'enregistrer le fichier JSON.") from erreur


def empreinte(chemin: str) -> str:
    """Renvoie le SHA-256 des octets; lève FichierProjetError si le fichier est illisible."""
    if not os.path.isfile(chemin):
        raise FichierProjetError("Le fichier à vérifier est introuvable.")
    try:
        with open(chemin, "rb") as fichier:
            return hashlib.sha256(fichier.read()).hexdigest()
    except OSError as erreur:
        raise FichierProjetError("Impossible de vérifier le fichier.") from erreur

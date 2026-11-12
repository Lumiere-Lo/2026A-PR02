"""Chargement du modèle sauvegardé et prédiction après validation des saisies."""
from dataclasses import dataclass
import os
import pickle
from typing import Any

import joblib
import pandas as pd
import sklearn
from sklearn.pipeline import Pipeline

from src.chemins import DOSSIER_MODELES
from src.exceptions import DonneeInvalideError, FichierProjetError, ModeleError
from src.fichiers import lire_json, empreinte
from src.variables import Variable, creer_variables, valider_formulaire


@dataclass(frozen=True)
class Prediction:
    """Résultat immuable : classe, score de la classe 1 et entrées normalisées."""

    classe: int
    score_panne: float
    valeurs: dict[str, Any]

    def __str__(self) -> str:
        """Renvoie le résultat en français, sans assimiler le score à une certitude."""
        return "Profil de panne simulée détecté" if self.classe else "Aucune panne simulée détectée"


class Modele:
    """Contient le pipeline et ses variables; ne réentraîne jamais le modèle."""

    def __init__(self, dossier: str = DOSSIER_MODELES) -> None:
        """Reçoit un dossier de confiance, initialise l'état sans ouvrir les fichiers."""
        self._dossier = dossier
        self._pipeline: Pipeline | None = None
        self._meta: dict[str, Any] = {}
        self._variables: list[Variable] = []

    @property
    def metadonnees(self) -> dict[str, Any]:
        """Renvoie les métadonnées chargées; l'appelant ne doit pas modifier les objets imbriqués."""
        return dict(self._meta)

    @property
    def variables(self) -> list[Variable]:
        """Renvoie une nouvelle liste contenant les validateurs du modèle."""
        return list(self._variables)

    def charger(self) -> None:
        """Charge et vérifie les deux fichiers; lève ModeleError en cas d'absence ou d'incohérence."""
        self._pipeline, self._meta, self._variables = None, {}, []
        fichier = os.path.join(self._dossier, "modele.joblib")
        try:
            meta = lire_json(os.path.join(self._dossier, "metadonnees.json"))
            if meta["schema_version"] != 1 or meta["versions"]["sklearn"] != sklearn.__version__:
                raise ModeleError("Version incompatible : installer requirements.txt puis relancer.")
            if empreinte(fichier) != meta["modele_sha256"]:
                raise ModeleError("Le modèle et ses métadonnées ne correspondent pas.")
            variables = creer_variables(meta["variables"])
            if [v.nom for v in variables] != meta["colonnes"]:
                raise ModeleError("Les colonnes du modèle sont incohérentes.")
            # Les informations nécessaires à l'écran sont vérifiées avant de l'afficher.
            for cle in ["metriques", "reference"]:
                for nom in ["f1", "precision", "rappel", "exactitude"]:
                    if not 0 <= float(meta[cle][nom]) <= 1:
                        raise ModeleError("Une métrique des métadonnées est invalide.")
                matrice = meta[cle]["confusion"]
                if len(matrice) != 2 or any(len(ligne) != 2 for ligne in matrice):
                    raise ModeleError("La matrice de confusion est invalide.")
            for nom in ["courant", "panne"]:
                valider_formulaire(variables, meta["exemples"][nom])
            for d in meta["variables"]:
                if "defaut" not in d or "aide" not in d:
                    raise ModeleError("Un champ de l'interface est incomplet.")
            if (meta["bilan"]["lignes_conservees"] < 1 or meta["partition"]["entrainement"] < 1
                    or meta["partition"]["test"] < 1 or not isinstance(meta["limites"], list)
                    or set(meta["importances"]) != set(meta["colonnes"])):
                raise ModeleError("Les informations du modèle sont incomplètes.")
            # On ne charge que l'artefact produit par ce projet, jamais un fichier utilisateur.
            with open(fichier, "rb") as flux:
                pipeline = joblib.load(flux)
            if not isinstance(pipeline, Pipeline) or list(pipeline.feature_names_in_) != meta["colonnes"]:
                raise ModeleError("Le fichier ne contient pas le pipeline attendu.")
            if list(pipeline.classes_) != [0, 1]:
                raise ModeleError("Les classes du modèle sont incohérentes.")
        except (FichierProjetError, DonneeInvalideError, OSError, KeyError, TypeError,
                ValueError, EOFError, AttributeError, pickle.UnpicklingError) as erreur:
            raise ModeleError("Modèle illisible ou incomplet : exécuter python entrainer.py.") from erreur
        self._meta, self._variables, self._pipeline = meta, variables, pipeline

    def predire(self, saisies: dict[str, Any]) -> Prediction:
        """Valide les entrées et renvoie une prédiction; lève DonneeInvalideError ou ModeleError."""
        if self._pipeline is None:
            raise ModeleError("Le modèle n'est pas chargé.")
        valeurs = valider_formulaire(self._variables, saisies)
        ligne = pd.DataFrame([valeurs], columns=self._meta["colonnes"])
        try:
            classe = int(self._pipeline.predict(ligne)[0])
            score = float(self._pipeline.predict_proba(ligne)[0, 1])
        except (ValueError, TypeError) as erreur:
            raise ModeleError("Le modèle ne peut pas traiter ces données.") from erreur
        return Prediction(classe, score, valeurs)

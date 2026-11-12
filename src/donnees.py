"""Lecture et examen du CSV UCI; aucun apprentissage dans ce module."""
import os
from typing import Any

import numpy as np
import pandas as pd

from src.exceptions import DonneeInvalideError, FichierProjetError

CIBLE = "Machine failure"
CATEGORIE = "Type"
NUMERIQUES = ["Air temperature [K]", "Process temperature [K]",
              "Rotational speed [rpm]", "Torque [Nm]", "Tool wear [min]"]
CARACTERISTIQUES = [CATEGORIE] + NUMERIQUES
LIBELLES = {
    "Type": "Qualité du produit",
    "Air temperature [K]": "Température de l'air (K)",
    "Process temperature [K]": "Température du procédé (K)",
    "Rotational speed [rpm]": "Vitesse de rotation (tr/min)",
    "Torque [Nm]": "Couple (N·m)",
    "Tool wear [min]": "Usure de l'outil (min)",
}


class JeuDeDonnees:
    """Contient les observations nettoyées et un bilan de leur qualité."""

    def __init__(self, chemin: str) -> None:
        """Reçoit le chemin CSV; initialise un jeu vide sans lire de fichier."""
        self._chemin = chemin
        self._table = pd.DataFrame()
        self._bilan: dict[str, Any] = {}

    @property
    def table(self) -> pd.DataFrame:
        """Renvoie une copie des observations; ne permet pas de modifier l'état interne."""
        return self._table.copy()

    @property
    def bilan(self) -> dict[str, Any]:
        """Renvoie le bilan; aucune lecture supplémentaire du CSV."""
        return dict(self._bilan)

    def charger(self) -> pd.DataFrame:
        """Lit et mémorise le CSV nettoyé; lève FichierProjetError ou DonneeInvalideError."""
        if not os.path.isfile(self._chemin):
            raise FichierProjetError("Le CSV des données est introuvable.")
        try:
            with open(self._chemin, encoding="utf-8-sig", newline="") as fichier:
                brute = pd.read_csv(fichier)
        except (OSError, UnicodeError, pd.errors.ParserError, pd.errors.EmptyDataError) as erreur:
            raise FichierProjetError("Le CSV ne peut pas être lu.") from erreur
        requises = CARACTERISTIQUES + [CIBLE]
        if not set(requises).issubset(brute.columns):
            raise DonneeInvalideError("Le CSV ne contient pas toutes les colonnes requises.")
        table = brute[requises].copy()
        for nom in NUMERIQUES + [CIBLE]:
            table[nom] = pd.to_numeric(table[nom], errors="coerce")
        valides = np.isfinite(table[NUMERIQUES + [CIBLE]]).all(axis=1) & table[CATEGORIE].notna()
        table = table.loc[valides].copy()
        if table.empty:
            raise DonneeInvalideError("Aucune observation complète n'est disponible.")
        if not table[CIBLE].isin([0, 1]).all() or not table[CATEGORIE].isin(["L", "M", "H"]).all():
            raise DonneeInvalideError("Cibles ou catégories inconnues dans le CSV.")
        if (table[NUMERIQUES] < 0).any().any():
            raise DonneeInvalideError("Une mesure physique négative est présente.")
        entiers = table[["Rotational speed [rpm]", "Tool wear [min]"]]
        if not (entiers % 1 == 0).all().all():
            raise DonneeInvalideError("La vitesse et l'usure doivent être entières.")
        q1, q3 = table[NUMERIQUES].quantile(0.25), table[NUMERIQUES].quantile(0.75)
        ecart = q3 - q1
        atypiques = ((table[NUMERIQUES] < q1 - 1.5 * ecart)
                     | (table[NUMERIQUES] > q3 + 1.5 * ecart)).sum()
        self._table = table
        self._bilan = {
            "lignes_initiales": len(brute), "lignes_conservees": len(table),
            "lignes_incompletes_retirees": int((~valides).sum()),
            "valeurs_manquantes_brutes": int(brute.isna().sum().sum()),
            "doublons_complets": int(brute.duplicated().sum()),
            "doublons_entrees_cible": int(table.duplicated().sum()),
            "types_initiaux": {nom: str(type_) for nom, type_ in brute.dtypes.items()},
            "atypiques_iqr_conserves": {nom: int(n) for nom, n in atypiques.items()},
            "classes": {str(k): int(v) for k, v in table[CIBLE].value_counts().items()},
            "categories": {str(k): int(v) for k, v in table[CATEGORIE].value_counts().items()},
            "colonnes_exclues": [nom for nom in brute if nom not in requises],
        }
        return self.table


def decrire_variables(table: pd.DataFrame) -> list[dict[str, Any]]:
    """Décrit les six champs depuis le tableau d'entraînement; échoue si des colonnes manquent."""
    descriptions = [{"nom": CATEGORIE, "libelle": LIBELLES[CATEGORIE], "type": "categorielle",
                     "choix": sorted(table[CATEGORIE].unique().tolist()), "defaut": "M",
                     "aide": "L : faible, M : moyenne, H : élevée. Il s'agit de qualité produit."}]
    for nom in NUMERIQUES:
        descriptions.append({
            "nom": nom, "libelle": LIBELLES[nom], "type": "numerique",
            "minimum": float(table[nom].min()), "maximum": float(table[nom].max()),
            "defaut": float(table[nom].median()),
            "entier": nom in ["Rotational speed [rpm]", "Tool wear [min]"],
            "aide": "Intervalle observé dans les données d'entraînement.",
        })
    return descriptions

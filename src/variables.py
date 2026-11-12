"""Validation polymorphe des entrées construites à partir du JSON."""
from abc import ABC, abstractmethod
from math import isfinite
from typing import Any

from src.exceptions import DonneeInvalideError


class Variable(ABC):
    """Décrit un champ; chaque sous-classe définit sa propre validation."""

    def __init__(self, nom: str, libelle: str) -> None:
        """Reçoit les deux noms, initialise le champ; aucune entrée utilisateur ici."""
        self._nom = nom
        self._libelle = libelle

    @property
    def nom(self) -> str:
        """Renvoie le nom de colonne, sans permettre sa modification directe."""
        return self._nom

    @property
    def libelle(self) -> str:
        """Renvoie le libellé lisible; ne modifie pas l'objet."""
        return self._libelle

    def __str__(self) -> str:
        """Renvoie une description courte du champ; aucune entrée requise."""
        return f"{self.libelle} ({self.nom})"

    @abstractmethod
    def valider(self, saisie: Any) -> float | int | str:
        """Reçoit une saisie, renvoie sa valeur ou lève DonneeInvalideError."""


class VariableNumerique(Variable):
    """Nombre fini, compris dans un intervalle inclusif, éventuellement entier."""

    def __init__(self, nom: str, libelle: str, minimum: float,
                 maximum: float, entier: bool = False) -> None:
        """Initialise les bornes; lève DonneeInvalideError si elles sont incohérentes."""
        super().__init__(nom, libelle)
        if not (isfinite(minimum) and isfinite(maximum) and minimum <= maximum):
            raise DonneeInvalideError(f"{libelle} : intervalle invalide.")
        self._minimum = minimum
        self._maximum = maximum
        self._entier = entier

    def valider(self, saisie: Any) -> float | int:
        """Convertit point ou virgule décimale; refuse vide, booléen, NaN et hors bornes."""
        if isinstance(saisie, bool) or saisie is None or str(saisie).strip() == "":
            raise DonneeInvalideError(f"{self.libelle} : entre un nombre.")
        try:
            valeur = float(str(saisie).strip().replace(",", "."))
        except (ValueError, TypeError) as erreur:
            raise DonneeInvalideError(f"{self.libelle} : la saisie doit être numérique.") from erreur
        if not isfinite(valeur) or not self._minimum <= valeur <= self._maximum:
            raise DonneeInvalideError(
                f"{self.libelle} : valeur attendue entre {self._minimum:g} et {self._maximum:g}."
            )
        if self._entier and not valeur.is_integer():
            raise DonneeInvalideError(f"{self.libelle} : entre un nombre entier.")
        return int(valeur) if self._entier else valeur


class VariableCategorielle(Variable):
    """Catégorie choisie parmi les valeurs annoncées par les métadonnées."""

    def __init__(self, nom: str, libelle: str, choix: list[str]) -> None:
        """Copie les choix autorisés; lève DonneeInvalideError si la liste est vide."""
        super().__init__(nom, libelle)
        if not choix or any(not isinstance(c, str) or not c for c in choix):
            raise DonneeInvalideError(f"{libelle} : catégories invalides.")
        self._choix = tuple(choix)

    def valider(self, saisie: Any) -> str:
        """Renvoie une catégorie autorisée; lève DonneeInvalideError sinon."""
        if not isinstance(saisie, str) or saisie.strip() not in self._choix:
            raise DonneeInvalideError(f"{self.libelle} : choisir parmi {', '.join(self._choix)}.")
        return saisie.strip()


def creer_variables(descriptions: list[dict[str, Any]]) -> list[Variable]:
    """Reçoit la liste JSON, crée les champs; lève DonneeInvalideError si le schéma est invalide."""
    variables = []
    try:
        for d in descriptions:
            if d["type"] == "numerique":
                variable = VariableNumerique(d["nom"], d["libelle"], d["minimum"],
                                              d["maximum"], d["entier"])
            elif d["type"] == "categorielle":
                variable = VariableCategorielle(d["nom"], d["libelle"], d["choix"])
            else:
                raise DonneeInvalideError("Type de champ inconnu dans les métadonnées.")
            variables.append(variable)
    except (KeyError, TypeError, ValueError) as erreur:
        raise DonneeInvalideError("Les descriptions des champs sont invalides.") from erreur
    if not variables or len({v.nom for v in variables}) != len(variables):
        raise DonneeInvalideError("Les noms de champs doivent être présents et uniques.")
    return variables


def valider_formulaire(variables: list[Variable], saisies: dict[str, Any]) -> dict[str, Any]:
    """Valide tous les champs; renvoie les valeurs ou une erreur regroupant les problèmes."""
    resultat, erreurs = {}, []
    for variable in variables:
        try:
            resultat[variable.nom] = variable.valider(saisies.get(variable.nom))
        except DonneeInvalideError as erreur:
            erreurs.append(str(erreur))
    if erreurs:
        raise DonneeInvalideError("\n".join(erreurs))
    return resultat

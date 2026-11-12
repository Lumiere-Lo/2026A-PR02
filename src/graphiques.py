"""Figures Matplotlib retournées à l'appelant; aucun affichage Streamlit ici."""
from typing import Any
import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from src.donnees import CIBLE, LIBELLES

VIOLET = "#7042D9"
VERT = "#138C78"
ROUGE = "#C45558"


def figure_exploration(table: pd.DataFrame) -> Figure:
    """Reçoit les observations, renvoie deux vues de leur répartition; requiert les colonnes UCI."""
    fig = Figure(figsize=(10, 4.2), layout="constrained")
    classes = table[CIBLE].value_counts().reindex([0, 1], fill_value=0)
    gauche, droite = fig.subplots(1, 2)
    barres = gauche.bar(["Sans panne", "Panne"], classes, color=[VERT, ROUGE])
    gauche.bar_label(barres, padding=4)
    gauche.set(title="Un jeu très déséquilibré", xlabel="État observé", ylabel="Nombre d'observations")
    gauche.set_ylim(0, max(classes) * 1.15)
    for classe, label, couleur in [(0, "Sans panne", VERT), (1, "Panne", ROUGE)]:
        points = table[table[CIBLE] == classe]
        droite.scatter(points["Rotational speed [rpm]"], points["Torque [Nm]"],
                       s=8, alpha=0.35, color=couleur, label=label)
    droite.set(title="Couple et vitesse de rotation", xlabel="Vitesse (tr/min)", ylabel="Couple (N·m)")
    droite.legend()
    return fig


def figure_importances(importances: dict[str, float]) -> Figure:
    """Reçoit les importances par variable, renvoie une figure; valeurs attendues finies et positives."""
    # La lambda trie les couples selon l'importance, pas selon le nom du champ.
    ordre = sorted(importances.items(), key=lambda element: element[1])
    fig = Figure(figsize=(6.2, 3.6), layout="constrained")
    ax = fig.subplots()
    ax.barh([LIBELLES.get(nom, nom) for nom, _ in ordre],
            [valeur for _, valeur in ordre], color=VIOLET, height=0.62, label="Importance globale")
    ax.set(title="Variables utilisées par le modèle", xlabel="Importance relative (somme = 1)",
           ylabel="Variable d'entrée")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="lower right", frameon=False)
    return fig


def figure_confusion(matrice: list[list[int]]) -> Figure:
    """Reçoit une matrice 2 × 2 réelle/prédite, renvoie sa figure; attend des effectifs entiers."""
    valeurs = np.asarray(matrice)
    fig = Figure(figsize=(5.2, 3.8), layout="constrained")
    ax = fig.subplots()
    ax.imshow(valeurs, cmap="Purples")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, str(valeurs[i, j]), ha="center", va="center", fontsize=17,
                    color="white" if valeurs[i, j] > valeurs.max() / 2 else "#17263F")
    ax.set(xticks=[0, 1], yticks=[0, 1], xticklabels=["Sans panne", "Panne"],
           yticklabels=["Sans panne", "Panne"], xlabel="Classe prédite", ylabel="Classe réelle",
           title="Résultats sur le test uniquement")
    return fig

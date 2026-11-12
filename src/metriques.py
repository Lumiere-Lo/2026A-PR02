"""Calculs vectorisés indépendants de l'interface et de scikit-learn."""
import numpy as np
from numpy.typing import ArrayLike

from src.exceptions import DonneeInvalideError


def f1_numpy(reel: ArrayLike, predit: ArrayLike) -> float:
    """Renvoie le F1 de la classe 1; refuse tableaux vides, non binaires ou de tailles différentes."""
    y, p = np.asarray(reel), np.asarray(predit)
    if y.ndim != 1 or p.shape != y.shape or y.size == 0:
        raise DonneeInvalideError("F1 : deux tableaux 1D non vides de même taille sont requis.")
    if not (np.isin(y, [0, 1]).all() and np.isin(p, [0, 1]).all()):
        raise DonneeInvalideError("F1 : seules les classes 0 et 1 sont acceptées.")
    vrais_positifs = np.sum((y == 1) & (p == 1))
    faux_positifs = np.sum((y == 0) & (p == 1))
    faux_negatifs = np.sum((y == 1) & (p == 0))
    denominateur = 2 * vrais_positifs + faux_positifs + faux_negatifs
    return float(2 * vrais_positifs / denominateur) if denominateur else 0.0

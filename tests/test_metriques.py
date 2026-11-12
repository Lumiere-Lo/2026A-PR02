"""Vérification du F1 à la main puis avec l'implémentation indépendante sklearn."""
import pytest
from sklearn.metrics import f1_score
from src.metriques import f1_numpy
from src.exceptions import DonneeInvalideError


def test_f1_calcul_connu():
    """Deux vrais positifs et un faux négatif donnent 4 / 5."""
    assert f1_numpy([0, 1, 1, 1], [0, 1, 0, 1]) == pytest.approx(0.8)


@pytest.mark.parametrize("reel,predit", [([0, 0], [0, 0]), ([1, 1], [0, 0]),
    ([0, 1, 1, 1], [1, 1, 0, 1]), ([0, 1], [0, 1])])
def test_f1_reference_sklearn(reel, predit):
    """Les cas limites et usuels coïncident avec zero_division=0."""
    assert f1_numpy(reel, predit) == pytest.approx(f1_score(reel, predit, zero_division=0))


@pytest.mark.parametrize("reel,predit", [([], []), ([0], [0, 1]), ([2], [0]), ([[0]], [[0]])])
def test_f1_contrat_invalide(reel, predit):
    """Les formes et classes hors contrat sont refusées."""
    with pytest.raises(DonneeInvalideError):
        f1_numpy(reel, predit)

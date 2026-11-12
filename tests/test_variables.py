"""Contrats indépendants : bornes incluses, types et erreurs utilisateur."""
import pytest
from src.exceptions import DonneeInvalideError
from src.variables import VariableNumerique, VariableCategorielle, valider_formulaire


@pytest.mark.parametrize("saisie,attendu", [(0, 0.0), (10, 10.0), (" 2,5 ", 2.5)])
def test_nombre_et_bornes(saisie, attendu):
    """Les deux bornes sont acceptées, ainsi que la virgule décimale."""
    assert VariableNumerique("n", "Nombre", 0, 10).valider(saisie) == pytest.approx(attendu)


@pytest.mark.parametrize("saisie", ["", " ", None, True, "bonjour", "nan", "inf", -1, 11])
def test_nombre_invalide(saisie):
    """Les données vides, non finies, non numériques et hors bornes sont rejetées."""
    with pytest.raises(DonneeInvalideError, match="Nombre"):
        VariableNumerique("n", "Nombre", 0, 10).valider(saisie)


def test_entier_et_categorie():
    """Un entier refuse 1,5; une catégorie refuse un choix non déclaré."""
    v = VariableNumerique("n", "Nombre", 0, 10, entier=True)
    assert v.valider("2.0") == 2
    with pytest.raises(DonneeInvalideError, match="entier"):
        v.valider("1,5")
    c = VariableCategorielle("t", "Type", ["L", "M", "H"])
    assert c.valider(" M ") == "M"
    with pytest.raises(DonneeInvalideError):
        c.valider("autre")


def test_polymorphisme_et_erreurs_regroupees():
    """Le même appel valider traite deux classes sans branchement de type."""
    vs = [VariableNumerique("n", "Nombre", 0, 10), VariableCategorielle("t", "Type", ["L"])]
    assert valider_formulaire(vs, {"n": "2", "t": "L"}) == {"n": 2.0, "t": "L"}
    with pytest.raises(DonneeInvalideError) as capture:
        valider_formulaire(vs, {})
    assert "Nombre" in str(capture.value) and "Type" in str(capture.value)
    assert str(vs[0]) == "Nombre (n)"

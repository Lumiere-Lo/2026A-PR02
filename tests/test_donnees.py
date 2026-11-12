"""Contrats de lecture et nettoyage avec des fichiers temporaires indépendants."""
import pandas as pd
import pytest
from src.donnees import JeuDeDonnees, CARACTERISTIQUES, CIBLE, decrire_variables
from src.exceptions import DonneeInvalideError, FichierProjetError


@pytest.fixture
def table():
    """Quatre lignes inventées, dont des mesures extrêmes mais valides."""
    return pd.DataFrame({"Type": ["L", "M", "H", "L"], "Air temperature [K]": [298, 299, 300, 304],
        "Process temperature [K]": [308, 309, 310, 314], "Rotational speed [rpm]": [1400, 1500, 1600, 2800],
        "Torque [Nm]": [40, 50, 60, 5], "Tool wear [min]": [0, 5, 10, 250], CIBLE: [0, 0, 1, 1],
        "UDI": [1, 2, 3, 4], "TWF": [0, 0, 1, 1]})


def test_lecture_exclut_fuites_et_conserve_extremes(tmp_path, table):
    """Le chargeur ne conserve ni identifiant ni indicateur qui révèle la cible."""
    fichier = tmp_path / "donnees.csv"
    table.to_csv(fichier, index=False)
    jeu = JeuDeDonnees(str(fichier))
    resultat = jeu.charger()
    assert list(resultat.columns) == CARACTERISTIQUES + [CIBLE]
    assert len(resultat) == 4 and resultat["Rotational speed [rpm]"].max() == 2800
    resultat.iloc[0, 1] = 0
    assert jeu.table.iloc[0, 1] == 298  # la copie ne modifie pas le jeu
    assert jeu.bilan["lignes_incompletes_retirees"] == 0
    descriptions = decrire_variables(jeu.table)
    assert descriptions[0]["choix"] == ["H", "L", "M"]
    assert descriptions[1]["minimum"] == pytest.approx(298)


def test_lignes_incompletes_comptees(tmp_path, table):
    """Une valeur manquante retire sa ligne et est déclarée dans le bilan."""
    table.loc[0, "Torque [Nm]"] = float("nan")
    fichier = tmp_path / "donnees.csv"
    table.to_csv(fichier, index=False)
    jeu = JeuDeDonnees(str(fichier))
    assert len(jeu.charger()) == 3
    assert jeu.bilan["lignes_incompletes_retirees"] == 1


@pytest.mark.parametrize("contenu", ["", "a,b\n1,2", "\xff"])
def test_csv_incorrect(tmp_path, contenu):
    """Un fichier vide, sans les colonnes ou mal encodé produit une erreur prévue."""
    fichier = tmp_path / "incorrect.csv"
    fichier.write_bytes(contenu.encode("latin-1"))
    with pytest.raises((DonneeInvalideError, FichierProjetError)):
        JeuDeDonnees(str(fichier)).charger()


def test_fichier_absent(tmp_path):
    """L'absence du CSV produit un message métier plutôt qu'un FileNotFoundError brut."""
    with pytest.raises(FichierProjetError):
        JeuDeDonnees(str(tmp_path / "absent.csv")).charger()


@pytest.mark.parametrize("colonne,valeur", [("Type", "X"), (CIBLE, 2), ("Torque [Nm]", -1),
                                           ("Tool wear [min]", 2.5)])
def test_valeur_incoherente(tmp_path, table, colonne, valeur):
    """Une catégorie inconnue ou une mesure physiquement impossible est refusée."""
    table = table.astype({colonne: "object"})
    table.loc[0, colonne] = valeur
    fichier = tmp_path / "donnees.csv"
    table.to_csv(fichier, index=False)
    with pytest.raises(DonneeInvalideError):
        JeuDeDonnees(str(fichier)).charger()

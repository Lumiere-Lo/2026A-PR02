"""Lecture après redémarrage et refus de corruption silencieuse."""
import pytest
from src.historique import Historique
from src.modele import Prediction
from src.exceptions import FichierProjetError


def test_historique_persistant(tmp_path):
    """Deux prédictions restent lisibles depuis un nouvel objet historique."""
    chemin = str(tmp_path / "local" / "historique.csv")
    historique = Historique(chemin, ["Type", "temperature"])
    assert historique.lire() == []
    p = Prediction(1, 0.75, {"Type": "M", "temperature": 300.5})
    historique.ajouter(p, "abc")
    historique.ajouter(p, "abc")
    lignes = Historique(chemin, ["Type", "temperature"]).lire()
    assert len(lignes) == 2
    assert float(lignes[0]["score_panne"]) == pytest.approx(0.75)
    assert lignes[0]["classe"] == "1" and lignes[0]["modele_sha256"] == "abc"


def test_historique_corrompu_conserve(tmp_path):
    """Une incompatibilité n'écrase pas les données existantes."""
    fichier = tmp_path / "historique.csv"
    fichier.write_text("mauvais\nformat\n", encoding="utf-8")
    historique = Historique(str(fichier), ["Type"])
    with pytest.raises(FichierProjetError):
        historique.ajouter(Prediction(0, 0.1, {"Type": "L"}), "abc")
    assert fichier.read_text(encoding="utf-8") == "mauvais\nformat\n"


def test_historique_non_inscriptible(tmp_path):
    """Une destination qui est un fichier empêche la création du sous-dossier, sans erreur brute."""
    parent = tmp_path / "fichier"
    parent.write_text("conserver", encoding="utf-8")
    historique = Historique(str(parent / "historique.csv"), ["Type"])
    with pytest.raises(FichierProjetError):
        historique.ajouter(Prediction(0, 0.1, {"Type": "L"}), "abc")

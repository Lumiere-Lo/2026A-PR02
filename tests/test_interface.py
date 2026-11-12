"""Tests fonctionnels Streamlit : les fichiers d'essai sont isolés du vrai historique."""
import os
from streamlit.testing.v1 import AppTest
from src.chemins import RACINE


def test_interface_prediction_et_saisie_invalide(tmp_path, monkeypatch):
    """La démo normale écrit une ligne; une saisie vide échoue sans conserver le résultat précédent."""
    chemin = tmp_path / "historique.csv"
    monkeypatch.setenv("ATELIER_HISTORIQUE", str(chemin))
    app = AppTest.from_file(os.path.join(RACINE, "main.py"), default_timeout=30).run()
    assert not app.exception
    assert len(app.text_input) == 5 and len(app.selectbox) == 1
    app.button(key="exemple_courant").click().run()
    app.button(key="predire").click().run()
    assert not app.exception and len(app.success) == 1
    contenu = chemin.read_text(encoding="utf-8")
    app.text_input(key="champ_Air temperature [K]").set_value("").run()
    app.button(key="predire").click().run()
    assert not app.exception and len(app.error) >= 1
    assert not app.success and chemin.read_text(encoding="utf-8") == contenu


def test_interface_panne_et_valeur_hors_intervalle(tmp_path, monkeypatch):
    """L'autre profil est classé panne; une température non numérique ou hors bornes est refusée."""
    monkeypatch.setenv("ATELIER_HISTORIQUE", str(tmp_path / "historique.csv"))
    app = AppTest.from_file(os.path.join(RACINE, "main.py"), default_timeout=30).run()
    app.button(key="exemple_panne").click().run()
    app.button(key="predire").click().run()
    assert not app.exception and len(app.warning) == 1
    for valeur in ["abc", "900"]:
        app.text_input(key="champ_Air temperature [K]").set_value(valeur).run()
        app.button(key="predire").click().run()
        assert not app.exception and len(app.error) >= 1


def test_interface_modele_absent(tmp_path, monkeypatch):
    """L'absence du modèle n'affiche pas de traceback ni ne déclenche un entraînement."""
    monkeypatch.setenv("ATELIER_MODELES", str(tmp_path))
    app = AppTest.from_file(os.path.join(RACINE, "main.py"), default_timeout=30).run()
    assert not app.exception and len(app.error) == 1

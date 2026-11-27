"""Tests d'intégration de l'artefact et de la séparation entraînement/test."""
import json
import os
import shutil
import numpy as np
import pandas as pd
import pytest
from sklearn.metrics import f1_score, confusion_matrix
from sklearn.model_selection import train_test_split

from src.chemins import DOSSIER_MODELES, DOSSIER_RAPPORTS, CSV_DONNEES
from src.donnees import JeuDeDonnees, CARACTERISTIQUES, CIBLE
from src.entrainement import creer_pipeline, agreger_importances, evaluer, entrainer
from src.exceptions import ModeleError, DonneeInvalideError
from src.fichiers import lire_json
from src.modele import Modele


@pytest.fixture
def modele():
    """Charge l'artefact livré, sans l'entraîner dans les tests de prédiction."""
    m = Modele()
    m.charger()
    return m


def test_prediction_et_conversion(modele):
    """Les nombres saisis comme textes donnent le même résultat que les nombres."""
    valeurs = modele.metadonnees["exemples"]["courant"]
    p = modele.predire(valeurs)
    q = modele.predire({k: str(v) for k, v in valeurs.items()})
    assert p.classe == q.classe == 0
    assert p.score_panne == pytest.approx(q.score_panne)
    assert 0 <= p.score_panne <= 1
    assert "panne" in str(p)
    assert modele.predire(modele.metadonnees["exemples"]["panne"]).classe == 1


def test_prediction_invalide_ou_non_chargee(modele):
    """Un modèle non chargé et un formulaire vide échouent de manière contrôlée."""
    with pytest.raises(ModeleError, match="chargé"):
        Modele().predire({})
    with pytest.raises(DonneeInvalideError):
        modele.predire({})


def test_artefact_absent_et_altere(tmp_path):
    """La suppression ou la modification du modèle est détectée avant joblib.load."""
    with pytest.raises(ModeleError):
        Modele(str(tmp_path)).charger()
    shutil.copy(os.path.join(DOSSIER_MODELES, "metadonnees.json"), tmp_path)
    (tmp_path / "modele.joblib").write_bytes(b"corrompu")
    with pytest.raises(ModeleError, match="correspondent"):
        Modele(str(tmp_path)).charger()


def test_partition_disjointe_et_reproductible():
    """Aucune ligne du test n'est utilisée dans l'ajustement; la graine redonne les mêmes indices."""
    partition = lire_json(os.path.join(DOSSIER_RAPPORTS, "partition.json"))
    train, test = set(partition["train"]), set(partition["test"])
    assert not train & test and len(train) == 8000 and len(test) == 2000
    assert train | test == set(range(10000))
    table = JeuDeDonnees(CSV_DONNEES).charger()
    a, b = train_test_split(table, test_size=0.2, random_state=42, stratify=table[CIBLE])
    assert a.index.tolist() == partition["train"] and b.index.tolist() == partition["test"]


def test_metriques_recalculees_depuis_predictions(modele):
    """Le rapport correspond aux 2 000 vraies prédictions de test, pas à des valeurs saisies à la main."""
    with open(os.path.join(DOSSIER_RAPPORTS, "predictions_test.csv"), encoding="utf-8") as fichier:
        sorties = pd.read_csv(fichier)
    meta = modele.metadonnees
    indices = sorties["index_source"].tolist()
    partition = lire_json(os.path.join(DOSSIER_RAPPORTS, "partition.json"))
    assert sorted(indices) == sorted(partition["test"])
    observations = JeuDeDonnees(CSV_DONNEES).charger()
    np.testing.assert_array_equal(sorties["reel"], observations.loc[indices, CIBLE])
    assert len(sorties) == meta["partition"]["test"]
    assert f1_score(sorties.reel, sorties.predit) == pytest.approx(meta["metriques"]["f1"])
    assert confusion_matrix(sorties.reel, sorties.predit).tolist() == meta["metriques"]["confusion"]
    assert meta["reference"]["f1"] == 0
    assert sum(meta["importances"].values()) == pytest.approx(1)


def test_entrainement_pipeline_sur_donnees_connues():
    """La préparation s'ajuste dans le pipeline; aucun indicateur de panne n'est une entrée."""
    table = JeuDeDonnees(CSV_DONNEES).charger().iloc[:800]
    pipeline = creer_pipeline()
    pipeline.fit(table[CARACTERISTIQUES], table[CIBLE])
    predictions = pipeline.predict(table[CARACTERISTIQUES].iloc[:10])
    assert predictions.shape == (10,)
    assert set(pipeline.feature_names_in_) == set(CARACTERISTIQUES)
    assert sum(agreger_importances(pipeline).values()) == pytest.approx(1)
    assert evaluer(np.array([0, 1]), np.array([0, 1]))["f1"] == pytest.approx(1)


def test_entrainement_reproduit_les_predictions(tmp_path, modele):
    """Un entraînement neuf redonne les sorties du test, avec les mêmes données et paramètres."""
    rapports = str(tmp_path / "rapports")
    meta = entrainer(CSV_DONNEES, str(tmp_path / "modeles"), rapports)
    assert meta["metriques"]["f1"] == pytest.approx(modele.metadonnees["metriques"]["f1"])
    with open(os.path.join(rapports, "predictions_test.csv"), encoding="utf-8") as f:
        nouveau = pd.read_csv(f)
    with open(os.path.join(DOSSIER_RAPPORTS, "predictions_test.csv"), encoding="utf-8") as f:
        livre = pd.read_csv(f)
    pd.testing.assert_frame_equal(nouveau, livre)


@pytest.mark.parametrize("cle", ["variables", "metriques", "exemples", "bilan"])
def test_metadonnees_incompletes(tmp_path, cle):
    """Une clé manquante est signalée au chargement, avant toute construction de l'interface."""
    shutil.copy(os.path.join(DOSSIER_MODELES, "modele.joblib"), tmp_path)
    meta = lire_json(os.path.join(DOSSIER_MODELES, "metadonnees.json"))
    del meta[cle]
    (tmp_path / "metadonnees.json").write_text(json.dumps(meta), encoding="utf-8")
    with pytest.raises(ModeleError):
        Modele(str(tmp_path)).charger()

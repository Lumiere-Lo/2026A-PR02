"""Entraînement explicite : l'interface ne lance jamais ce module."""
import os
import platform
from typing import Any

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from src.chemins import CSV_DONNEES, DOSSIER_MODELES, DOSSIER_RAPPORTS
from src.donnees import JeuDeDonnees, CARACTERISTIQUES, CATEGORIE, NUMERIQUES, CIBLE, decrire_variables
from src.exceptions import DonneeInvalideError, FichierProjetError
from src.fichiers import ecrire_json, empreinte
from src.graphiques import figure_exploration, figure_confusion
from src.metriques import f1_numpy

GRAINE = 42


def creer_pipeline() -> Pipeline:
    """Renvoie un encodeur et une forêt non entraînés; paramètres fixés avant l'évaluation."""
    preparation = ColumnTransformer([
        ("categorie", OneHotEncoder(handle_unknown="error", sparse_output=False), [CATEGORIE]),
        ("nombres", "passthrough", NUMERIQUES),
    ])
    foret = RandomForestClassifier(n_estimators=160, max_depth=8, min_samples_leaf=2,
                                  class_weight="balanced_subsample", random_state=GRAINE, n_jobs=1)
    return Pipeline([("preparation", preparation), ("foret", foret)])


def evaluer(reel: np.ndarray, predit: np.ndarray) -> dict[str, Any]:
    """Reçoit deux séries binaires alignées; renvoie métriques et confusion, refuse un F1 invalide."""
    return {"f1": f1_numpy(reel, predit),
            "exactitude": float(accuracy_score(reel, predit)),
            "precision": float(precision_score(reel, predit, zero_division=0)),
            "rappel": float(recall_score(reel, predit, zero_division=0)),
            "confusion": confusion_matrix(reel, predit, labels=[0, 1]).tolist()}


def agreger_importances(pipeline: Pipeline) -> dict[str, float]:
    """Regroupe les trois indicatrices de Type; attend un pipeline déjà ajusté."""
    encodeur = pipeline.named_steps["preparation"].named_transformers_["categorie"]
    nb_categories = len(encodeur.categories_[0])
    valeurs = pipeline.named_steps["foret"].feature_importances_
    resultat = {CATEGORIE: float(valeurs[:nb_categories].sum())}
    resultat.update({nom: float(v) for nom, v in zip(NUMERIQUES, valeurs[nb_categories:])})
    return resultat


def exemples_demo(table: pd.DataFrame, pipeline: Pipeline) -> dict[str, dict[str, Any]]:
    """Choisit deux observations d'entraînement pour la démo; ne consulte pas le test."""
    predictions = pipeline.predict(table[CARACTERISTIQUES])
    exemples = {}
    for classe, cle in [(0, "courant"), (1, "panne")]:
        candidats = table.loc[(table[CIBLE] == classe) & (predictions == classe)]
        if candidats.empty:
            raise DonneeInvalideError("Aucun exemple de démonstration disponible pour une classe.")
        ligne = candidats.iloc[0][CARACTERISTIQUES]
        exemples[cle] = {nom: str(ligne[nom]) if nom == CATEGORIE else float(ligne[nom])
                         for nom in CARACTERISTIQUES}
    return exemples


def entrainer(chemin_csv: str = CSV_DONNEES, dossier_modeles: str = DOSSIER_MODELES,
              dossier_rapports: str = DOSSIER_RAPPORTS) -> dict[str, Any]:
    """Entraîne puis sauvegarde; renvoie les métadonnées, lève une erreur projet si données/fichiers invalides."""
    jeu = JeuDeDonnees(chemin_csv)
    table = jeu.charger()
    if not 500 <= len(table) <= 50000 or table[CIBLE].nunique() != 2:
        raise DonneeInvalideError("Il faut 500 à 50 000 lignes et les deux classes.")
    train, test = train_test_split(table, test_size=0.2, random_state=GRAINE, stratify=table[CIBLE])
    x_train, y_train = train[CARACTERISTIQUES], train[CIBLE]
    x_test, y_test = test[CARACTERISTIQUES], test[CIBLE]
    pipeline = creer_pipeline()
    pipeline.fit(x_train, y_train)
    reference = DummyClassifier(strategy="most_frequent").fit(x_train, y_train)
    predictions = pipeline.predict(x_test)
    metriques = evaluer(y_test.to_numpy(), predictions)
    meta = {
        "schema_version": 1, "nom": "ATELIER", "cible": CIBLE,
        "colonnes": CARACTERISTIQUES, "variables": decrire_variables(x_train),
        "classes": {"0": "Aucune panne simulée détectée", "1": "Profil de panne simulée détecté"},
        "modele": "Forêt aléatoire", "graine": GRAINE,
        "parametres": {"n_estimators": 160, "max_depth": 8, "min_samples_leaf": 2,
                        "class_weight": "balanced_subsample"},
        "metriques": metriques,
        "reference": evaluer(y_test.to_numpy(), reference.predict(x_test)),
        "partition": {"entrainement": len(train), "test": len(test),
                      "pannes_test": int(y_test.sum()), "stratifiee": True},
        "versions": {"python": platform.python_version(), "sklearn": sklearn.__version__,
                     "numpy": np.__version__, "pandas": pd.__version__},
        "bilan": jeu.bilan, "importances": agreger_importances(pipeline),
        "exemples": exemples_demo(train, pipeline), "donnees_sha256": empreinte(chemin_csv),
        "limites": ["Données synthétiques : aucune validation sur des machines réelles.",
                    "Test aléatoire issu de la même série : ce score ne mesure pas une prévision future.",
                    "Le score de panne est non calibré; ce n'est pas une probabilité réelle garantie.",
                    "Des pannes restent imprévisibles et des fausses alertes sont possibles."],
    }
    try:
        os.makedirs(dossier_modeles, exist_ok=True)
        os.makedirs(dossier_rapports, exist_ok=True)
        modele_path = os.path.join(dossier_modeles, "modele.joblib")
        with open(modele_path, "wb") as fichier:
            joblib.dump(pipeline, fichier, compress=3)
        meta["modele_sha256"] = empreinte(modele_path)
        figure_exploration(table).savefig(os.path.join(dossier_rapports, "exploration.png"), dpi=170)
        figure_confusion(metriques["confusion"]).savefig(os.path.join(dossier_rapports, "confusion.png"), dpi=170)
        with open(os.path.join(dossier_rapports, "predictions_test.csv"), "w", encoding="utf-8", newline="") as fichier:
            pd.DataFrame({"index_source": test.index, "reel": y_test.to_numpy(),
                          "predit": predictions}).to_csv(fichier, index=False)
    except OSError as erreur:
        raise FichierProjetError("Impossible d'enregistrer le modèle ou les figures.") from erreur
    ecrire_json(os.path.join(dossier_modeles, "metadonnees.json"), meta)
    ecrire_json(os.path.join(dossier_rapports, "partition.json"),
                {"train": train.index.tolist(), "test": test.index.tolist()})
    return meta

# Correspondance avec l'énoncé du Projet 2

Les chemins ci-dessous permettent de retrouver le code, les résultats et les documents associés à chaque exigence.

| Exigence | Réalisation et preuve |
|---|---|
| Domaine et problème concret | Classification de profils de panne simulée; README et décision A |
| CSV de 500 à 50 000 lignes, au moins 5 entrées | AI4I : 10 000 lignes, 5 mesures et 1 catégorie; `donnees/ai4i2020.csv` |
| Cible, licence, absence de données personnelles | `Machine failure`, données synthétiques CC BY 4.0; `donnees/SOURCE.md` |
| pandas, types, valeurs manquantes, nettoyage, atypiques | `JeuDeDonnees.charger`, bilan dans les métadonnées; justification de conservation des atypiques dans le README |
| Exploration enregistrée | `rapports/exploration.png` : répartition des classes et couple/vitesse |
| Modèle simple et métrique justifiée | Forêt aléatoire, F1 de la classe rare; `src/entrainement.py` et README |
| Séparation reproductible, référence et absence de fuite | Graine 42, stratification 80/20, DummyClassifier; exclusions des cibles auxiliaires, pipeline ajusté sur train; tests des indices disjoints |
| Évaluation réservée au test | F1, précision, rappel, exactitude et confusion; `rapports/predictions_test.csv` |
| Modèle et métadonnées persistés | `modeles/modele.joblib`, `modeles/metadonnees.json` : noms, catégories, bornes, résultats et empreintes |
| Interface locale et maquette | `main.py`, `src/interface.py`, `docs/maquette.svg`; voir la validation D dans [la fiche de décisions](../DECISIONS.md) |
| Champs créés à partir du JSON | Boucle sur les descriptions de variables; textes numériques et choix catégoriel |
| Vide, non numérique et hors plage | `VariableNumerique.valider` et tests paramétrés; messages sans traceback attendu |
| Prédiction et score compréhensibles | Deux libellés français; score explicitement non calibré |
| Graphique intégré, titre, axes, légende | Importances globales Matplotlib dans Prédiction; confusion dans Modèle et données |
| Historique sauvegardé et consultable | `Historique`, CSV local, onglet et export; tests de persistance et d'erreurs |
| os, vérifications de fichiers et with | `src/chemins.py`, `src/fichiers.py`, lecture CSV, modèle et historique |
| Au moins quatre modules et main.py | Modules métier séparés, répertoriés dans le README |
| Fonctions documentées et annotées | Docstrings et annotations dans les modules de l'application; tests séparés |
| Fonction avancée expliquée | Lambda de tri dans `figure_importances`; décorateur de cache Streamlit expliqué dans le README |
| Exceptions précises et personnalisées | `ProjetError` et trois sous-classes; `raise` et interceptions ciblées |
| Au moins huit tests, cas limites, raises et approx | 50 cas pytest, six fichiers de tests; AppTest pour les comportements de l'interface |
| Couverture mesurée et annoncée | 90,5 % lignes et branches sur la logique; périmètre et exclusions dans `pyproject.toml` et README |
| requirements.txt et CI à chaque push | Dépendances fixées; `.github/workflows/tests.yml`; [exécutions de Tests Python](https://github.com/Lumiere-Lo/2026A-PR02/actions/workflows/tests.yml) |
| Au moins trois classes avec état et constructeurs | Variable, sous-classes, JeuDeDonnees, Modele, Historique, Application |
| Abstraction, deux sous-classes, redéfinition | Variable/VariableNumerique/VariableCategorielle, ABC, abstractmethod, super et valider |
| Composition et méthode spéciale | Application utilise Modele et Historique; Modele possède ses variables; `__str__` |
| NumPy vectorisé | `f1_numpy`; masques et comparaison à scikit-learn |
| Au moins deux graphiques | Exploration, importances et matrice de confusion |
| Trois documentations officielles minimum | Liens pandas, scikit-learn et Streamlit dans le README |
| Fiche de décisions et journal IA | [Fiche de décisions](../DECISIONS.md) et [journal des vérifications](../JOURNAL_IA.md), y compris les corrections apportées après essai |
| Présentation et plan B | [PowerPoint de quatre diapositives](Projet_2_Presentation.pptx), [déroulé de cinq minutes](PRESENTATION.md), [quatre captures réelles](captures/) et [PDF des résultats](DEMO_SECOURS.pdf) |

## Remise

L’énoncé demande de déposer sur Moodle le [lien du dépôt public](https://github.com/Lumiere-Lo/2026A-PR02). Les validations pédagogiques sont consignées dans [DECISIONS.md](../DECISIONS.md). Le [journal d’utilisation de l’IA](../JOURNAL_IA.md) décrit notamment la vérification du 26 novembre sur un clone neuf.

Les comptes du binôme sont `Lumiere-Lo` et `Wassim1107`. GitHub confirme que `Wassim1107` dispose du droit d’écriture.

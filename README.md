# ATELIER — Profils de panne simulée

Projet 2 · INF1007 · Automne 2026

[![Tests Python](https://github.com/Lumiere-Lo/2026A-PR02/actions/workflows/tests.yml/badge.svg)](https://github.com/Lumiere-Lo/2026A-PR02/actions/workflows/tests.yml)

Une application Python locale : saisir cinq mesures et une catégorie de produit, obtenir une classification et un score de panne, puis consulter ses essais. Elle utilise un modèle déjà entraîné sur **10 000 observations synthétiques**. Elle ne prédit pas le délai avant une panne et ne doit pas guider la maintenance d'une vraie machine.

Le jeu de données et le modèle entraîné sont inclus. Les [commandes de lancement](#installer-et-lancer) dépendent du système utilisé.

## Installer et lancer

Python **3.12** et Git sont recommandés. Le modèle sauvegardé nécessite la version de scikit-learn fixée dans `requirements.txt`.

```bash
git clone https://github.com/Lumiere-Lo/2026A-PR02.git
cd 2026A-PR02
```

Sous Windows avec PowerShell, utiliser le lanceur `py` et le Python de l'environnement.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run main.py
```

Sous macOS ou Linux avec Python 3.12 installé, lancer les commandes suivantes.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run main.py
```

Ouvrir l'adresse locale affichée par Streamlit, généralement `http://localhost:8501`. Pour arrêter l'application, utiliser `Ctrl+C` dans le terminal.

Pour les commandes de test et de reproduction plus bas, `python` désigne le Python de cet environnement. Sous PowerShell, utiliser `.\.venv\Scripts\python.exe` à sa place.

## Essayer l'application

1. Dans **Prédiction**, cliquer sur **Exemple courant**, puis **Prédire** : aucune panne simulée détectée, score d'environ **6,6 %**.
2. Cliquer sur **Exemple de panne**, puis **Prédire** : profil de panne simulée détecté, score d'environ **89,2 %**.
3. Remplacer une température par `abc`, puis cliquer sur **Prédire**. L'application indique que la saisie doit être numérique. L'historique contient toujours les deux essais valides.
4. Consulter **Historique** et exporter le CSV. **Modèle et données** présente la référence, les résultats et les limites.

Les champs proviennent du JSON du modèle. Les bornes sont inclusives et correspondent aux valeurs observées dans l'entraînement. Point et virgule décimale sont acceptés. La vitesse et l'usure exigent des entiers. Les températures sont en **kelvins**, le couple en **N·m**. Toute modification des champs efface le résultat précédent pour éviter de l'associer aux nouvelles saisies.

L'historique est créé dans `historique/predictions.csv` avec l'heure UTC et l'empreinte du modèle. Il reste local et est ignoré par Git. Une erreur d'écriture est signalée même si la prédiction a pu être calculée.

[PowerPoint pour l'oral](docs/Projet_2_Presentation.pptx) · [Captures de la démonstration](docs/captures) · [Déroulé de l'oral](docs/PRESENTATION.md)

Les captures montrent l'application en fonctionnement. Le [PDF de secours](docs/DEMO_SECOURS.pdf) détaille les résultats des deux profils. La [maquette](docs/maquette.svg) décrit l'interface proposée pour la validation D.

## Données et préparation

**AI4I 2020 Predictive Maintenance Dataset**, UCI Machine Learning Repository : [source et citation](https://doi.org/10.24432/C5HS5C). Données sous **CC BY 4.0**, sans données personnelles. Le CSV original de 522 048 octets est inclus sans modification; son attribution et son empreinte figurent dans [donnees/SOURCE.md](donnees/SOURCE.md).

| Rôle | Colonnes |
|---|---|
| Catégorie d'entrée | `Type` : L, M ou H, qualité du produit |
| Mesures d'entrée | `Air temperature [K]`, `Process temperature [K]`, `Rotational speed [rpm]`, `Torque [Nm]`, `Tool wear [min]` |
| Cible | `Machine failure` : 0 sans panne, 1 panne |
| Exclues | `UDI`, `Product ID` et les indicateurs de panne `TWF`, `HDF`, `PWF`, `OSF`, `RNF` |

Les identifiants ne décrivent pas les mesures utiles. Les cinq indicateurs de panne révèlent des événements liés à la cible : les utiliser comme entrées introduirait une fuite d'information.

Pandas vérifie les colonnes, convertit les nombres et examine les types, valeurs manquantes, doublons et valeurs atypiques. Le CSV livré contient **0 valeur manquante, 0 doublon complet et 0 ligne retirée**. Il contient 9 661 cas sans panne et 339 pannes. Les catégories réelles sont L=6 000, M=2 997, H=1 003.

La règle d'exploration de Tukey (1,5 × écart interquartile) signale 418 valeurs de vitesse et 69 valeurs de couple; elles sont **conservées**, car une observation extrême mais physiquement possible peut décrire une panne. Les autres mesures ne présentent pas de valeur atypique selon cette règle. Les lignes incomplètes ou non finies seraient retirées et comptabilisées; une catégorie, cible ou mesure physique incohérente provoque une erreur explicite. Aucune imputation n'est nécessaire ici.

![Répartition des classes et relation entre couple et vitesse](rapports/exploration.png)

## Modèle et résultats vérifiables

Un partage stratifié, graine **42**, réserve **8 000 lignes pour l'entraînement** et **2 000 pour le test**. `OneHotEncoder` transforme Type en indicatrices; un `Pipeline` ajuste cet encodage et la forêt uniquement sur l'entraînement. Les bornes et exemples de l'interface viennent aussi de l'entraînement.

Forêt aléatoire : 160 arbres, profondeur maximale 8, au moins 2 observations par feuille, pondération `balanced_subsample`. Les paramètres ont été fixés avant le premier résultat de test; le test n'a pas servi à rechercher les meilleurs paramètres. La référence `DummyClassifier(most_frequent)` prédit toujours l'absence de panne.

| Sur les 2 000 lignes de test | Référence constante | Forêt aléatoire |
|---|---:|---:|
| **F1 de la classe panne** | **0,0000** | **0,6456** |
| Précision panne | 0,0000 | 0,5667 |
| Rappel panne | 0,0000 | 0,7500 |
| Exactitude | 0,9660 | 0,9720 |

Le F1 est la métrique principale parce que l'exactitude seule masque la classe rare : la référence atteint 96,6 % en ratant toutes les pannes. Pour les 68 pannes du test, la forêt en retrouve **51**, en manque **17** et déclenche **39 fausses alertes**.

| Réel / prédit | Sans panne | Panne |
|---|---:|---:|
| Sans panne | 1 893 | 39 |
| Panne | 17 | 51 |

Les valeurs exactes sont dans `modeles/metadonnees.json`. Les indices train/test sont dans `rapports/partition.json`; les résultats ligne par ligne dans `rapports/predictions_test.csv`. Les tests recalculent le F1 et la confusion à partir de ces prédictions et vérifient qu'un nouvel entraînement reproduit les sorties.

**Limites :** données synthétiques, pas de validation industrielle; partage aléatoire d'une même série, pas de validation chronologique; score `predict_proba` non calibré; importances globales de la forêt, sans preuve causale ni explication exacte d'une prédiction individuelle. Les profils de démonstration proviennent de l'entraînement et ne constituent pas une évaluation indépendante.

## Organisation du code

| Fichier ou dossier | Responsabilité |
|---|---|
| `main.py` | Point d'entrée de l'interface |
| `entrainer.py`, `src/entrainement.py` | Entraînement explicite, référence, évaluation et sauvegarde |
| `src/donnees.py` | Lecture pandas, contrôles et bilan de qualité |
| `src/variables.py` | Validation abstraite, numérique et catégorielle |
| `src/modele.py` | Chargement du modèle et création d'une `Prediction` |
| `src/historique.py` | Lecture et ajout des essais dans le CSV |
| `src/interface.py` | Interface Streamlit et composition des services |
| `src/metriques.py`, `src/graphiques.py` | F1 NumPy et figures Matplotlib |
| `src/chemins.py`, `src/fichiers.py`, `src/exceptions.py` | Chemins `os`, fichiers et erreurs du projet |
| `tests/` | Tests unitaires, intégration et interface |
| `modeles/`, `rapports/`, `docs/` | Modèle, preuves de calcul et supports de présentation |

```mermaid
classDiagram
    class Variable {
        <<abstract>>
        valider(saisie)
    }
    Variable <|-- VariableNumerique
    Variable <|-- VariableCategorielle
    Modele *-- Variable : contient
    Application *-- Modele : utilise
    Application *-- Historique : utilise
```

Les classes possèdent des constructeurs et des attributs protégés (`_nom`, `_pipeline`, etc.). `Variable` utilise `ABC` et `@abstractmethod`; les deux sous-classes appellent `super().__init__` et redéfinissent `valider`. `valider_formulaire` appelle cette méthode sans choisir lui-même le type : c'est le polymorphisme. Les propriétés exposent certains attributs sans affectation directe. `Prediction.__str__` et `Variable.__str__` donnent une représentation lisible. `Application` compose le modèle et l'historique; `Modele` contient ses validateurs.

Les exceptions `DonneeInvalideError`, `FichierProjetError` et `ModeleError` dérivent de `ProjetError`. Les contrôles utilisent `raise`, puis l'interface intercepte les erreurs prévues pour afficher un message. Les fichiers sont ouverts avec `with`; les chemins utilisent `os.path` et leur existence est vérifiée avant lecture. Seul le modèle fourni et de confiance doit être chargé : un fichier joblib inconnu n'est pas une entrée utilisateur autorisée.

**Outil de fonctions avancé :** dans `figure_importances`, `sorted(..., key=lambda element: element[1])` utilise une fonction anonyme pour trier les couples nom/importance selon leur valeur. `@st.cache_resource` conserve aussi le modèle entre les réaffichages; la date de modification des artefacts invalide ce cache.

**Calcul vectorisé :** `f1_numpy` crée des masques NumPy pour TP, FP et FN, puis calcule `2*TP / (2*TP + FP + FN)`, sans boucle sur les observations. Le dénominateur nul donne 0. Le résultat est comparé à scikit-learn avec `pytest.approx`.

## Tests et reproduction

```bash
python -m coverage run -m pytest -q
python -m coverage report
```

Résultat local vérifié dans un environnement Python 3.12 vierge : **50 tests réussis** et **90,5 % de couverture combinant lignes et branches** sur la logique de `src/`. `src/interface.py` et `src/__init__.py` sont exclus de cette mesure. L'interface possède ses propres tests AppTest; ce pourcentage ne représente donc pas toute l'application.

Les tests couvrent notamment : saisies normales et aux bornes; vide, texte, NaN, infini et entier fractionnaire; `pytest.raises` et `pytest.approx`; absence ou corruption de fichiers; historique persistant; séparation disjointe; métriques recalculées; réentraînement reproductible; profils de démonstration; saisie invalide sans ajout à l'historique; effacement d'un résultat périmé; modèle absent sans traceback utilisateur.

La CI [Tests Python](https://github.com/Lumiere-Lo/2026A-PR02/actions/workflows/tests.yml) exécute les tests sur Python 3.12 à chaque push et pull request. Son badge indique l'état effectivement observé par GitHub; un succès local ne remplace pas le contrôle du dernier commit distant.

Pour régénérer les artefacts, depuis la racine :

```bash
python entrainer.py
```

Cette commande remplace volontairement les fichiers de `modeles/` et les rapports d'entraînement. L'application ne l'exécute jamais automatiquement. Après un changement du modèle, régénérer également le support de secours :

```bash
python -m pip install -r requirements-docs.txt
python scripts/generer_plan_b.py
```

Le générateur recalcule les deux exemples, vérifie une saisie invalide et un historique temporaire, puis écrit le PDF, `rapports/demo_verifiee.json` et `rapports/importances.png`.

## Documents et travail du binôme

Le binôme utilise les comptes GitHub `Lumiere-Lo` et `Wassim1107`.

- [DECISIONS.md](DECISIONS.md) : choix, alternatives et validations pédagogiques à consigner.
- [JOURNAL_IA.md](JOURNAL_IA.md) : recours important à l'IA, vérifications et décisions modifiées.
- [Grille de conformité](docs/CONFORMITE.md) : emplacement de chaque exigence et éléments restant à faire.
- [Présentation](docs/PRESENTATION.md) et [support de secours](docs/DEMO_SECOURS.pdf).

La [fiche de décisions](DECISIONS.md) indique encore « À faire » pour les validations A, B, C et D. Les deux membres y consignent les réponses reçues de l'auxiliaire et leurs dates réelles. L'historique Git doit refléter les contributions de chacun. Le journal d'IA documente le travail de préparation assisté.

## Références officielles

- [UCI — AI4I 2020 et licence du jeu](https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset)
- [pandas — read_csv](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html)
- [scikit-learn — train_test_split](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.train_test_split.html)
- [scikit-learn — RandomForestClassifier](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html)
- [scikit-learn — OneHotEncoder](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.OneHotEncoder.html)
- [Streamlit — text_input](https://docs.streamlit.io/develop/api-reference/widgets/st.text_input)
- [Streamlit — pyplot](https://docs.streamlit.io/develop/api-reference/charts/st.pyplot)
- [Streamlit — AppTest](https://docs.streamlit.io/develop/api-reference/app-testing/st.testing.v1.apptest)

Les pages en ligne peuvent décrire des versions plus récentes; le comportement de ce projet est vérifié avec les versions fixées dans `requirements.txt`.

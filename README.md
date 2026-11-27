# ATELIER — Profils de panne simulée

Projet 2 · INF1007 · Automne 2026

[![Tests Python](https://github.com/Lumiere-Lo/2026A-PR02/actions/workflows/tests.yml/badge.svg)](https://github.com/Lumiere-Lo/2026A-PR02/actions/workflows/tests.yml)

ATELIER classe un profil de machine à partir de cinq mesures et du type de produit. Par exemple, on peut entrer la température, le couple et l’usure d’un outil, puis voir si la forêt aléatoire signale une panne. L’application affiche aussi le score du modèle et garde les essais dans un historique local.

Le jeu AI4I contient **10 000 observations synthétiques**. La forêt a appris sur **8 000** d’entre elles. Les **2 000** autres ont servi à vérifier ses prédictions. Le modèle et les données sont inclus dans le dépôt. L’application tourne sur l’ordinateur et sert à étudier ces pannes simulées.

## Installer et lancer

Le projet utilise Python **3.12**. La version de scikit-learn qui permet de charger le modèle est fixée dans `requirements.txt`.

Avec le ZIP de la remise, extraire le dossier `2026A-PR02` et l’ouvrir dans VS Code. Le terminal doit se trouver dans le dossier qui contient `main.py` et `requirements.txt`.

Pour obtenir le même projet avec Git, utiliser les deux commandes suivantes.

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

1. Dans **Prédiction**, choisir **Exemple courant**, puis **Prédire**. Le modèle classe ce profil « Aucune panne simulée détectée » et lui donne un score de panne de **6,6 %**.
2. Refaire l’essai avec **Exemple de panne**. Le score passe à **89,2 %** et le modèle signale une panne.
3. Entrer `abc` à la place de la température et cliquer sur **Prédire**. Un message indique quel champ corriger. Cet essai ne crée aucune ligne dans l’historique.
4. Ouvrir **Historique** pour consulter ou exporter les essais. L’onglet **Modèle et données** affiche la matrice de confusion sur les 2 000 observations de test.

Le score de panne concerne la saisie affichée. Quant à la fiabilité du modèle, on la mesure sur les 2 000 observations de test ci-dessous. Un score de 6,6 % ne permet pas d’annoncer une probabilité de panne réelle dans l’atelier.

Les champs utilisent les bornes observées à l’entraînement et enregistrées dans `modeles/metadonnees.json`. Les deux bornes sont incluses. Pour la température de l’air, on peut écrire `300,5` ou `300.5`. La vitesse et l’usure exigent des entiers. Les températures sont en **kelvins** et le couple en **N·m**. Modifier un champ efface le résultat précédent.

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

Le numéro de ligne et l’identifiant de produit permettent de retrouver une observation. Ils sont exclus des entrées. Les cinq colonnes de types de panne donneraient au modèle une partie de la réponse qu’il doit trouver.

À la lecture du CSV, pandas retrouve **9 661 observations sans panne et 339 avec panne**. Les trois catégories contiennent 6 000 produits L, 2 997 M et 1 003 H. Le fichier livré ne contient ni valeur manquante ni ligne entièrement dupliquée. Les 10 000 lignes sont conservées.

La règle de Tukey (1,5 fois l’écart interquartile) signale 418 vitesses et 69 couples atypiques. Ces mesures restent plausibles. Les retirer aurait risqué d’effacer des conditions de panne. Le détail des contrôles et les types de colonnes figurent dans [les métadonnées](modeles/metadonnees.json).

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

Pour vérifier une prédiction, ouvrir [les résultats du test](rapports/predictions_test.csv). `index_source` donne la position de la ligne dans le CSV d’origine (comptée à partir de 0, en excluant l’en-tête). `reel` est la réponse du jeu de données et `predit` la réponse de la forêt. Les [indices de séparation](rapports/partition.json) indiquent quelles lignes ont servi à l’entraînement et au test. Les tests automatisés recalculent le F1 et la matrice de confusion et vérifient qu’un nouvel entraînement redonne les mêmes prédictions.

**Limites.** L’évaluation porte sur un partage aléatoire du même jeu synthétique. Elle ne mesure pas les performances sur une autre machine ni sur des relevés futurs. Les exemples de l’interface viennent de l’entraînement. Le graphique d’importance décrit l’ensemble de la forêt et le score individuel reste non calibré.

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

Quand on clique sur **Prédire**, `Application` recueille les saisies et `Modele.predire` appelle `valider_formulaire`. Chaque champ répond à `valider` à sa façon. Une vitesse doit être entière et dans les bornes, alors qu’un type doit appartenir aux catégories L, M ou H. En cas d’erreur, l’interface affiche le nom du champ. Si les valeurs sont valides, la forêt les classe et `Historique.ajouter` enregistre le résultat.

`Variable` est la classe abstraite commune aux deux types de champs. `Modele` contient les validateurs et `Application` utilise le modèle et l’historique. `Prediction.__str__` transforme la classe prédite en libellé lisible.

**Fonctions avancées.** Dans `figure_importances`, `sorted(..., key=lambda element: element[1])` classe les couples (variable, importance) d’après leur deuxième valeur. Les barres du graphique suivent donc l’ordre des importances. Le modèle est gardé en mémoire entre les affichages avec `@st.cache_resource`.

**Calcul NumPy.** `f1_numpy` compte les vrais positifs, faux positifs et faux négatifs avec trois masques. Sur le test, cela donne `2 × 51 / (2 × 51 + 39 + 17)`, soit **0,6456**. Un test compare le résultat à celui de scikit-learn avec `pytest.approx`.

## Tests et reproduction

```bash
python -m coverage run -m pytest -q
python -m coverage report
```

Sous Python 3.12, **50 tests passent**. La couverture de la logique de `src/` est de **90,5 %** (lignes et branches). La configuration exclut `src/interface.py` et `src/__init__.py` de ce calcul. Les parcours de l’interface sont testés séparément avec AppTest.

Les tests couvrent entre autres les bornes de saisie, la virgule décimale, les fichiers absents, les deux profils de démonstration et la sauvegarde de l’historique. Ils vérifient aussi que les lignes d’entraînement et de test sont disjointes et qu’un nouvel entraînement reproduit les prédictions livrées. [Exécutions GitHub Actions](https://github.com/Lumiere-Lo/2026A-PR02/actions/workflows/tests.yml)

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

## Documents du projet

Le binôme est formé de `Lumiere-Lo` et `Wassim1107`.

- [Fiche de décisions et validations](DECISIONS.md)
- [Journal d’utilisation de l’IA](JOURNAL_IA.md)
- [Correspondance avec les exigences de l’énoncé](docs/CONFORMITE.md)
- [Présentation](docs/Projet_2_Presentation.pptx) et [support de démonstration](docs/DEMO_SECOURS.pdf)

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

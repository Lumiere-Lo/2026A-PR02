# Correspondance avec l'énoncé du Projet 2

Cette grille distingue les livrables techniques préparés des validations et contributions humaines. Elle ne remplace pas l'évaluation de l'auxiliaire.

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
| Interface locale et maquette | `main.py`, `src/interface.py`, `docs/maquette.svg`; Streamlit doit être approuvé par l'auxiliaire |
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
| requirements.txt et CI à chaque push | Dépendances fixées; `.github/workflows/tests.yml`; le dernier commit doit être vert sur GitHub |
| Au moins trois classes avec état et constructeurs | Variable, sous-classes, JeuDeDonnees, Modele, Historique, Application |
| Abstraction, deux sous-classes, redéfinition | Variable/VariableNumerique/VariableCategorielle, ABC, abstractmethod, super et valider |
| Composition et méthode spéciale | Application utilise Modele et Historique; Modele possède ses variables; `__str__` |
| NumPy vectorisé | `f1_numpy`; masques et comparaison à scikit-learn |
| Au moins deux graphiques | Exploration, importances et matrice de confusion |
| Trois documentations officielles minimum | Liens pandas, scikit-learn et Streamlit dans le README |
| Fiche de décisions et journal IA | [Fiche de décisions](../DECISIONS.md) et [journal des vérifications](../JOURNAL_IA.md), y compris les corrections apportées après essai |
| Présentation et plan B | [PowerPoint de quatre diapositives](Projet_2_Presentation.pptx), [déroulé de cinq minutes](PRESENTATION.md), [quatre captures réelles](captures/) et [PDF des résultats](DEMO_SECOURS.pdf) |

## Étapes qui demandent le vrai binôme

1. **Obtenir et consigner les validations A, B, C et D.** L'énoncé demande C avant l'entraînement et D avant le codage. La préparation actuelle n'a pas ces validations; présenter cette situation à l'auxiliaire et appliquer ses demandes, sans antidater d'accord.
2. **Documenter la collaboration Git.** `Wassim1107` a été invité le 18 novembre 2026. GitHub confirme que ce compte dispose du droit d'écriture sur le dépôt. L'historique doit refléter le travail réalisé par chaque membre.
3. **Répéter sur l'ordinateur de présentation.** Les deux profils, trois saisies invalides et le téléchargement du CSV ont été vérifiés dans Chromium à partir d'une installation neuve sous Linux. Les [captures de secours](captures/) sont prêtes. Sur le PC Windows prévu pour l'oral, vérifier le lancement, la projection des diapositives et le passage au navigateur.
4. **Répéter l'oral et comprendre le code.** Prévoir 5 minutes de présentation et 5 minutes de questions, avec une participation équilibrée. Le journal indique clairement l'assistance IA.
5. **Contrôler la remise effective.** Vérifier le dépôt public, l'accès des membres, la CI verte sur le dernier commit et transmettre le lien selon les consignes du cours.

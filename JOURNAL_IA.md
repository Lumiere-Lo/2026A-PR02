# Journal d'utilisation de l'IA

## 11 novembre 2026

ChatGPT / Codex a servi à produire la première version du code, des tests et de la documentation à partir de l’énoncé.

| Outil | Ce qui a été demandé | Réponse / proposition reçue | Vérification faite | Décision |
|---|---|---|---|---|
| ChatGPT / Codex | Lire l'énoncé et construire le projet complet | Application de classification de pannes avec six entrées, POO, tests, CI et documentation | Lecture des 8 pages; correspondance des exigences dans `docs/CONFORMITE.md` | Gardé; validations de l'auxiliaire laissées explicitement à faire |
| ChatGPT / Codex | Choisir un jeu tabulaire redistribuable | AI4I 2020, annoncé à 10 000 lignes | Page officielle UCI et licence; téléchargement du CSV original; comptage avec pandas, SHA-256 et contrôle des types | Gardé; jeu synthétique clairement annoncé |
| ChatGPT / Codex | Définir les colonnes d'entrée | Examiner les colonnes disponibles et ne pas manquer des informations utiles | La table UCI identifie aussi TWF/HDF/PWF/OSF/RNF comme cibles de panne; elles révèlent l'événement à prédire. Tests de `test_donnees.py` sur leur exclusion | **Modifié : seuls Type et les cinq capteurs restent des entrées; les indicateurs de panne et identifiants sont exclus** |
| ChatGPT / Codex | Résumer le jeu de données | S'appuyer sur la description du dépôt UCI | La prose UCI donne une répartition théorique de qualités; le CSV donne réellement L=6 000, M=2 997, H=1 003. Aucune valeur manquante ni doublon complet détecté | Modifié : rapport fondé sur les comptages réels du CSV |
| ChatGPT / Codex | Choisir la métrique | Comparer le modèle à la classe majoritaire | 339 pannes seulement; le classifieur trivial obtient 96,6 % d'exactitude sur le test, mais F1=0. La forêt obtient F1=0,64557 | Gardé : F1 principal et confusion explicite; performance modeste annoncée sans la gonfler |
| ChatGPT / Codex | Calculer le F1 avec NumPy | Masques booléens pour TP, FP et FN, sans boucle Python | Exemple calculé à la main : TP=2, FP=0, FN=1 → F1=0,8; comparaison à `sklearn.metrics.f1_score` et cas sans positif avec pytest.approx | Gardé après tests indépendants |
| ChatGPT / Codex | Construire une interface sans plantage sur les saisies | Validateurs numériques et catégoriels séparés de Streamlit | Tests : vide, texte, virgule décimale, bornes incluses, valeurs hors intervalle, NaN, infini, booléen et entier fractionnaire; tests fonctionnels AppTest | Gardé; le résultat précédent est effacé quand les champs changent |
| ChatGPT / Codex | Afficher un pourcentage compréhensible | Utiliser `predict_proba` | Documentation RandomForestClassifier : agrégation de probabilités des arbres, sans calibration automatique; contexte synthétique | Modifié : intitulé « score de panne non calibré », sans promesse de probabilité réelle |
| ChatGPT / Codex | Rendre l'application reproductible | Pipeline sauvegardé et exigences de versions | Tests de rechargement, empreinte du modèle, partition disjointe, réentraînement dans un dossier temporaire et comparaison des prédictions de test | Gardé; l'interface ne déclenche jamais l'entraînement |
| ChatGPT / Codex | Préparer la remise et la présentation | README, fiche de décisions, plan de démonstration et Git | Comparaison avec le barème et essai de l’installation locale | À cette date, la relecture par les deux membres et les validations de l’auxiliaire restaient à confirmer. |

Les références de pandas, de scikit-learn et de Streamlit figurent dans le [README](README.md#références-officielles).

## Contrôle du 18 novembre 2026

| Outil | Ce qui a été demandé | Réponse / proposition reçue | Vérification faite | Décision |
|---|---|---|---|---|
| ChatGPT / Codex | Vérifier les chiffres et le PowerPoint | Comparer les diapositives à l'énoncé, aux données et au modèle livré | Les quatre diapositives ont été rendues et relues. Les 2 000 prédictions de test reproduisent les résultats annoncés, dont 51 pannes détectées, 17 manquées et 39 fausses alertes. | Conserver le diaporama et préciser dans le déroulé quand montrer le graphique Matplotlib original. |
| ChatGPT / Codex | Répéter la démonstration et vérifier le projet | Installer le projet, exécuter les tests et faire le parcours dans Chromium | Les 50 tests passent. Après plusieurs saisies, l'export pouvait renvoyer une erreur 404. Les deux prédictions étaient toujours présentes sur disque. Après correction, le CSV téléchargé contient exactement ces deux essais, y compris après redémarrage. | Traiter les réexécutions Streamlit en série et télécharger le CSV sans relancer l'application. Ajouter quatre captures réelles au plan de secours. |
| ChatGPT / Codex | Finaliser le déroulé pour les deux membres | Réutiliser les quatre diapositives, le texte oral et le guide de code | Comparaison du minutage avec l'énoncé, du texte avec les résultats et des axes du graphique avec `figure_exploration`. | Préciser qui fait chaque moitié de la démo et à quel moment montrer le graphique enregistré. |

## 26 novembre 2026 · Vérification de la remise

| Outil | Ce qui a été demandé | Réponse ou proposition | Vérification faite | Décision |
|---|---|---|---|---|
| ChatGPT / Codex | Relire la documentation et contrôler les chiffres avant la remise | L’introduction du README présentait les 10 000 observations comme des données d’entraînement. | Les indices de `rapports/partition.json` donnent deux groupes disjoints de 8 000 et 2 000 lignes. Les 2 000 réponses de test ont été comparées au CSV source. La matrice donne 51 pannes détectées, 17 pannes manquées et 39 fausses alertes. | Corriger l’introduction et ajouter au test du rapport la comparaison ligne par ligne de `reel` avec la cible à `index_source` dans les données d’origine. |
| ChatGPT / Codex | Vérifier ce qui se passe sur un clone neuf | Refaire l’installation Python 3.12 et le parcours utilisateur avec les dépendances du dépôt. | 50 tests réussis, couverture de la logique de 90,5 %. Dans Chromium, les deux profils ont donné 6,6 % et 89,2 %. Trois saisies invalides ont été refusées. Les deux graphiques étaient visibles et le CSV exporté contenait encore les deux essais après redémarrage. | Conserver le modèle livré et son interface. Documenter les résultats et les commandes vérifiées. |

## 27 novembre 2026 · Archive de remise

ChatGPT / Codex a aidé à relire les documents et à préparer le ZIP. La consigne affichée dans Moodle demande à la fois l’archive et le lien GitHub. Le README précise désormais comment lancer l’application après extraction.

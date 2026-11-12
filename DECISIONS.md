# Fiche de décisions - ATELIER

Version de travail préparée le 11 novembre 2026. Les validations pédagogiques ci-dessous **n'ont pas été obtenues par l'assistant**. Le binôme doit présenter les choix et inscrire la vraie date et la réponse de l'auxiliaire.

| Choix | Options envisagées | Choix retenu et justification | Validé par l'auxiliaire (date) |
|---|---|---|---|
| A - Domaine | Maintenance de machines, location de vélos, qualité du vin | Maintenance : lien direct avec l'informatique industrielle; une application peut classer une configuration de capteurs. Il s'agit d'un état simulé, pas d'un délai avant une panne. | À faire |
| B - Jeu | AI4I; jeu de vélos avec saison et météo; tables de vins à combiner pour disposer d'une catégorie naturelle | AI4I : CSV de 10 000 lignes, six entrées dont une catégorielle, cible binaire, licence CC BY 4.0 et aucune donnée personnelle. Le CSV a été réellement chargé et mesuré. Les autres pistes ont été comparées conceptuellement, sans entraînement. | À faire |
| C - Cible et métrique | Exactitude seule; F1 de la classe panne; rappel seul | Cible `Machine failure`; F1 principal, complété par précision, rappel, exactitude et confusion. Seulement 339 pannes : la classe majoritaire suffit déjà à une exactitude élevée. | À faire |
| C - Modèle | Régression logistique, arbre simple, forêt aléatoire | Une forêt de 160 arbres, profondeur 8, feuilles d'au moins 2 observations, pondération `balanced_subsample`. Elle représente des relations non linéaires sans apprentissage profond. Paramètres fixés avant le premier score de test; aucun réglage pour améliorer ce score après l'avoir vu. | À faire |
| Référence et séparation | Référence constante; utilisation de toutes les lignes; séparation entraînement/test | `DummyClassifier(most_frequent)`; séparation stratifiée 80/20, graine 42. L'encodage et le modèle s'ajustent sur l'entraînement uniquement. Le test reste séparé. Ce partage aléatoire ne valide pas une utilisation future chronologique. | À présenter |
| Entrées et nettoyage | Toutes les colonnes; suppression automatique des valeurs atypiques; sélection métier | Exclure `UDI`, `Product ID` et les cinq indicateurs de panne. Conserver les mesures atypiques mais possibles : elles peuvent décrire des pannes. Aucune ligne retirée dans le fichier livré. Bornes de saisie calculées sur l'entraînement. | À présenter |
| D - Interface | Tkinter; Streamlit | Streamlit en local : formulaires, graphiques Matplotlib, historique et export dans une seule application Python. La maquette initiale est dans `docs/maquette.svg`; faire approuver cette technologie. | À faire |
| POO et stockage | Validation dans les widgets; validation métier réutilisable | `Variable` abstraite, deux sous-classes qui redéfinissent `valider`; `Application` compose `Modele` et `Historique`. Modèle joblib et métadonnées JSON chargés sans réentraînement; historique CSV local ignoré par Git. | À présenter |
| Interprétation et limites | Présenter le pourcentage comme une confiance garantie; annoncer un score non calibré | Score de panne explicitement non calibré. Le graphique donne une importance globale et non une explication individuelle. L'outil ne pilote aucune machine réelle. | À présenter |

Les deux membres doivent relire ces décisions, les défendre avec leurs mots et consigner les changements réellement demandés lors des validations.

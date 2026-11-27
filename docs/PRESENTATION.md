# Présentation - 5 minutes d'exposé, puis 5 minutes de questions

Le déroulé prévoit les diapositives 1 et 2 pour `Lumiere-Lo` (A), puis les diapositives 3 et 4 pour `Wassim1107` (B). Le relais se fait à 2 min 30, entre les deux exemples dans l’application. [PowerPoint](Projet_2_Presentation.pptx)

| Temps | À l’oral | Contenu et action |
|---|---|---|
| 0:00-0:45 | Membre A | Sur la diapo 1, présenter le problème et les six entrées. Montrer le [graphique Matplotlib enregistré](../rapports/exploration.png) ouvert à l'avance. « À gauche, on compte 339 pannes sur 10 000 observations. À droite, chaque point représente une observation, avec la vitesse en abscisse et le couple en ordonnée. » |
| 0:45-1:45 | Membre A | Revenir à la diapo 2. Expliquer les 339 pannes sur 10 000, la séparation 8 000/2 000, la référence F1=0 et la forêt F1≈0,646. Sur le test, 51 pannes détectées, 17 manquées et 39 fausses alertes. |
| 1:45-2:30 | Membre A | Dans Prédiction : cliquer Exemple courant, puis Prédire. Montrer le score non calibré et le graphique d'importances globales. |
| 2:30-3:15 | Membre B | Cliquer Exemple de panne, puis Prédire. Remplacer une température par `abc`, puis Prédire : erreur claire. Montrer l'Historique et son export. |
| 3:15-4:15 | Membre B | Sur la diapo 3, suivre le clic depuis `interface.py` vers `modele.py`. Les deux sous-classes de `variables.py` redéfinissent `valider`. `historique.py` enregistre le résultat. Défendre l'exclusion des indicateurs de panne. |
| 4:15-5:00 | Membre B | Sur la diapo 4, expliquer que les relevés sont synthétiques et que le score est non calibré. Donner un exemple du journal d’IA. Les cinq colonnes qui indiquent le type de panne auraient révélé la réponse au modèle. Pour aller plus loin, l’évaluer sur des relevés ultérieurs. |

## Préparer la démo

1. Suivre les [commandes de lancement pour Windows, macOS ou Linux](../README.md#installer-et-lancer) avant l'exposé.
2. Ouvrir le PowerPoint, le graphique Matplotlib et l'onglet Prédiction.
3. Essayer les deux profils et la saisie invalide. Ne pas réentraîner pendant la présentation.
4. Garder les captures du navigateur ouvertes hors ligne en cas de panne de la démo. Dans l'ordre, elles montrent le [profil courant et son graphique](captures/01-courant.png), le [profil de panne](captures/02-panne.png), la [saisie invalide](captures/03-saisie-invalide.png) et les [deux essais enregistrés](captures/04-historique.png). Le [PDF de secours](DEMO_SECOURS.pdf) fournit le détail des calculs.

## Questions à savoir expliquer

- **Pourquoi pas seulement l'exactitude ?** La classe majoritaire obtient 96,6 % en ratant toutes les pannes du test.
- **Que veut dire F1=0,646 ?** Une combinaison de précision et de rappel sur la classe panne; ce n'est pas un pourcentage de bonnes réponses.
- **Que représentent les 39 fausses alertes ?** Dans le jeu de test, 39 observations ont une valeur réelle de 0 et la forêt a prédit 1.
- **Pourquoi exclure TWF, HDF, PWF, OSF, RNF ?** Ce sont des indications de panne, pas des mesures disponibles pour reconnaître le profil sans connaître déjà l'événement.
- **Pourquoi un pipeline ?** Le même encodage est ajusté sur l'entraînement puis réutilisé au test et dans l'application.
- **Où est le polymorphisme ?** `valider_formulaire` appelle `variable.valider(...)`; la bonne méthode est déterminée par la sous-classe.
- **Où est NumPy ?** Les masques du F1 comptent TP, FP et FN sans boucle Python.
- **Pourquoi garder les valeurs atypiques ?** Une panne peut justement correspondre à une mesure extrême mais physiquement possible.
- **Le graphique explique-t-il le cas courant ?** Non : il donne les importances globales de la forêt, pas une explication individuelle ou causale.
- **Où retrouve-t-on les vraies réponses ?** Dans `rapports/predictions_test.csv`, `reel` vient de la colonne `Machine failure` et `predit` vient du modèle. `index_source` permet de retrouver chaque observation dans le CSV d’origine.

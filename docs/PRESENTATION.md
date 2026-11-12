# Présentation - 5 minutes d'exposé, puis 5 minutes de questions

Les noms et le partage ci-dessous sont à décider par le vrai binôme. Les diapositives sont facultatives; la démonstration en direct reste obligatoire.

| Temps | Personne proposée | Contenu et action |
|---|---|---|
| 0:00-0:45 | Membre A | Montrer ATELIER : saisir six caractéristiques pour reconnaître un profil de panne simulée. Présenter AI4I, 10 000 lignes, 5 nombres et 1 catégorie, licence CC BY 4.0. |
| 0:45-1:45 | Membre A | Montrer `rapports/exploration.png` et l'onglet Modèle. Expliquer les 339 pannes, la séparation 8 000/2 000, la référence F1=0 et la forêt F1≈0,646. 51 pannes détectées, 17 manquées et 39 fausses alertes. |
| 1:45-2:30 | Membre A | Dans Prédiction : cliquer Exemple courant, puis Prédire. Montrer le score non calibré et le graphique d'importances globales. |
| 2:30-3:15 | Membre B | Cliquer Exemple de panne, puis Prédire. Remplacer une température par `abc`, puis Prédire : erreur claire. Montrer l'Historique et son export. |
| 3:15-4:15 | Membre B | Montrer le diagramme du README. Expliquer `Variable.valider` redéfinie dans deux sous-classes, et la composition de l'application. Défendre l'exclusion des indicateurs de panne. |
| 4:15-5:00 | Membre B | Limites : données synthétiques, partage aléatoire, score non calibré, importance non causale. Présenter les vérifications du journal d'IA et une amélioration : validation temporelle, puis éventuelle calibration sur un ensemble distinct. |

## Préparer la démo

1. Installer les dépendances et lancer `python -m streamlit run main.py` avant l'exposé.
2. Ouvrir les onglets du navigateur et `rapports/exploration.png`; fermer les autres applications inutiles.
3. Essayer les deux profils et la saisie invalide. Ne pas réentraîner pendant la présentation.
4. Ouvrir [DEMO_SECOURS.pdf](DEMO_SECOURS.pdf) hors ligne : deux profils, scores calculés, erreur de saisie, vérification de l'historique et graphique. Ce support statique n'est pas une capture de l'application et ne remplace pas la démonstration en direct. Le binôme peut le compléter par trois captures réelles sur son ordinateur : résultat courant, saisie invalide et historique.
5. Répéter avec un chronomètre et ajuster pour 5 minutes, sans lire tout le README.

## Questions à savoir expliquer

- **Pourquoi pas seulement l'exactitude ?** La classe majoritaire obtient 96,6 % en ratant toutes les pannes du test.
- **Que veut dire F1=0,646 ?** Une combinaison de précision et de rappel sur la classe panne; ce n'est pas un pourcentage de bonnes réponses.
- **Pourquoi 39 fausses alertes ?** La forêt pondère la classe rare; elle peut détecter davantage de pannes au prix de faux positifs. Nous n'avons pas choisi les paramètres après avoir cherché le meilleur score de test.
- **Pourquoi exclure TWF, HDF, PWF, OSF, RNF ?** Ce sont des indications de panne, pas des mesures disponibles pour reconnaître le profil sans connaître déjà l'événement.
- **Pourquoi un pipeline ?** Le même encodage est ajusté sur l'entraînement puis réutilisé au test et dans l'application.
- **Où est le polymorphisme ?** `valider_formulaire` appelle `variable.valider(...)`; la bonne méthode est déterminée par la sous-classe.
- **Où est NumPy ?** Les masques du F1 comptent TP, FP et FN sans boucle Python.
- **Pourquoi garder les valeurs atypiques ?** Une panne peut justement correspondre à une mesure extrême mais physiquement possible.
- **Le graphique explique-t-il le cas courant ?** Non : il donne les importances globales de la forêt, pas une explication individuelle ou causale.
- **Que reste-t-il à faire humainement ?** Les validations, le travail réel des deux membres, la relecture et l'oral; les notes du projet ne les remplacent pas.

"""Chemins indépendants du dossier depuis lequel le programme est lancé."""
import os

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_DONNEES = os.path.join(RACINE, "donnees", "ai4i2020.csv")
DOSSIER_MODELES = os.path.join(RACINE, "modeles")
DOSSIER_RAPPORTS = os.path.join(RACINE, "rapports")
FICHIER_HISTORIQUE = os.path.join(RACINE, "historique", "predictions.csv")

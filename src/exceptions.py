"""Exceptions prévues, traduites en messages lisibles par l'interface."""


class ProjetError(Exception):
    """Erreur attendue du projet, dont le message peut être affiché."""


class DonneeInvalideError(ProjetError):
    """Une valeur, une colonne ou une saisie ne respecte pas son contrat."""


class FichierProjetError(ProjetError):
    """Un fichier nécessaire est absent, illisible ou impossible à écrire."""


class ModeleError(ProjetError):
    """Le modèle ou ses métadonnées sont absents, incohérents ou invalides."""

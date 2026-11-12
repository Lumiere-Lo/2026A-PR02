"""Commande explicite et reproductible : python entrainer.py."""
import sys
from src.entrainement import entrainer
from src.exceptions import ProjetError


def main() -> int:
    """Entraîne le modèle, affiche ses scores; renvoie 1 si une erreur prévue survient."""
    try:
        meta = entrainer()
    except ProjetError as erreur:
        print(f"Entraînement impossible : {erreur}", file=sys.stderr)
        return 1
    print(f"F1 modèle : {meta['metriques']['f1']:.4f}")
    print(f"F1 référence : {meta['reference']['f1']:.4f}")
    print(f"Confusion : {meta['metriques']['confusion']}")
    print("Modèle, métadonnées et graphiques enregistrés.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

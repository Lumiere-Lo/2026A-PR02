"""Génère un plan B statique à partir de vrais appels au modèle, sans simuler une capture UI."""
import html
import os
import sys
import tempfile
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

from src.chemins import RACINE
from src.exceptions import DonneeInvalideError
from src.fichiers import ecrire_json
from src.graphiques import figure_importances
from src.historique import Historique
from src.modele import Modele

NAVY, PURPLE, MUTED = "#17263F", "#7042D9", "#53647A"
W, H, M = 612, 792, 38
FONT, BOLD = "Helvetica", "Helvetica-Bold"
FONT_ROOT = "/usr/share/fonts/truetype/dejavu"
if os.path.isfile(os.path.join(FONT_ROOT, "DejaVuSans.ttf")):
    FONT, BOLD = "PlanSans", "PlanBold"
    pdfmetrics.registerFont(TTFont(FONT, os.path.join(FONT_ROOT, "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont(BOLD, os.path.join(FONT_ROOT, "DejaVuSans-Bold.ttf")))


def texte(c: canvas.Canvas, contenu: str, y: float, taille: float = 10,
          gras: bool = False, couleur: str = NAVY, largeur: float = W - 2 * M,
          x: float = M) -> float:
    """Dessine un paragraphe échappé; renvoie sa borne basse, sans découper les mots manuellement."""
    p = Paragraph(html.escape(contenu), ParagraphStyle("p", fontName=BOLD if gras else FONT,
        fontSize=taille, leading=taille * 1.35, textColor=HexColor(couleur)))
    p.wrap(largeur, 1000)
    p.drawOn(c, x, y - p.height)
    return y - p.height


def entete(c: canvas.Canvas, sous_titre: str, page: int) -> None:
    """Dessine l'en-tête et le pied d'une page du support de secours."""
    c.setFillColor(HexColor(NAVY)); c.rect(0, H-97, W, 97, fill=1, stroke=0)
    texte(c, "ATELIER", H-26, 27, True, "#FFFFFF")
    texte(c, sous_titre, H-67, 10, False, "#DCD3FF")
    texte(c, "INF1007 · Plan B statique · données synthétiques", 25, 8, couleur=MUTED)
    c.setFillColor(HexColor(MUTED)); c.setFont(FONT, 8)
    c.drawRightString(W-M, 14, f"{page} / 2")


def generer() -> None:
    """Produit PDF et preuve JSON depuis l'artefact livré; propage une erreur si celui-ci est invalide."""
    modele = Modele(); modele.charger(); meta = modele.metadonnees
    courant = modele.predire(meta["exemples"]["courant"])
    panne = modele.predire(meta["exemples"]["panne"])
    invalides = dict(courant.valeurs); invalides["Air temperature [K]"] = "abc"
    try:
        modele.predire(invalides)
    except DonneeInvalideError as erreur:
        message = str(erreur)
    else:
        raise AssertionError("La saisie invalide aurait dû être rejetée.")
    with tempfile.TemporaryDirectory() as dossier:
        historique = Historique(os.path.join(dossier, "historique.csv"), meta["colonnes"])
        historique.ajouter(courant, meta["modele_sha256"])
        historique.ajouter(panne, meta["modele_sha256"])
        lignes = historique.lire()
    assert len(lignes) == 2 and courant.classe == 0 and panne.classe == 1
    preuve = {"modele_sha256": meta["modele_sha256"], "courant": courant.__dict__,
              "panne": panne.__dict__, "erreur_observee": message, "lignes_historique": len(lignes)}
    ecrire_json(os.path.join(RACINE, "rapports", "demo_verifiee.json"), preuve)
    image = os.path.join(RACINE, "rapports", "importances.png")
    figure_importances(meta["importances"]).savefig(image, dpi=170)
    destination = os.path.join(RACINE, "docs", "DEMO_SECOURS.pdf")
    c = canvas.Canvas(destination, pagesize=(W, H))
    c.setTitle("ATELIER - Démonstration de secours vérifiée")
    entete(c, "Deux profils, des résultats effectivement calculés", 1)
    y = texte(c, "Ce document est un support statique, pas une capture de l'interface. Les valeurs ci-dessous proviennent du modèle sauvegardé; elles servent de secours si la démo en direct est indisponible.", 676, 9.3, couleur=MUTED)-18
    y = texte(c, "Entrées des deux exemples", y, 13, True)-9
    headers = ["Mesure", "Exemple courant", "Exemple de panne"]
    positions = [M+8, 300, 438]
    c.setFillColor(HexColor("#EDE6FC")); c.rect(M, y-25, W-2*M, 25, fill=1, stroke=0)
    for nom, x in zip(headers, positions):
        texte(c, nom, y-6, 9, True, largeur=145, x=x)
    y -= 25
    for i, d in enumerate(meta["variables"]):
        c.setFillColor(HexColor("#F5F6FA" if i%2==0 else "#FFFFFF"))
        c.rect(M, y-26, W-2*M, 26, fill=1, stroke=0)
        valeurs = [d["libelle"], str(courant.valeurs[d["nom"]]), str(panne.valeurs[d["nom"]])]
        for valeur, x in zip(valeurs, positions):
            texte(c, valeur, y-6, 8.7, largeur=245 if x==positions[0] else 130, x=x)
        y -= 26
    y -= 17
    for resultat, titre, fond in [(courant, "Cas courant", "#E7F4F0"), (panne, "Cas de panne", "#FFF0E3")]:
        c.setFillColor(HexColor(fond)); c.roundRect(M, y-78, W-2*M, 78, 7, fill=1, stroke=0)
        texte(c, titre+" : "+str(resultat), y-10, 10.5, True, x=M+12, largeur=W-2*M-24)
        texte(c, f"Score de panne du modèle : {resultat.score_panne:.1%}", y-34, 12, True,
              couleur=PURPLE, x=M+12, largeur=W-2*M-24)
        texte(c, "Score non calibré : aucune probabilité réelle garantie.", y-57, 8.6,
              couleur=MUTED, x=M+12, largeur=W-2*M-24)
        y -= 92
    y = texte(c, "Saisie invalide", y, 12, True)-5
    y = texte(c, "Air = abc → "+message, y, 9.5)-11
    y = texte(c, "Historique vérifié", y, 12, True)-5
    y = texte(c, "Les deux prédictions valides sont écrites dans un CSV puis relues : 2 lignes. La saisie invalide n'ajoute aucune prédiction. Les tests fonctionnels vérifient également ce comportement dans l'application.", y, 9.3)
    assert y > 42, y
    c.showPage()
    entete(c, "Résultats, graphique et limites à expliquer", 2)
    y = texte(c, "Évaluation indépendante de l'entraînement", 675, 14, True)-7
    y = texte(c, "8 000 observations pour entraîner, 2 000 pour tester, graine 42 et séparation stratifiée. La référence prédit toujours l'absence de panne.", y, 10)-13
    met = meta["metriques"]
    y = texte(c, f"F1 : {met['f1']:.3f} contre 0,000 pour la référence", y, 16, True, PURPLE)-9
    y = texte(c, "51 pannes détectées · 17 pannes manquées · 39 fausses alertes", y, 11, True)-5
    y = texte(c, "Précision panne : 56,7 % · rappel panne : 75,0 % · exactitude : 97,2 %", y, 9.6)-12
    c.drawImage(image, M, y-275, width=W-2*M, height=275, preserveAspectRatio=True, anchor='c', mask='auto')
    y -= 285
    y = texte(c, "Le graphique décrit l'ensemble de la forêt. Il ne démontre ni une relation causale ni l'explication exacte d'une prédiction individuelle.", y, 9.4, couleur=MUTED)-17
    y = texte(c, "Trois limites essentielles", y, 12, True)-6
    for limite in meta["limites"][:3]:
        y = texte(c, "• "+limite, y, 9.4)-6
    y -= 6
    y = texte(c, "Source : AI4I 2020, UCI, doi.org/10.24432/C5HS5C · licence CC BY 4.0. Les résultats proviennent de l'artefact livré; les valeurs exactes figurent dans modeles/metadonnees.json et rapports/demo_verifiee.json.", y, 8.5, couleur=MUTED)
    assert y > 42, y
    c.save()
    print(destination)


if __name__ == "__main__":
    generer()

"""Interface Streamlit : les calculs et écritures sont délégués aux classes métier."""
import os
from typing import Any

import pandas as pd
import streamlit as st

from src.chemins import DOSSIER_MODELES, FICHIER_HISTORIQUE
from src.exceptions import DonneeInvalideError, FichierProjetError, ModeleError
from src.graphiques import figure_importances, figure_confusion
from src.historique import Historique
from src.modele import Modele, Prediction


@st.cache_resource
def charger_modele(dossier: str, version_fichiers: tuple[int, int]) -> Modele:
    """Charge une fois par version des fichiers; renvoie Modele ou propage ModeleError."""
    modele = Modele(dossier)
    modele.charger()
    return modele


def effacer_resultat() -> None:
    """Retire le résultat affiché quand une saisie change; aucune erreur prévue."""
    st.session_state.pop("prediction", None)
    st.session_state.pop("message_historique", None)


class Application:
    """Compose le modèle, ses variables et l'historique local de l'utilisateur."""

    def __init__(self, modele: Modele, historique: Historique) -> None:
        """Reçoit les services initialisés; mémorise leurs références pour construire l'écran."""
        self._modele = modele
        self._variables = modele.variables
        self._historique = historique
        self._meta = modele.metadonnees

    def charger_profil(self, nom: str) -> None:
        """Copie un exemple connu dans les champs; nom doit désigner un exemple des métadonnées."""
        valeurs = self._meta["exemples"][nom]
        for description in self._meta["variables"]:
            valeur = valeurs[description["nom"]]
            st.session_state["champ_" + description["nom"]] = self.formater(description, valeur)
        effacer_resultat()

    @staticmethod
    def formater(description: dict[str, Any], valeur: Any) -> str:
        """Renvoie la représentation d'un champ valide pour le widget, sans changer son unité."""
        if description["type"] == "categorielle":
            return str(valeur)
        return str(int(valeur)) if description["entier"] else f"{float(valeur):g}"

    def afficher(self) -> None:
        """Dessine l'application et traite les actions; les erreurs métier sont affichées sans traceback."""
        st.markdown("""
        <style>
        .block-container {max-width: 1240px; padding-top: 2rem;}
        h1 {letter-spacing: -0.045em; font-weight: 800 !important;}
        h2, h3 {letter-spacing: -0.02em;}
        div[data-testid="stMetricValue"] {font-size: 1.75rem;}
        button[kind="primary"] {min-height: 46px; border-radius: 10px;}
        .atelier-label {color:#7042D9; font-weight:700; font-size:12px; letter-spacing:0.14em;}
        </style>
        <div class="atelier-label">DONNÉES · MACHINES · APPRENTISSAGE</div>
        """, unsafe_allow_html=True)
        st.title("ATELIER")
        st.write("Saisis cinq mesures et choisis la qualité du produit pour explorer un profil de panne simulée.")
        st.caption("Exercice pédagogique sur des données synthétiques. Aucune décision de maintenance réelle.")
        m = self._meta["metriques"]
        for colonne, titre, valeur in zip(st.columns(4),
                ["Observations", "Variables d'entrée", "F1 sur le test", "Pannes retrouvées"],
                [f"{self._meta['bilan']['lignes_conservees']:,}".replace(",", " "),
                 str(len(self._variables)), f"{m['f1']:.3f}", f"{m['rappel']:.0%}"]):
            colonne.metric(titre, valeur)
        prediction, historique, modele = st.tabs(["Prédiction", "Historique", "Modèle et données"])
        with prediction:
            self.afficher_prediction()
        with historique:
            self.afficher_historique()
        with modele:
            self.afficher_modele()

    def afficher_prediction(self) -> None:
        """Construit les champs depuis le JSON; délègue validation et prédiction au modèle."""
        gauche, droite = st.columns([1.05, 1], gap="large")
        with gauche, st.container(border=True):
            st.subheader("Configuration de la machine")
            st.caption("Charge un exemple ou modifie les mesures. Les unités sont indiquées sur chaque champ.")
            a, b = st.columns(2)
            a.button("Exemple courant", on_click=self.charger_profil, args=("courant",),
                     key="exemple_courant", width="stretch")
            b.button("Exemple de panne", on_click=self.charger_profil, args=("panne",),
                     key="exemple_panne", width="stretch")
            saisies = {}
            colonnes = st.columns(2)
            for i, d in enumerate(self._meta["variables"]):
                cle = "champ_" + d["nom"]
                if cle not in st.session_state:
                    st.session_state[cle] = self.formater(d, d["defaut"])
                with colonnes[i % 2]:
                    if d["type"] == "categorielle":
                        saisies[d["nom"]] = st.selectbox(d["libelle"], d["choix"], key=cle,
                                                         help=d["aide"], on_change=effacer_resultat)
                    else:
                        plage = f"{d['minimum']:g} à {d['maximum']:g}"
                        saisies[d["nom"]] = st.text_input(d["libelle"], key=cle,
                            help=f"{d['aide']} {plage}. Point ou virgule décimale acceptés.",
                            on_change=effacer_resultat)
                        st.caption(plage + (" · entier" if d["entier"] else ""))
            if st.button("Prédire", type="primary", key="predire", width="stretch"):
                self.calculer(saisies)
            st.caption("K = kelvins. Exemple : 300 K ≈ 26,9 °C. Ne pas saisir des °C dans un champ en K.")
        with droite:
            with st.container(border=True):
                st.subheader("Résultat")
                resultat = st.session_state.get("prediction")
                if resultat is None:
                    st.info("Renseigne les mesures, puis clique sur Prédire.")
                else:
                    self.afficher_resultat(resultat)
            with st.container(border=True):
                st.pyplot(figure_importances(self._meta["importances"]), width="stretch")
                st.caption("Importance globale dans la forêt : ce graphique n'explique pas à lui seul la prédiction de ce cas.")

    def calculer(self, saisies: dict[str, Any]) -> None:
        """Prédit puis ajoute l'historique; affiche les erreurs précises sans arrêter l'application."""
        effacer_resultat()
        try:
            prediction = self._modele.predire(saisies)
        except DonneeInvalideError as erreur:
            for message in str(erreur).splitlines():
                st.error(message)
            return
        except ModeleError as erreur:
            st.error(str(erreur))
            return
        st.session_state["prediction"] = prediction
        try:
            self._historique.ajouter(prediction, self._meta["modele_sha256"])
            st.session_state["message_historique"] = "Prédiction ajoutée à l'historique local."
        except FichierProjetError as erreur:
            st.session_state["message_historique"] = str(erreur)

    @staticmethod
    def afficher_resultat(prediction: Prediction) -> None:
        """Affiche le dernier résultat valide; le score est présenté comme non calibré."""
        if prediction.classe:
            st.warning(str(prediction))
        else:
            st.success(str(prediction))
        st.metric("Score de panne du modèle", f"{prediction.score_panne:.1%}")
        st.progress(prediction.score_panne)
        st.caption("Score non calibré : ce pourcentage n'est ni une certitude, ni une probabilité réelle garantie.")
        st.caption(st.session_state.get("message_historique", ""))

    def afficher_historique(self) -> None:
        """Lit l'historique à chaque affichage; une erreur de fichier devient un message utilisateur."""
        st.subheader("Tes essais, conservés localement")
        st.caption("Une ligne par clic réussi sur Prédire. L'heure est enregistrée en UTC.")
        try:
            lignes = self._historique.lire()
        except FichierProjetError as erreur:
            st.error(str(erreur))
            return
        if not lignes:
            st.info("Aucune prédiction enregistrée pour le moment.")
            return
        table = pd.DataFrame(lignes).iloc[::-1]
        vue = table.drop(columns=["modele_sha256"]).rename(columns={
            "date_utc": "Date (UTC)", "classe": "Panne (0/1)", "score_panne": "Score de panne"})
        st.dataframe(vue, hide_index=True, width="stretch")
        st.download_button(
            "Exporter l'historique CSV",
            data=table.to_csv(index=False).encode("utf-8-sig"),
            file_name="historique_atelier.csv", mime="text/csv", on_click="ignore",
        )

    def afficher_modele(self) -> None:
        """Présente la référence, l'évaluation tenue à part et les limites pertinentes."""
        st.subheader("Une évaluation sur des données mises de côté")
        partition = self._meta["partition"]
        st.write(f"Le modèle utilise {partition['entrainement']:,} observations d'entraînement. "
                 f"Les {partition['test']:,} autres servent uniquement à l'évaluation.".replace(",", " "))
        gauche, droite = st.columns(2, gap="large")
        with gauche:
            lignes = []
            for nom, cle in [("Forêt aléatoire", "metriques"), ("Toujours sans panne", "reference")]:
                m = self._meta[cle]
                lignes.append({"Méthode": nom, "F1 panne": m["f1"], "Précision panne": m["precision"],
                               "Rappel panne": m["rappel"], "Exactitude": m["exactitude"]})
            st.dataframe(pd.DataFrame(lignes).round(3), hide_index=True, width="stretch")
            st.write("Le F1 combine précision et rappel de la classe panne. L'exactitude seule masque le déséquilibre des classes.")
            for limite in self._meta["limites"]:
                st.caption("• " + limite)
            st.markdown("Données : [AI4I 2020, UCI](https://doi.org/10.24432/C5HS5C) · licence CC BY 4.0.")
        with droite:
            st.pyplot(figure_confusion(self._meta["metriques"]["confusion"]), width="stretch")


def lancer_application() -> None:
    """Configure la page et charge les services; affiche une erreur si les artefacts sont absents."""
    st.set_page_config(page_title="ATELIER · Profils de panne", page_icon="⚙️", layout="wide")
    dossier = os.environ.get("ATELIER_MODELES", DOSSIER_MODELES)
    chemin_historique = os.environ.get("ATELIER_HISTORIQUE", FICHIER_HISTORIQUE)
    try:
        dates = tuple(os.stat(os.path.join(dossier, nom)).st_mtime_ns
                      for nom in ["modele.joblib", "metadonnees.json"])
        modele = charger_modele(dossier, dates)
    except (ModeleError, OSError) as erreur:
        st.error(f"Application indisponible : {erreur}")
        st.info("Vérifie les fichiers de modeles/ et installe requirements.txt. Au besoin : python entrainer.py.")
        return
    historique = Historique(chemin_historique, modele.metadonnees["colonnes"])
    Application(modele, historique).afficher()

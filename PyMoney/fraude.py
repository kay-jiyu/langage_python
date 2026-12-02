# """Règles simples et explicables de détection de transactions atypiques."""

import pandas as pd

from config import (
    SEUIL_NUIT, HEURE_DEBUT_NUIT, HEURE_FIN_NUIT,
    SEUIL_RAFALE, FENETRE_RAFALE_MINUTES, MULTIPLICATEUR_INHABITUEL,
)


def _preparer(df):
    resultat = df.copy()
    resultat["date"] = pd.to_datetime(resultat["date"], errors="coerce")
    resultat["montant"] = pd.to_numeric(resultat["montant"], errors="coerce").fillna(0)
    if "numero" not in resultat:
        resultat["numero"] = ""
    return resultat


def regle_nuit(df):
    resultat = _preparer(df)
    heures = resultat["date"].dt.hour
    periode_nuit = (heures >= HEURE_DEBUT_NUIT) | (heures < HEURE_FIN_NUIT)
    resultat["alerte_nuit"] = periode_nuit & (resultat["montant"] >= SEUIL_NUIT)
    return resultat


def regle_rafale(df):
    resultat = _preparer(df)
    resultat["alerte_rafale"] = False
    for _, indices in resultat.dropna(subset=["date"]).groupby("numero").groups.items():
        groupe = resultat.loc[indices].sort_values("date")
        dates = groupe["date"].tolist()
        for position, date_tx in enumerate(dates):
            debut = date_tx - pd.Timedelta(minutes=FENETRE_RAFALE_MINUTES)
            nombre = sum(debut < autre <= date_tx for autre in dates)
            if nombre >= SEUIL_RAFALE:
                resultat.loc[groupe.index[position], "alerte_rafale"] = True
    return resultat


def regle_inhabituel(df):
    resultat = _preparer(df)
    resultat["alerte_inhabituel"] = False
    for _, indices in resultat.groupby("numero").groups.items():
        montants = resultat.loc[indices, "montant"]
        mediane = montants.median()
        if mediane > 0:
            resultat.loc[indices, "alerte_inhabituel"] = montants > mediane * MULTIPLICATEUR_INHABITUEL
    return resultat


def comptes_a_surveiller(df):
    resultat = regle_nuit(df)
    resultat = regle_rafale(resultat)
    resultat = regle_inhabituel(resultat)
    colonnes = ["alerte_nuit", "alerte_rafale", "alerte_inhabituel"]
    resultat["nombre_alertes"] = resultat[colonnes].sum(axis=1)
    suspects = resultat[resultat["nombre_alertes"] > 0]
    if suspects.empty:
        return pd.DataFrame(columns=["numero", "nombre_alertes", *colonnes])
    classement = suspects.groupby("numero").agg(
        nombre_alertes=("nombre_alertes", "sum"),
        alerte_nuit=("alerte_nuit", "sum"),
        alerte_rafale=("alerte_rafale", "sum"),
        alerte_inhabituel=("alerte_inhabituel", "sum"),
    ).reset_index()
    return classement.sort_values("nombre_alertes", ascending=False).reset_index(drop=True)

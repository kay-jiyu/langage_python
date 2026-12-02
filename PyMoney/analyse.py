# """Nettoyage et analyse des transactions avec Pandas."""

import pandas as pd

COLONNES = ["date", "numero", "titulaire", "type", "montant", "frais", "contrepartie"]
TYPES_VALIDES = {"depot", "retrait", "transfert", "reception", "paiement"}


def charger_transactions(chemin):
    try:
        df = pd.read_csv(chemin, sep=None, engine="python", dtype={"numero": "string"})
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=COLONNES)
    df.columns = [str(col).strip().lower() for col in df.columns]
    for colonne in COLONNES:
        if colonne not in df.columns:
            df[colonne] = "" if colonne in {"titulaire", "contrepartie", "numero", "type", "date"} else 0
    df = df[COLONNES].copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["numero"] = df["numero"].astype("string").str.strip()
    df["titulaire"] = df["titulaire"].fillna("Inconnu").astype(str).str.strip()
    df["type"] = df["type"].fillna("").astype(str).str.strip().str.lower()
    df["contrepartie"] = df["contrepartie"].fillna("").astype(str).str.strip()
    df["montant"] = pd.to_numeric(df["montant"], errors="coerce")
    df["frais"] = pd.to_numeric(df["frais"], errors="coerce").fillna(0)
    df = df.dropna(subset=["date", "numero", "montant"])
    df = df[df["type"].isin(TYPES_VALIDES)]
    df = df.drop_duplicates().sort_values("date").reset_index(drop=True)
    return df


def statistiques_globales(df):
    if df.empty:
        return {"nombre_operations": 0, "volume_total": 0, "frais_totaux": 0,
                "montant_median": 0, "heure_pointe": None}
    heures = df["date"].dt.hour.value_counts()
    return {
        "nombre_operations": int(len(df)),
        "volume_total": float(df["montant"].sum()),
        "frais_totaux": float(df["frais"].sum()),
        "montant_median": float(df["montant"].median()),
        "heure_pointe": int(heures.idxmax()),
    }


def statistiques_compte(df, numero):
    compte = df[df["numero"].astype(str) == str(numero)]
    if compte.empty:
        raise ValueError("Ce compte ne possède aucune transaction.")
    return {
        "nombre_operations": int(len(compte)),
        "volume_total": float(compte["montant"].sum()),
        "frais_totaux": float(compte["frais"].sum()),
        "montant_median": float(compte["montant"].median()),
        "repartition_par_type": compte["type"].value_counts().to_dict(),
    }


if __name__ == "__main__":
    from stockage import exporter_csv
    from stockage import charger_comptes
    comptes = charger_comptes("comptes.json")
    exporter_csv(comptes, "transactions.csv")
    donnees = charger_transactions("transactions.csv")
    print("--- Statistiques globales ---")
    for cle, valeur in statistiques_globales(donnees).items():
        print(f"{cle} : {valeur}")

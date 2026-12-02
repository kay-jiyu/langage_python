# """Rapport opérateur PyMoney v2.0."""

import os
import pandas as pd

from stockage import charger_comptes, exporter_csv
from analyse import charger_transactions, statistiques_globales
from fraude import regle_nuit, regle_rafale, regle_inhabituel, comptes_a_surveiller
from operations import masquer_numero, formater_montant


def produire_rapport(chemin_comptes="comptes.json", dossier="rapport"):
    os.makedirs(dossier, exist_ok=True)
    comptes = charger_comptes(chemin_comptes)
    chemin_csv = os.path.join(dossier, "transactions.csv")
    exporter_csv(comptes, chemin_csv)
    df = charger_transactions(chemin_csv)
    stats = statistiques_globales(df)

    print("\n========== RAPPORT PYMONEY v2.0 ==========")
    print("1. ACTIVITÉ")
    if not df.empty:
        print(f"Période : {df['date'].min()} → {df['date'].max()}")
    print(f"Transactions : {stats['nombre_operations']}")
    print(f"Volume total : {formater_montant(stats['volume_total'])}")
    print(f"Montant médian : {formater_montant(stats['montant_median'])}")

    print("\n2. REVENUS")
    print(f"Frais perçus : {formater_montant(stats['frais_totaux'])}")
    if not df.empty:
        for type_op, total in df.groupby("type")["frais"].sum().items():
            print(f"{type_op} : {formater_montant(total)}")

    print("\n3. USAGE")
    if df.empty:
        print("Aucune donnée disponible.")
    else:
        print(f"Heure de pointe : {stats['heure_pointe']} h")
        jours = df["date"].dt.day_name().value_counts()
        print(f"Jour le plus actif : {jours.idxmax()}")

    print("\n4. TOP COMPTES")
    if df.empty:
        print("Aucune transaction.")
    else:
        top = df.groupby(["numero", "titulaire"]).size().sort_values(ascending=False).head(5)
        for (numero, titulaire), nombre in top.items():
            print(f"{titulaire} ({masquer_numero(str(numero))}) : {nombre} transaction(s)")

    print("\n5. ALERTES")
    alerte_df = regle_nuit(df)
    alerte_df = regle_rafale(alerte_df)
    alerte_df = regle_inhabituel(alerte_df)
    colonnes_alertes = ["alerte_nuit", "alerte_rafale", "alerte_inhabituel"]
    alerte_df["nombre_alertes"] = alerte_df[colonnes_alertes].sum(axis=1)
    lignes = alerte_df[alerte_df["nombre_alertes"] > 0].copy()
    classement = comptes_a_surveiller(df)
    if classement.empty:
        print("Aucun compte à surveiller.")
    else:
        print(classement.to_string(index=False))
    chemin_alertes = os.path.join(dossier, "alertes.csv")
    lignes.to_csv(chemin_alertes, index=False, sep=";", encoding="utf-8-sig")
    print(f"\nExport des alertes : {chemin_alertes}")
    print("Graphiques ignorés conformément à la consigne.")
    return classement


if __name__ == "__main__":
    produire_rapport()

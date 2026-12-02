# """Chargement, sauvegarde JSON et export CSV."""

import csv
import json
import os
from copy import deepcopy

from donnees import comptes as COMPTES_DEPART

COLONNES_CSV = ["date", "numero", "titulaire", "type", "montant", "frais", "contrepartie"]


def charger_comptes(chemin):
    if not os.path.exists(chemin):
        return deepcopy(COMPTES_DEPART)
    try:
        with open(chemin, "r", encoding="utf-8") as fichier:
            donnees = json.load(fichier)
        if not isinstance(donnees, dict):
            raise ValueError("La racine JSON doit être un dictionnaire.")
        return donnees
    except (json.JSONDecodeError, OSError, ValueError) as erreur:
        sauvegarde = chemin + ".bak"
        try:
            os.replace(chemin, sauvegarde)
        except OSError:
            pass
        print(f"Avertissement : fichier de comptes illisible ({erreur}).")
        print(f"Les comptes de départ sont rechargés. Copie de secours : {sauvegarde}")
        return deepcopy(COMPTES_DEPART)


def sauvegarder_comptes(comptes, chemin):
    temporaire = chemin + ".tmp"
    with open(temporaire, "w", encoding="utf-8") as fichier:
        json.dump(comptes, fichier, indent=2, ensure_ascii=False)
    os.replace(temporaire, chemin)


def exporter_csv(comptes, chemin):
    lignes = []
    for numero, compte in comptes.items():
        for transaction in compte.get("historique", []):
            lignes.append({
                "date": transaction.get("date", ""),
                "numero": numero,
                "titulaire": compte.get("titulaire", ""),
                "type": transaction.get("type", ""),
                "montant": transaction.get("montant", 0),
                "frais": transaction.get("frais", 0),
                "contrepartie": transaction.get("contrepartie") or "",
            })
    with open(chemin, "w", newline="", encoding="utf-8-sig") as fichier:
        writer = csv.DictWriter(fichier, fieldnames=COLONNES_CSV, delimiter=";")
        writer.writeheader()
        writer.writerows(lignes)
    return len(lignes)

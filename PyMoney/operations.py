# """Opérations bancaires et règles métier de PyMoney."""

from copy import deepcopy
from datetime import datetime, date

from config import (
    MONTANT_MIN, SOLDE_MAX, PLAFOND_JOUR, TAUX_TRANSFERT, GRILLE_RETRAIT
)


def formater_montant(montant):
    return f"{montant:,.0f}".replace(",", " ") + " FCFA"


def masquer_numero(numero):
    if len(numero) <= 4:
        return "*" * len(numero)
    return numero[:2] + "*" * (len(numero) - 4) + numero[-2:]


def calculer_frais_retrait(montant):
    if montant < MONTANT_MIN:
        return None
    for borne, frais in GRILLE_RETRAIT:
        if montant <= borne:
            return frais
    return None


def calculer_frais_transfert(montant):
    return int(montant * TAUX_TRANSFERT)


def ajouter_historique(compte, type_op, montant, frais, contrepartie=None, date_operation=None):
    compte.setdefault("historique", []).append({
        "date": (date_operation or datetime.now()).isoformat(timespec="seconds"),
        "type": type_op,
        "montant": int(montant),
        "frais": int(frais),
        "contrepartie": contrepartie,
    })


def sorties_du_jour(compte, jour=None):
    jour = jour or date.today()
    total = 0
    for transaction in compte.get("historique", []):
        if transaction.get("type") not in {"retrait", "transfert"}:
            continue
        try:
            date_tx = datetime.fromisoformat(transaction["date"]).date()
        except (KeyError, TypeError, ValueError):
            continue
        if date_tx == jour:
            total += int(transaction.get("montant", 0))
    return total


def deposer(compte, montant):
    montant = _valider_montant(montant)
    if montant < MONTANT_MIN:
        raise ValueError(f"Le dépôt minimum est de {formater_montant(MONTANT_MIN)}.")
    if compte["solde"] + montant > SOLDE_MAX:
        raise ValueError("Le plafond du solde serait dépassé.")
    compte["solde"] += montant
    ajouter_historique(compte, "depot", montant, 0)
    return f"Dépôt de {formater_montant(montant)} effectué."


def retirer(compte, montant):
    montant = _valider_montant(montant)
    frais = calculer_frais_retrait(montant)
    if frais is None:
        raise ValueError("Montant de retrait invalide ou supérieur à 500 000 FCFA.")
    if sorties_du_jour(compte) + montant > PLAFOND_JOUR:
        raise ValueError("Plafond journalier de sorties atteint.")
    if compte["solde"] < montant + frais:
        raise ValueError("Solde insuffisant pour couvrir le montant et les frais.")
    compte["solde"] -= montant + frais
    ajouter_historique(compte, "retrait", montant, frais)
    return f"Retrait de {formater_montant(montant)} effectué (frais : {formater_montant(frais)})."


def envoyer(comptes, num_source, num_dest, montant):
    montant = _valider_montant(montant)
    if num_source not in comptes:
        raise ValueError("Compte expéditeur introuvable.")
    if num_dest not in comptes:
        raise ValueError("Destinataire introuvable.")
    if num_source == num_dest:
        raise ValueError("Impossible d'envoyer de l'argent à soi-même.")
    source, destination = comptes[num_source], comptes[num_dest]
    frais = calculer_frais_transfert(montant)
    if sorties_du_jour(source) + montant > PLAFOND_JOUR:
        raise ValueError("Plafond journalier de sorties atteint.")
    if source["solde"] < montant + frais:
        raise ValueError("Solde insuffisant pour couvrir le transfert et les frais.")
    if destination["solde"] + montant > SOLDE_MAX:
        raise ValueError("Le plafond du solde du destinataire serait dépassé.")
    # Les deux soldes sont modifiés uniquement après toutes les validations.
    source["solde"] -= montant + frais
    destination["solde"] += montant
    ajouter_historique(source, "transfert", montant, frais, destination["titulaire"])
    ajouter_historique(destination, "reception", montant, 0, source["titulaire"])
    return f"Transfert de {formater_montant(montant)} vers {destination['titulaire']} effectué (frais : {formater_montant(frais)})."


def afficher_historique(compte):
    historique = compte.get("historique", [])
    print("\n--- Historique ---")
    if not historique:
        print("Aucune transaction enregistrée.")
    total_frais = 0
    for index, transaction in enumerate(historique, start=1):
        total_frais += int(transaction.get("frais", 0))
        date_tx = transaction.get("date", "Date inconnue").replace("T", " ")
        contrepartie = transaction.get("contrepartie")
        suffixe = f" | Interlocuteur : {contrepartie}" if contrepartie else ""
        print(f"{index}. {date_tx} | {transaction.get('type', '?')} | "
              f"{formater_montant(transaction.get('montant', 0))} | "
              f"Frais : {formater_montant(transaction.get('frais', 0))}{suffixe}")
    print(f"Total des frais payés : {formater_montant(total_frais)}")



def afficher_recu(compte, type_op):
    """Affiche le reçu de la dernière opération validée."""
    transaction = compte.get("historique", [])[-1]
    print("\n" + "=" * 30)
    print("REÇU PYMONEY")
    print(f"Opération : {type_op}")
    print(f"Montant   : {formater_montant(transaction['montant'])}")
    print(f"Frais     : {formater_montant(transaction['frais'])}")
    print(f"Solde     : {formater_montant(compte['solde'])}")
    print("=" * 30)


def connexion(comptes):
    while True:
        numero = input("Numéro de compte : ").strip()
        if numero in comptes:
            print(f"Bienvenue {comptes[numero]['titulaire']} !")
            return numero
        print("Compte introuvable. Veuillez réessayer.")


def _valider_montant(montant):
    if isinstance(montant, bool) or not isinstance(montant, int):
        raise ValueError("Le montant doit être un nombre entier.")
    if montant < MONTANT_MIN:
        raise ValueError(f"Le montant minimum est de {formater_montant(MONTANT_MIN)}.")
    return montant


def copier_comptes_depart(comptes):
    """Retourne une copie indépendante des données initiales."""
    return deepcopy(comptes)

# """Point d'entrée de PyMoney."""

from config import FICHIER_COMPTES, FICHIER_EXPORT, MONTANT_MIN
from stockage import charger_comptes, sauvegarder_comptes, exporter_csv
from operations import (
    connexion, deposer, retirer, envoyer, afficher_historique,
    formater_montant, masquer_numero, afficher_recu,
)
from analyse import charger_transactions, statistiques_compte


def lire_entier(message, minimum=MONTANT_MIN):
    while True:
        saisie = input(message).strip()
        try:
            valeur = int(saisie)
        except ValueError:
            print("Saisie invalide : veuillez entrer un nombre entier.")
            continue
        if valeur < minimum:
            print(f"Le montant minimum est de {formater_montant(minimum)}.")
            continue
        return valeur


def afficher_menu():
    print("\n1. Solde | 2. Dépôt | 3. Retrait | 4. Transfert")
    print("5. Historique | 6. Export CSV | 8. Mes statistiques | 0. Quitter")


def main():
    comptes = charger_comptes(FICHIER_COMPTES)
    print("=" * 34)
    print("          PyMoney v2.0")
    print("=" * 34)
    numero = connexion(comptes)
    compte = comptes[numero]

    while True:
        afficher_menu()
        choix = input("Votre choix : ").strip()
        try:
            if choix == "1":
                print(f"Solde de {compte['titulaire']} : {formater_montant(compte['solde'])}")
            elif choix == "2":
                montant = lire_entier("Montant du dépôt : ")
                print(deposer(compte, montant))
                afficher_recu(compte, "Dépôt")
                sauvegarder_comptes(comptes, FICHIER_COMPTES)
            elif choix == "3":
                montant = lire_entier("Montant du retrait : ")
                print(retirer(compte, montant))
                afficher_recu(compte, "Retrait")
                sauvegarder_comptes(comptes, FICHIER_COMPTES)
            elif choix == "4":
                destinataire = input("Numéro du destinataire : ").strip()
                montant = lire_entier("Montant du transfert : ")
                print(envoyer(comptes, numero, destinataire, montant))
                sauvegarder_comptes(comptes, FICHIER_COMPTES)
            elif choix == "5":
                afficher_historique(compte)
            elif choix == "6":
                nombre = exporter_csv(comptes, FICHIER_EXPORT)
                print(f"{nombre} transaction(s) exportée(s) dans {FICHIER_EXPORT}.")
            elif choix == "8":
                exporter_csv(comptes, FICHIER_EXPORT)
                df = charger_transactions(FICHIER_EXPORT)
                try:
                    stats = statistiques_compte(df, numero)
                except ValueError as erreur:
                    print(erreur)
                else:
                    print("--- Mes statistiques ---")
                    for cle, valeur in stats.items():
                        print(f"{cle} : {valeur}")
            elif choix == "0":
                sauvegarder_comptes(comptes, FICHIER_COMPTES)
                print(f"À bientôt {compte['titulaire']} !")
                break
            else:
                print("Choix invalide. Veuillez sélectionner une option du menu.")
        except ValueError as erreur:
            print(f"Opération refusée : {erreur}")
        except OSError as erreur:
            print(f"Erreur de sauvegarde ou de fichier : {erreur}")


if __name__ == "__main__":
    main()

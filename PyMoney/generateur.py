# """Générateur de fausses transactions pour les tests et démonstrations."""

import random
from datetime import datetime, timedelta

from operations import calculer_frais_retrait, calculer_frais_transfert, ajouter_historique

TYPES = ["depot", "retrait", "transfert"]
POIDS = [50, 35, 15]


def date_aleatoire(jours):
    maintenant = datetime.now().replace(hour=23, minute=59, second=59, microsecond=0)
    debut = maintenant - timedelta(days=max(1, jours))
    instant = debut + timedelta(seconds=random.randint(0, int((maintenant - debut).total_seconds())))
    return instant.isoformat(timespec="seconds")


def generer_transactions(comptes, n, jours=30, graine=None):
    if graine is not None:
        random.seed(graine)
    numeros = list(comptes)
    if not numeros:
        return 0
    for _ in range(n):
        numero = random.choice(numeros)
        type_op = random.choices(TYPES, weights=POIDS, k=1)[0]
        montant = random.randint(1, 5000) * 100
        if type_op == "retrait":
            frais = calculer_frais_retrait(montant)
            if frais is None:
                montant, frais = 500_000, 1_000
        elif type_op == "transfert":
            frais = calculer_frais_transfert(montant)
        else:
            frais = 0
        ajouter_historique(comptes[numero], type_op, montant, frais,
                           contrepartie="Compte de démonstration" if type_op == "transfert" else None,
                           date_operation=datetime.fromisoformat(date_aleatoire(jours)))
    return n


if __name__ == "__main__":
    from donnees import comptes
    from operations import afficher_historique
    nombre = generer_transactions(comptes, 20, jours=30, graine=42)
    print(f"{nombre} transactions de démonstration générées.")
    for compte in comptes.values():
        afficher_historique(compte)

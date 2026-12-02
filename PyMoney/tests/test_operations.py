import unittest
from copy import deepcopy

from donnees import comptes as COMPTES
from operations import deposer, retirer, envoyer, calculer_frais_retrait, sorties_du_jour
from config import SOLDE_MAX


class TestOperations(unittest.TestCase):
    def setUp(self):
        self.comptes = deepcopy(COMPTES)

    def test_depot_reussi(self):
        compte = self.comptes["0197123456"]
        deposer(compte, 5000)
        self.assertEqual(compte["solde"], 30000)
        self.assertEqual(len(compte["historique"]), 1)

    def test_plafond_solde(self):
        compte = self.comptes["0197123456"]
        compte["solde"] = SOLDE_MAX
        with self.assertRaises(ValueError):
            deposer(compte, 100)

    def test_retrait_frais(self):
        compte = self.comptes["0197123456"]
        retirer(compte, 12000)
        self.assertEqual(compte["solde"], 12850)

    def test_transfert(self):
        envoyer(self.comptes, "0197123456", "0166554433", 8000)
        self.assertEqual(self.comptes["0197123456"]["solde"], 16920)
        self.assertEqual(self.comptes["0166554433"]["solde"], 16000)

    def test_transfert_a_soi_meme(self):
        with self.assertRaises(ValueError):
            envoyer(self.comptes, "0197123456", "0197123456", 1000)

    def test_historique_absent_si_refus(self):
        compte = self.comptes["0197123456"]
        with self.assertRaises(ValueError):
            retirer(compte, 500000)
        self.assertEqual(compte["historique"], [])


if __name__ == "__main__":
    unittest.main()

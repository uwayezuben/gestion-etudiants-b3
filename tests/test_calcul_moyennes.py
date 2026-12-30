"""Tests unitaires de calcul des moyennes pondérées, statuts et mentions."""

import unittest

from application.models.note import (
    calculer_moyenne_generale,
    calculer_moyenne_ue,
    determiner_mention,
    determiner_statut_ue,
)


class TestCalculMoyennes(unittest.TestCase):
    def test_moyenne_ue_50_50(self) -> None:
        self.assertEqual(calculer_moyenne_ue(10.0, 14.0), 12.0)
        self.assertEqual(calculer_moyenne_ue(0.0, 20.0), 10.0)
        self.assertEqual(calculer_moyenne_ue(9.5, 10.0), 9.75)
        self.assertIsNone(calculer_moyenne_ue(12.0, None))
        self.assertIsNone(calculer_moyenne_ue(None, 15.0))
        self.assertIsNone(calculer_moyenne_ue(None, None))

    def test_statut_ue_seuil_10(self) -> None:
        self.assertEqual(determiner_statut_ue(10.0), "Validée")
        self.assertEqual(determiner_statut_ue(16.5), "Validée")
        self.assertEqual(determiner_statut_ue(9.99), "Non validée")
        self.assertEqual(determiner_statut_ue(None), "En attente")

    def test_moyenne_generale_ponderee_coefficients_valides(self) -> None:
        # GP (coeff 2): 15, MATH (coeff 3): 12, RES (coeff 3): 14, PROG (coeff 4): 17
        # Somme = 15*2 + 12*3 + 14*3 + 17*4 = 30 + 36 + 42 + 68 = 176 / 12 = 14.67
        moy = calculer_moyenne_generale([(15.0, 2.0), (12.0, 3.0), (14.0, 3.0), (17.0, 4.0)])
        self.assertEqual(moy, 14.67)

    def test_moyenne_generale_partielle_et_vide(self) -> None:
        # Ignore les UE non complètes (None)
        moy = calculer_moyenne_generale([(14.0, 2.0), (None, 3.0), (10.0, 3.0), (None, 4.0)])
        # (28 + 30) / 5 = 11.6
        self.assertEqual(moy, 11.6)
        self.assertIsNone(calculer_moyenne_generale([(None, 2.0), (None, 3.0)]))

    def test_mentions(self) -> None:
        self.assertEqual(determiner_mention(18.0), "Très bien")
        self.assertEqual(determiner_mention(16.0), "Très bien")
        self.assertEqual(determiner_mention(14.5), "Bien")
        self.assertEqual(determiner_mention(12.0), "Assez bien")
        self.assertEqual(determiner_mention(10.0), "Passable")
        self.assertEqual(determiner_mention(9.99), "Insuffisant")
        self.assertEqual(determiner_mention(None), "Incomplet")


if __name__ == "__main__":
    unittest.main()

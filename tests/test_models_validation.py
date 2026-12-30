"""Tests unitaires de validation des données (matricule, étudiant, filière, UE, notes)."""

import unittest

from application.models.etudiant import Etudiant, valider_matricule
from application.models.filiere import Filiere
from application.models.note import Note, parse_note
from application.models.ue import UE


class TestModelsValidation(unittest.TestCase):
    def test_matricule_entier_entre_1_et_100(self) -> None:
        self.assertEqual(valider_matricule(1), 1)
        self.assertEqual(valider_matricule(50), 50)
        self.assertEqual(valider_matricule("100"), 100)
        self.assertEqual(valider_matricule(100), 100)

    def test_matricule_invalide(self) -> None:
        for val in ("", "0", "-5", "101", "150", "1001", "abc", "12.5", "12,5", "MAT01", 0, -1, 101, 12.5, True):
            with self.subTest(val=val):
                with self.assertRaises(ValueError):
                    valider_matricule(val)

    def test_etudiant_valide_et_erreurs(self) -> None:
        etu = Etudiant(matricule="45", nom="  Amina Diallo  ", sexe="Féminin", id_filiere=1)
        etu.valider()
        self.assertEqual(etu.matricule, 45)
        self.assertEqual(etu.nom, "Amina Diallo")

        with self.assertRaises(ValueError):
            Etudiant(matricule=10, nom="", sexe="Masculin", id_filiere=1).valider()
        with self.assertRaises(ValueError):
            Etudiant(matricule=10, nom="Ali", sexe="Inconnu", id_filiere=1).valider()
        with self.assertRaises(ValueError):
            Etudiant(matricule=10, nom="Ali", sexe="Masculin", id_filiere=0).valider()

    def test_filiere_validation(self) -> None:
        f = Filiere(code=" iabd ", libelle=" Intelligence Artificielle ")
        f.valider()
        self.assertEqual(f.code, "IABD")
        self.assertEqual(f.libelle, "Intelligence Artificielle")
        with self.assertRaises(ValueError):
            Filiere(code="", libelle="Test").valider()
        with self.assertRaises(ValueError):
            Filiere(code="TEST", libelle="").valider()

    def test_ue_validation(self) -> None:
        u = UE(code=" prog ", intitule="Programmation", coefficient="4")
        u.valider()
        self.assertEqual(u.code, "PROG")
        self.assertEqual(u.coefficient, 4.0)
        for bad_coeff in (0, -2, "abc"):
            with self.assertRaises(ValueError):
                UE(code="X", intitule="Test", coefficient=bad_coeff).valider()

    def test_note_validation_bornes(self) -> None:
        self.assertEqual(parse_note(0), 0.0)
        self.assertEqual(parse_note(20), 20.0)
        self.assertEqual(parse_note("14,75"), 14.75)
        self.assertIsNone(parse_note(""))
        self.assertIsNone(parse_note(None))

        for bad in (-0.1, 20.01, 25, "vingt", True):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    parse_note(bad)

        n = Note(id_etudiant=1, id_ue=1, note_cc="12,5", note_examen="15.5")
        n.valider()
        self.assertEqual(n.moyenne, 14.0)
        self.assertEqual(n.statut, "Validée")


if __name__ == "__main__":
    unittest.main()

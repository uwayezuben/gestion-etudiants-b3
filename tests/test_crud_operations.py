"""Tests des opérations CRUD et des contrôles d'intégrité SQLite."""

from pathlib import Path
import tempfile
import unittest

from application.controllers import (
    EtudiantController,
    FiliereController,
    NoteController,
    UEController,
)
from application.database import DatabaseManager, init_database


class TestCrudOperations(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp_dir.name) / "test_crud.db"
        self.db = DatabaseManager(self.db_path)
        init_database(self.db, with_reference_data=True)
        self.filiere_ctrl = FiliereController(self.db)
        self.etudiant_ctrl = EtudiantController(self.db)
        self.ue_ctrl = UEController(self.db)
        self.note_ctrl = NoteController(self.db)

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_donnees_reference_initiales(self) -> None:
        filieres = self.filiere_ctrl.lister_filieres()
        self.assertEqual({f.code for f in filieres}, {"IABD", "GL"})
        ues = self.ue_ctrl.lister_ues()
        self.assertEqual(
            {u.code: u.coefficient for u in ues},
            {"GP": 2.0, "MATH": 3.0, "RES": 3.0, "PROG": 4.0},
        )

    def test_crud_etudiant_et_doublon_matricule(self) -> None:
        iabd = self.filiere_ctrl.obtenir_par_code("IABD")
        gl = self.filiere_ctrl.obtenir_par_code("GL")
        assert iabd and gl and iabd.id_filiere and gl.id_filiere

        e1 = self.etudiant_ctrl.ajouter_etudiant(42, "Alice K.", "Féminin", iabd.id_filiere)
        self.assertEqual(e1.matricule, 42)
        self.assertEqual(e1.code_filiere, "IABD")

        # Doublon interdit
        with self.assertRaises(ValueError):
            self.etudiant_ctrl.ajouter_etudiant(42, "Autre", "Masculin", gl.id_filiere)

        # Bornes [1, 100] interdites
        for bad_mat in (0, -3, 101, 250):
            with self.assertRaises(ValueError):
                self.etudiant_ctrl.ajouter_etudiant(bad_mat, "Test Bornes", "Masculin", gl.id_filiere)

        # Modification
        e1_mod = self.etudiant_ctrl.modifier_etudiant(
            e1.id_etudiant, 88, "Alice Kamara", "Féminin", gl.id_filiere
        )
        self.assertEqual(e1_mod.matricule, 88)
        self.assertEqual(e1_mod.code_filiere, "GL")

        # Recherche & filtrage
        self.assertEqual(len(self.etudiant_ctrl.lister_etudiants(recherche="kamara")), 1)
        self.assertEqual(len(self.etudiant_ctrl.lister_etudiants(recherche="88")), 1)
        self.assertEqual(len(self.etudiant_ctrl.lister_etudiants(id_filiere=gl.id_filiere)), 1)
        self.assertEqual(len(self.etudiant_ctrl.lister_etudiants(id_filiere=iabd.id_filiere)), 0)

        # Suppression cascade des notes
        ue_gp = self.ue_ctrl.lister_ues()[0]
        self.note_ctrl.enregistrer_note(e1.id_etudiant, ue_gp.id_ue, 14, 16)
        self.etudiant_ctrl.supprimer_etudiant(e1.id_etudiant)
        self.assertIsNone(self.etudiant_ctrl.obtenir_par_id(e1.id_etudiant))
        self.assertIsNone(self.note_ctrl.obtenir_note(e1.id_etudiant, ue_gp.id_ue))

    def test_crud_filiere_et_protection_suppression(self) -> None:
        ds = self.filiere_ctrl.ajouter_filiere("DS", "Data Science", "Test")
        assert ds.id_filiere
        self.filiere_ctrl.modifier_filiere(ds.id_filiere, "DS", "Data Science & IA", "Maj")
        self.assertEqual(self.filiere_ctrl.obtenir_par_id(ds.id_filiere).libelle, "Data Science & IA")

        self.etudiant_ctrl.ajouter_etudiant(99, "Bob", "Masculin", ds.id_filiere)
        with self.assertRaises(ValueError):
            self.filiere_ctrl.supprimer_filiere(ds.id_filiere)

    def test_crud_ue_et_notes_upsert(self) -> None:
        iabd = self.filiere_ctrl.obtenir_par_code("IABD")
        assert iabd and iabd.id_filiere
        etu = self.etudiant_ctrl.ajouter_etudiant(12, "Claire", "Féminin", iabd.id_filiere)
        ue = self.ue_ctrl.lister_ues()[0]
        assert etu.id_etudiant and ue.id_ue

        # Enregistrement puis mise à jour (pas de doublon)
        self.note_ctrl.enregistrer_note(etu.id_etudiant, ue.id_ue, 11, 13)
        n = self.note_ctrl.enregistrer_note(etu.id_etudiant, ue.id_ue, 15, 17)
        self.assertEqual(n.moyenne, 16.0)

        # Erreur si les deux notes sont vides
        with self.assertRaises(ValueError):
            self.note_ctrl.enregistrer_note(etu.id_etudiant, ue.id_ue, "", "")

        # Suppression d'UE impossible si notes présentes
        with self.assertRaises(ValueError):
            self.ue_ctrl.supprimer_ue(ue.id_ue)


if __name__ == "__main__":
    unittest.main()

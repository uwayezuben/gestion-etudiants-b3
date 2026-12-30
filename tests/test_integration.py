"""Tests d'intégration : bulletins, classement, export CSV et sauvegarde/restauration."""

from pathlib import Path
import tempfile
import unittest

from application.controllers import (
    BackupController,
    EtudiantController,
    FiliereController,
    NoteController,
    ResultatController,
    UEController,
)
from application.database import DatabaseManager, init_database, seed_demo_data


class TestIntegration(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp_dir.name)
        self.db = DatabaseManager(self.base / "integration.db")
        init_database(self.db, with_reference_data=True)
        seed_demo_data(self.db)
        self.etu_ctrl = EtudiantController(self.db)
        self.fil_ctrl = FiliereController(self.db)
        self.ue_ctrl = UEController(self.db)
        self.note_ctrl = NoteController(self.db)
        self.res_ctrl = ResultatController(self.db)
        self.backup_ctrl = BackupController(self.db, backup_dir=self.base / "backups")

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_persistance_et_classement_demo(self) -> None:
        classement = self.res_ctrl.classement_general()
        self.assertEqual(len(classement), 10)
        # Chloé Martin (#14) a les meilleures notes dans le jeu de démo
        self.assertEqual(classement[0]["matricule"], 14)
        self.assertEqual(classement[0]["decision"], "Admis(e)")
        self.assertEqual(classement[0]["rang"], 1)

        # Étudiante avec note d'examen manquante en Maths (#6) -> statut Partiel
        fatou = self.etu_ctrl.obtenir_par_matricule(6)
        assert fatou and fatou.id_etudiant
        bul = self.res_ctrl.bulletin_etudiant(fatou.id_etudiant)
        self.assertEqual(bul["decision"], "Partiel")
        self.assertEqual(bul["nb_ue_completes"], 3)
        self.assertEqual(bul["nb_ue_total"], 4)

    def test_recalcul_dynamique_apres_modification_coefficient(self) -> None:
        amina = self.etu_ctrl.obtenir_par_matricule(1)
        assert amina and amina.id_etudiant
        moy_avant = self.res_ctrl.bulletin_etudiant(amina.id_etudiant)["moyenne_generale"]

        ue_prog = next(u for u in self.ue_ctrl.lister_ues() if u.code == "PROG")
        self.ue_ctrl.modifier_ue(ue_prog.id_ue, ue_prog.code, ue_prog.intitule, 10.0, ue_prog.description)
        moy_apres = self.res_ctrl.bulletin_etudiant(amina.id_etudiant)["moyenne_generale"]
        # PROG est la meilleure note d'Amina (17.0), donc augmenter son coeff augmente sa moyenne
        self.assertGreater(moy_apres, moy_avant)

    def test_export_csv(self) -> None:
        csv_path = self.base / "exports" / "classement.csv"
        self.res_ctrl.exporter_classement_csv(csv_path)
        self.assertTrue(csv_path.exists())
        contenu = csv_path.read_text(encoding="utf-8-sig")
        self.assertIn("Matricule", contenu)
        self.assertIn("53", contenu)

    def test_migration_matricules_superieurs_a_100(self) -> None:
        import sqlite3
        from contextlib import closing
        from application.database.schema import migrate_matricule_constraint

        old_db_path = self.base / "old_schema.db"
        with closing(sqlite3.connect(str(old_db_path))) as conn:
            conn.executescript(
                """
                CREATE TABLE filieres (id_filiere INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT UNIQUE NOT NULL, libelle TEXT NOT NULL, description TEXT NOT NULL DEFAULT '');
                CREATE TABLE etudiants (id_etudiant INTEGER PRIMARY KEY AUTOINCREMENT, matricule INTEGER UNIQUE NOT NULL CHECK (matricule > 0), nom TEXT NOT NULL, sexe TEXT NOT NULL, id_filiere INTEGER NOT NULL, date_creation TEXT NOT NULL DEFAULT '');
                CREATE TABLE ues (id_ue INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT UNIQUE NOT NULL, intitule TEXT UNIQUE NOT NULL, coefficient REAL NOT NULL, description TEXT NOT NULL DEFAULT '');
                CREATE TABLE notes (id_note INTEGER PRIMARY KEY AUTOINCREMENT, id_etudiant INTEGER NOT NULL, id_ue INTEGER NOT NULL, note_cc REAL, note_examen REAL, date_modification TEXT NOT NULL DEFAULT '');
                INSERT INTO filieres (code, libelle) VALUES ('IABD', 'IA');
                INSERT INTO ues (code, intitule, coefficient) VALUES ('GP', 'Gestion', 2);
                INSERT INTO etudiants (id_etudiant, matricule, nom, sexe, id_filiere) VALUES (1, 1, 'Alice', 'Féminin', 1), (2, 150, 'Bob', 'Masculin', 1);
                INSERT INTO notes (id_etudiant, id_ue, note_cc, note_examen) VALUES (2, 1, 14, 16);
                """
            )
            conn.commit()
        old_db = DatabaseManager(old_db_path)
        remaps = migrate_matricule_constraint(old_db)
        self.assertEqual(remaps, [(150, 2, "Bob")])
        with old_db.connect() as conn:
            note = conn.execute("SELECT note_cc, note_examen FROM notes WHERE id_etudiant = 2;").fetchone()
            self.assertEqual((note["note_cc"], note["note_examen"]), (14, 16))
            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute("INSERT INTO etudiants (matricule, nom, sexe, id_filiere) VALUES (101, 'Trop', 'Masculin', 1);")

    def test_sauvegarde_et_restauration(self) -> None:
        backup_path = self.backup_ctrl.creer_sauvegarde()
        self.assertTrue(backup_path.exists())

        # On supprime tous les étudiants puis on restaure
        for e in self.etu_ctrl.lister_etudiants():
            self.etu_ctrl.supprimer_etudiant(e.id_etudiant)
        self.assertEqual(len(self.etu_ctrl.lister_etudiants()), 0)

        self.backup_ctrl.restaurer_sauvegarde(backup_path)
        self.assertEqual(len(self.etu_ctrl.lister_etudiants()), 10)

        # Fichier invalide refusé
        bad_file = self.base / "bad.db"
        bad_file.write_text("ceci n'est pas une base sqlite", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.backup_ctrl.restaurer_sauvegarde(bad_file)


if __name__ == "__main__":
    unittest.main()

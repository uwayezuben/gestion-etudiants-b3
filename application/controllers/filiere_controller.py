"""Contrôleur de gestion des filières."""

import sqlite3

from application.database.connection import DatabaseManager
from application.models.filiere import Filiere


class FiliereController:
    """Opérations CRUD sur les filières (IABD, GL, etc.)."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def lister_filieres(self) -> list[Filiere]:
        """Retourne toutes les filières avec leur effectif d'étudiants."""
        with self.db.connect() as conn:
            rows = conn.execute(
                """
                SELECT f.id_filiere, f.code, f.libelle, f.description,
                       COUNT(e.id_etudiant) AS nb_etudiants
                FROM filieres f
                LEFT JOIN etudiants e ON e.id_filiere = f.id_filiere
                GROUP BY f.id_filiere
                ORDER BY f.code ASC;
                """
            ).fetchall()
        return [
            Filiere(
                id_filiere=row["id_filiere"],
                code=row["code"],
                libelle=row["libelle"],
                description=row["description"],
                nb_etudiants=row["nb_etudiants"],
            )
            for row in rows
        ]

    def obtenir_par_id(self, id_filiere: int) -> Filiere | None:
        with self.db.connect() as conn:
            row = conn.execute(
                "SELECT id_filiere, code, libelle, description FROM filieres WHERE id_filiere = ?;",
                (id_filiere,),
            ).fetchone()
        if not row:
            return None
        return Filiere(
            id_filiere=row["id_filiere"],
            code=row["code"],
            libelle=row["libelle"],
            description=row["description"],
        )

    def obtenir_par_code(self, code: str) -> Filiere | None:
        with self.db.connect() as conn:
            row = conn.execute(
                "SELECT id_filiere, code, libelle, description FROM filieres WHERE UPPER(code) = UPPER(?);",
                (code.strip(),),
            ).fetchone()
        if not row:
            return None
        return Filiere(
            id_filiere=row["id_filiere"],
            code=row["code"],
            libelle=row["libelle"],
            description=row["description"],
        )

    def ajouter_filiere(self, code: str, libelle: str, description: str = "") -> Filiere:
        filiere = Filiere(code=code, libelle=libelle, description=description)
        filiere.valider()
        try:
            with self.db.connect() as conn:
                cur = conn.execute(
                    "INSERT INTO filieres (code, libelle, description) VALUES (?, ?, ?);",
                    (filiere.code, filiere.libelle, filiere.description),
                )
                filiere.id_filiere = cur.lastrowid
        except sqlite3.IntegrityError as exc:
            raise ValueError(f"Le code de filière « {filiere.code} » existe déjà.") from exc
        return filiere

    def modifier_filiere(self, id_filiere: int, code: str, libelle: str, description: str = "") -> Filiere:
        filiere = Filiere(id_filiere=id_filiere, code=code, libelle=libelle, description=description)
        filiere.valider()
        try:
            with self.db.connect() as conn:
                cur = conn.execute(
                    """
                    UPDATE filieres
                    SET code = ?, libelle = ?, description = ?
                    WHERE id_filiere = ?;
                    """,
                    (filiere.code, filiere.libelle, filiere.description, id_filiere),
                )
                if cur.rowcount == 0:
                    raise ValueError("Filière introuvable.")
        except sqlite3.IntegrityError as exc:
            raise ValueError(f"Le code de filière « {filiere.code} » est déjà utilisé.") from exc
        return filiere

    def supprimer_filiere(self, id_filiere: int) -> None:
        with self.db.connect() as conn:
            nb = conn.execute(
                "SELECT COUNT(*) FROM etudiants WHERE id_filiere = ?;",
                (id_filiere,),
            ).fetchone()[0]
            if nb > 0:
                raise ValueError(
                    f"Impossible de supprimer cette filière : {nb} étudiant(s) y sont inscrits."
                )
            cur = conn.execute("DELETE FROM filieres WHERE id_filiere = ?;", (id_filiere,))
            if cur.rowcount == 0:
                raise ValueError("Filière introuvable.")

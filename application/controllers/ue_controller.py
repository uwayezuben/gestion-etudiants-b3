"""Contrôleur de gestion des unités d'enseignement (UE)."""

import sqlite3

from application.database.connection import DatabaseManager
from application.models.ue import UE


class UEController:
    """Opérations CRUD sur les UE communes aux deux filières."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def lister_ues(self) -> list[UE]:
        with self.db.connect() as conn:
            rows = conn.execute(
                """
                SELECT id_ue, code, intitule, coefficient, description
                FROM ues
                ORDER BY id_ue ASC;
                """
            ).fetchall()
        return [
            UE(
                id_ue=row["id_ue"],
                code=row["code"],
                intitule=row["intitule"],
                coefficient=row["coefficient"],
                description=row["description"],
            )
            for row in rows
        ]

    def obtenir_par_id(self, id_ue: int) -> UE | None:
        with self.db.connect() as conn:
            row = conn.execute(
                "SELECT id_ue, code, intitule, coefficient, description FROM ues WHERE id_ue = ?;",
                (id_ue,),
            ).fetchone()
        if not row:
            return None
        return UE(
            id_ue=row["id_ue"],
            code=row["code"],
            intitule=row["intitule"],
            coefficient=row["coefficient"],
            description=row["description"],
        )

    def ajouter_ue(self, code: str, intitule: str, coefficient: float, description: str = "") -> UE:
        ue = UE(code=code, intitule=intitule, coefficient=coefficient, description=description)
        ue.valider()
        try:
            with self.db.connect() as conn:
                cur = conn.execute(
                    """
                    INSERT INTO ues (code, intitule, coefficient, description)
                    VALUES (?, ?, ?, ?);
                    """,
                    (ue.code, ue.intitule, ue.coefficient, ue.description),
                )
                ue.id_ue = cur.lastrowid
        except sqlite3.IntegrityError as exc:
            raise ValueError(
                f"Une UE avec le code « {ue.code} » ou l'intitulé « {ue.intitule} » existe déjà."
            ) from exc
        return ue

    def modifier_ue(
        self,
        id_ue: int,
        code: str,
        intitule: str,
        coefficient: float,
        description: str = "",
    ) -> UE:
        ue = UE(id_ue=id_ue, code=code, intitule=intitule, coefficient=coefficient, description=description)
        ue.valider()
        try:
            with self.db.connect() as conn:
                cur = conn.execute(
                    """
                    UPDATE ues
                    SET code = ?, intitule = ?, coefficient = ?, description = ?
                    WHERE id_ue = ?;
                    """,
                    (ue.code, ue.intitule, ue.coefficient, ue.description, id_ue),
                )
                if cur.rowcount == 0:
                    raise ValueError("Unité d'enseignement introuvable.")
        except sqlite3.IntegrityError as exc:
            raise ValueError(
                f"Le code « {ue.code} » ou l'intitulé « {ue.intitule} » est déjà utilisé."
            ) from exc
        return ue

    def supprimer_ue(self, id_ue: int) -> None:
        with self.db.connect() as conn:
            nb_notes = conn.execute(
                "SELECT COUNT(*) FROM notes WHERE id_ue = ?;",
                (id_ue,),
            ).fetchone()[0]
            if nb_notes > 0:
                raise ValueError(
                    f"Impossible de supprimer cette UE : {nb_notes} note(s) y sont associées."
                )
            cur = conn.execute("DELETE FROM ues WHERE id_ue = ?;", (id_ue,))
            if cur.rowcount == 0:
                raise ValueError("Unité d'enseignement introuvable.")

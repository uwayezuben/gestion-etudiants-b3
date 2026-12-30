"""Contrôleur de saisie, modification et consultation des notes."""

import sqlite3

from application.database.connection import DatabaseManager
from application.models.note import Note, calculer_moyenne_ue, determiner_statut_ue


class NoteController:
    """Gère les deux notes (CC et Examen) par étudiant et par UE."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def enregistrer_note(
        self,
        id_etudiant: int,
        id_ue: int,
        note_cc: str | float | None,
        note_examen: str | float | None,
    ) -> Note:
        """Enregistre ou met à jour (upsert) les notes CC et Examen d'un étudiant pour une UE."""
        note = Note(
            id_etudiant=id_etudiant,
            id_ue=id_ue,
            note_cc=note_cc,
            note_examen=note_examen,
        )
        note.valider()

        if note.note_cc is None and note.note_examen is None:
            raise ValueError("Veuillez saisir au moins une note (Contrôle continu ou Examen final).")

        try:
            with self.db.connect() as conn:
                conn.execute(
                    """
                    INSERT INTO notes (id_etudiant, id_ue, note_cc, note_examen, date_modification)
                    VALUES (?, ?, ?, ?, datetime('now', 'localtime'))
                    ON CONFLICT (id_etudiant, id_ue)
                    DO UPDATE SET
                        note_cc = excluded.note_cc,
                        note_examen = excluded.note_examen,
                        date_modification = datetime('now', 'localtime');
                    """,
                    (note.id_etudiant, note.id_ue, note.note_cc, note.note_examen),
                )
                row = conn.execute(
                    """
                    SELECT id_note, date_modification
                    FROM notes
                    WHERE id_etudiant = ? AND id_ue = ?;
                    """,
                    (note.id_etudiant, note.id_ue),
                ).fetchone()
                if row:
                    note.id_note = row["id_note"]
                    note.date_modification = row["date_modification"]
        except sqlite3.IntegrityError as exc:
            raise ValueError(
                "Étudiant ou unité d'enseignement invalide lors de l'enregistrement de la note."
            ) from exc
        return note

    def supprimer_note(self, id_etudiant: int, id_ue: int) -> None:
        with self.db.connect() as conn:
            cur = conn.execute(
                "DELETE FROM notes WHERE id_etudiant = ? AND id_ue = ?;",
                (id_etudiant, id_ue),
            )
            if cur.rowcount == 0:
                raise ValueError("Aucune note trouvée pour cet étudiant et cette UE.")

    def obtenir_note(self, id_etudiant: int, id_ue: int) -> Note | None:
        with self.db.connect() as conn:
            row = conn.execute(
                """
                SELECT id_note, id_etudiant, id_ue, note_cc, note_examen, date_modification
                FROM notes
                WHERE id_etudiant = ? AND id_ue = ?;
                """,
                (id_etudiant, id_ue),
            ).fetchone()
        if not row:
            return None
        return Note(
            id_note=row["id_note"],
            id_etudiant=row["id_etudiant"],
            id_ue=row["id_ue"],
            note_cc=row["note_cc"],
            note_examen=row["note_examen"],
            date_modification=row["date_modification"],
        )

    def lister_notes_etudiant(self, id_etudiant: int) -> list[dict]:
        """Retourne toutes les UE avec les notes de l'étudiant (même non encore saisies)."""
        with self.db.connect() as conn:
            rows = conn.execute(
                """
                SELECT u.id_ue, u.code AS code_ue, u.intitule AS intitule_ue, u.coefficient,
                       n.id_note, n.note_cc, n.note_examen, n.date_modification
                FROM ues u
                LEFT JOIN notes n
                    ON n.id_ue = u.id_ue AND n.id_etudiant = ?
                ORDER BY u.id_ue ASC;
                """,
                (id_etudiant,),
            ).fetchall()

        resultats: list[dict] = []
        for row in rows:
            moy = calculer_moyenne_ue(row["note_cc"], row["note_examen"])
            resultats.append(
                {
                    "id_note": row["id_note"],
                    "id_ue": row["id_ue"],
                    "code_ue": row["code_ue"],
                    "intitule_ue": row["intitule_ue"],
                    "coefficient": row["coefficient"],
                    "note_cc": row["note_cc"],
                    "note_examen": row["note_examen"],
                    "moyenne": moy,
                    "statut": determiner_statut_ue(moy),
                    "date_modification": row["date_modification"] or "",
                }
            )
        return resultats

    def lister_notes_par_ue(self, id_ue: int, id_filiere: int | None = None) -> list[dict]:
        """Retourne la grille des étudiants (filtrée ou non par filière) pour une UE donnée."""
        requete = """
            SELECT e.id_etudiant, e.matricule, e.nom, e.sexe, f.code AS code_filiere,
                   n.id_note, n.note_cc, n.note_examen, n.date_modification
            FROM etudiants e
            INNER JOIN filieres f ON f.id_filiere = e.id_filiere
            LEFT JOIN notes n
                ON n.id_etudiant = e.id_etudiant AND n.id_ue = ?
            WHERE 1 = 1
        """
        params: list[object] = [id_ue]
        if id_filiere is not None:
            requete += " AND e.id_filiere = ?"
            params.append(id_filiere)
        requete += " ORDER BY e.matricule ASC;"

        with self.db.connect() as conn:
            rows = conn.execute(requete, params).fetchall()

        resultats: list[dict] = []
        for row in rows:
            moy = calculer_moyenne_ue(row["note_cc"], row["note_examen"])
            resultats.append(
                {
                    "id_etudiant": row["id_etudiant"],
                    "matricule": row["matricule"],
                    "nom": row["nom"],
                    "sexe": row["sexe"],
                    "code_filiere": row["code_filiere"],
                    "id_note": row["id_note"],
                    "note_cc": row["note_cc"],
                    "note_examen": row["note_examen"],
                    "moyenne": moy,
                    "statut": determiner_statut_ue(moy),
                    "date_modification": row["date_modification"] or "",
                }
            )
        return resultats

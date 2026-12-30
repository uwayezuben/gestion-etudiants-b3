"""Contrôleur de gestion des étudiants."""

import sqlite3

from application.database.connection import DatabaseManager
from application.models.etudiant import Etudiant


class EtudiantController:
    """Opérations CRUD, recherche et filtrage des étudiants."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def lister_etudiants(self, recherche: str = "", id_filiere: int | None = None) -> list[Etudiant]:
        """Retourne les étudiants filtrés éventuellement par matricule/nom et filière."""
        requete = """
            SELECT e.id_etudiant, e.matricule, e.nom, e.sexe, e.id_filiere,
                   e.date_creation, f.code AS code_filiere, f.libelle AS libelle_filiere
            FROM etudiants e
            INNER JOIN filieres f ON f.id_filiere = e.id_filiere
            WHERE 1 = 1
        """
        params: list[object] = []

        terme = recherche.strip()
        if terme:
            requete += " AND (LOWER(e.nom) LIKE LOWER(?) OR CAST(e.matricule AS TEXT) LIKE ?)"
            motif = f"%{terme}%"
            params.extend([motif, motif])

        if id_filiere is not None:
            requete += " AND e.id_filiere = ?"
            params.append(id_filiere)

        requete += " ORDER BY e.matricule ASC;"

        with self.db.connect() as conn:
            rows = conn.execute(requete, params).fetchall()

        return [
            Etudiant(
                id_etudiant=row["id_etudiant"],
                matricule=row["matricule"],
                nom=row["nom"],
                sexe=row["sexe"],
                id_filiere=row["id_filiere"],
                code_filiere=row["code_filiere"],
                libelle_filiere=row["libelle_filiere"],
                date_creation=row["date_creation"],
            )
            for row in rows
        ]

    def obtenir_par_id(self, id_etudiant: int) -> Etudiant | None:
        with self.db.connect() as conn:
            row = conn.execute(
                """
                SELECT e.id_etudiant, e.matricule, e.nom, e.sexe, e.id_filiere,
                       e.date_creation, f.code AS code_filiere, f.libelle AS libelle_filiere
                FROM etudiants e
                INNER JOIN filieres f ON f.id_filiere = e.id_filiere
                WHERE e.id_etudiant = ?;
                """,
                (id_etudiant,),
            ).fetchone()
        if not row:
            return None
        return Etudiant(
            id_etudiant=row["id_etudiant"],
            matricule=row["matricule"],
            nom=row["nom"],
            sexe=row["sexe"],
            id_filiere=row["id_filiere"],
            code_filiere=row["code_filiere"],
            libelle_filiere=row["libelle_filiere"],
            date_creation=row["date_creation"],
        )

    def obtenir_par_matricule(self, matricule: int) -> Etudiant | None:
        with self.db.connect() as conn:
            row = conn.execute(
                """
                SELECT e.id_etudiant, e.matricule, e.nom, e.sexe, e.id_filiere,
                       e.date_creation, f.code AS code_filiere, f.libelle AS libelle_filiere
                FROM etudiants e
                INNER JOIN filieres f ON f.id_filiere = e.id_filiere
                WHERE e.matricule = ?;
                """,
                (matricule,),
            ).fetchone()
        if not row:
            return None
        return Etudiant(
            id_etudiant=row["id_etudiant"],
            matricule=row["matricule"],
            nom=row["nom"],
            sexe=row["sexe"],
            id_filiere=row["id_filiere"],
            code_filiere=row["code_filiere"],
            libelle_filiere=row["libelle_filiere"],
            date_creation=row["date_creation"],
        )

    def ajouter_etudiant(self, matricule: str | int, nom: str, sexe: str, id_filiere: int) -> Etudiant:
        etudiant = Etudiant(matricule=matricule, nom=nom, sexe=sexe, id_filiere=id_filiere)
        etudiant.valider()
        try:
            with self.db.connect() as conn:
                cur = conn.execute(
                    """
                    INSERT INTO etudiants (matricule, nom, sexe, id_filiere)
                    VALUES (?, ?, ?, ?);
                    """,
                    (etudiant.matricule, etudiant.nom, etudiant.sexe, etudiant.id_filiere),
                )
                etudiant.id_etudiant = cur.lastrowid
        except sqlite3.IntegrityError as exc:
            message = str(exc).lower()
            if "unique" in message or "matricule" in message:
                raise ValueError(
                    f"Le matricule {etudiant.matricule} est déjà attribué à un autre étudiant."
                ) from exc
            if "foreign key" in message:
                raise ValueError("La filière sélectionnée n'existe pas.") from exc
            raise ValueError(f"Erreur d'intégrité lors de l'ajout : {exc}") from exc
        return self.obtenir_par_id(etudiant.id_etudiant) or etudiant

    def modifier_etudiant(
        self,
        id_etudiant: int,
        matricule: str | int,
        nom: str,
        sexe: str,
        id_filiere: int,
    ) -> Etudiant:
        etudiant = Etudiant(
            id_etudiant=id_etudiant,
            matricule=matricule,
            nom=nom,
            sexe=sexe,
            id_filiere=id_filiere,
        )
        etudiant.valider()
        try:
            with self.db.connect() as conn:
                cur = conn.execute(
                    """
                    UPDATE etudiants
                    SET matricule = ?, nom = ?, sexe = ?, id_filiere = ?
                    WHERE id_etudiant = ?;
                    """,
                    (etudiant.matricule, etudiant.nom, etudiant.sexe, etudiant.id_filiere, id_etudiant),
                )
                if cur.rowcount == 0:
                    raise ValueError("Étudiant introuvable.")
        except sqlite3.IntegrityError as exc:
            message = str(exc).lower()
            if "unique" in message or "matricule" in message:
                raise ValueError(
                    f"Le matricule {etudiant.matricule} est déjà attribué à un autre étudiant."
                ) from exc
            if "foreign key" in message:
                raise ValueError("La filière sélectionnée n'existe pas.") from exc
            raise ValueError(f"Erreur d'intégrité lors de la modification : {exc}") from exc
        return self.obtenir_par_id(id_etudiant) or etudiant

    def supprimer_etudiant(self, id_etudiant: int) -> None:
        """Supprime un étudiant et ses notes associées (ON DELETE CASCADE)."""
        with self.db.connect() as conn:
            cur = conn.execute("DELETE FROM etudiants WHERE id_etudiant = ?;", (id_etudiant,))
            if cur.rowcount == 0:
                raise ValueError("Étudiant introuvable.")

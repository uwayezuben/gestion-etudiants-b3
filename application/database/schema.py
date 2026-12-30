"""Schéma physique SQLite et données initiales (filières, UE et jeu de démonstration)."""

from application.config import (
    FILIERES_DEFAUT,
    MATRICULE_MAX,
    MATRICULE_MIN,
    NOTE_MAX,
    NOTE_MIN,
    UES_DEFAUT,
)
from application.database.connection import DatabaseManager

SCHEMA_SQL = f"""
CREATE TABLE IF NOT EXISTS filieres (
    id_filiere  INTEGER PRIMARY KEY AUTOINCREMENT,
    code        TEXT NOT NULL UNIQUE,
    libelle     TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS etudiants (
    id_etudiant   INTEGER PRIMARY KEY AUTOINCREMENT,
    matricule     INTEGER NOT NULL UNIQUE CHECK (matricule >= {MATRICULE_MIN} AND matricule <= {MATRICULE_MAX}),
    nom           TEXT NOT NULL CHECK (length(trim(nom)) > 0),
    sexe          TEXT NOT NULL CHECK (sexe IN ('Masculin', 'Féminin')),
    id_filiere    INTEGER NOT NULL,
    date_creation TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (id_filiere) REFERENCES filieres(id_filiere)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS ues (
    id_ue       INTEGER PRIMARY KEY AUTOINCREMENT,
    code        TEXT NOT NULL UNIQUE,
    intitule    TEXT NOT NULL UNIQUE,
    coefficient REAL NOT NULL CHECK (coefficient > 0),
    description TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS notes (
    id_note           INTEGER PRIMARY KEY AUTOINCREMENT,
    id_etudiant       INTEGER NOT NULL,
    id_ue             INTEGER NOT NULL,
    note_cc           REAL CHECK (note_cc IS NULL OR (note_cc >= {NOTE_MIN} AND note_cc <= {NOTE_MAX})),
    note_examen       REAL CHECK (note_examen IS NULL OR (note_examen >= {NOTE_MIN} AND note_examen <= {NOTE_MAX})),
    date_modification TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    UNIQUE (id_etudiant, id_ue),
    FOREIGN KEY (id_etudiant) REFERENCES etudiants(id_etudiant)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (id_ue) REFERENCES ues(id_ue)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_etudiants_filiere ON etudiants(id_filiere);
CREATE INDEX IF NOT EXISTS idx_etudiants_nom ON etudiants(nom);
CREATE INDEX IF NOT EXISTS idx_notes_etudiant ON notes(id_etudiant);
CREATE INDEX IF NOT EXISTS idx_notes_ue ON notes(id_ue);
"""


def migrate_matricule_constraint(db: DatabaseManager) -> list[tuple[int, int, str]]:
    """Migre de manière sécurisée la table etudiants vers CHECK (1 <= matricule <= 100).

    Préserve intégralement id_etudiant, nom, sexe, id_filiere, date_creation et toutes les notes.
    Les matricules existants hors [1, 100] reçoivent les plus petits entiers libres dans [1, 100].
    Retourne la liste des remappages effectués : (ancien_matricule, nouveau_matricule, nom).
    """
    remappings: list[tuple[int, int, str]] = []
    with db.connect() as conn:
        row = conn.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name='etudiants';"
        ).fetchone()
        if not row or not row["sql"]:
            return remappings

        table_sql = row["sql"].replace(" ", "").lower()
        has_new_check = (
            f"matricule>={MATRICULE_MIN}andmatricule<={MATRICULE_MAX}" in table_sql
        )
        out_of_range = conn.execute(
            "SELECT id_etudiant, matricule, nom FROM etudiants "
            "WHERE matricule < ? OR matricule > ? ORDER BY matricule ASC;",
            (MATRICULE_MIN, MATRICULE_MAX),
        ).fetchall()

        if has_new_check and not out_of_range:
            return remappings

        # Sauvegarde préalable automatique avant migration de schéma
        if db.db_path.exists():
            from datetime import datetime
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = db.db_path.parent / "backups" / f"before_matricule_migration_{ts}.db"
            db.backup_to(backup_path)

        used = {
            r["matricule"]
            for r in conn.execute(
                "SELECT matricule FROM etudiants WHERE matricule >= ? AND matricule <= ?;",
                (MATRICULE_MIN, MATRICULE_MAX),
            ).fetchall()
        }
        all_rows = conn.execute(
            "SELECT id_etudiant, matricule, nom, sexe, id_filiere, date_creation "
            "FROM etudiants ORDER BY matricule ASC;"
        ).fetchall()

        free_iter = (n for n in range(MATRICULE_MIN, MATRICULE_MAX + 1) if n not in used)
        new_rows = []
        for r in all_rows:
            mat = r["matricule"]
            if mat < MATRICULE_MIN or mat > MATRICULE_MAX:
                new_mat = next(free_iter, None)
                if new_mat is None:
                    raise ValueError(
                        "Impossible de migrer : plus aucun matricule libre dans l'intervalle [1, 100]."
                    )
                remappings.append((mat, new_mat, r["nom"]))
                mat = new_mat
            new_rows.append(
                (r["id_etudiant"], mat, r["nom"], r["sexe"], r["id_filiere"], r["date_creation"])
            )

        # Désactive temporairement les FK le temps de reconstruire la table sans casser notes
        conn.commit()
        conn.execute("PRAGMA foreign_keys = OFF;")
        conn.execute("DROP TABLE IF EXISTS etudiants_new;")
        conn.execute(
            f"""
            CREATE TABLE etudiants_new (
                id_etudiant   INTEGER PRIMARY KEY AUTOINCREMENT,
                matricule     INTEGER NOT NULL UNIQUE CHECK (matricule >= {MATRICULE_MIN} AND matricule <= {MATRICULE_MAX}),
                nom           TEXT NOT NULL CHECK (length(trim(nom)) > 0),
                sexe          TEXT NOT NULL CHECK (sexe IN ('Masculin', 'Féminin')),
                id_filiere    INTEGER NOT NULL,
                date_creation TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (id_filiere) REFERENCES filieres(id_filiere)
                    ON UPDATE CASCADE
                    ON DELETE RESTRICT
            );
            """
        )
        conn.executemany(
            """
            INSERT INTO etudiants_new (id_etudiant, matricule, nom, sexe, id_filiere, date_creation)
            VALUES (?, ?, ?, ?, ?, ?);
            """,
            new_rows,
        )
        conn.execute("DROP TABLE etudiants;")
        conn.execute("ALTER TABLE etudiants_new RENAME TO etudiants;")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_etudiants_filiere ON etudiants(id_filiere);")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_etudiants_nom ON etudiants(nom);")
        conn.commit()
        conn.execute("PRAGMA foreign_keys = ON;")

    return remappings


def init_database(db: DatabaseManager, with_reference_data: bool = True) -> None:
    """Crée les tables et index si absents, migre si besoin, et charge les filières/UE de base."""
    with db.connect() as conn:
        conn.executescript(SCHEMA_SQL)
    migrate_matricule_constraint(db)
    if with_reference_data:
        seed_reference_data(db)


def seed_reference_data(db: DatabaseManager) -> None:
    """Insère les deux filières (IABD, GL) et les quatre UE communes sans doublons."""
    with db.connect() as conn:
        for code, libelle, desc in FILIERES_DEFAUT:
            conn.execute(
                """
                INSERT OR IGNORE INTO filieres (code, libelle, description)
                VALUES (?, ?, ?);
                """,
                (code, libelle, desc),
            )
        for code, intitule, coeff, desc in UES_DEFAUT:
            conn.execute(
                """
                INSERT OR IGNORE INTO ues (code, intitule, coefficient, description)
                VALUES (?, ?, ?, ?);
                """,
                (code, intitule, coeff, desc),
            )


def seed_demo_data(db: DatabaseManager) -> bool:
    """Insère un jeu de données fictives de démonstration si aucun étudiant n'existe.

    Retourne True si les données ont été insérées, False si la base contenait déjà des étudiants.
    Tous les matricules respectent strictement la règle [1, 100].
    """
    with db.connect() as conn:
        count = conn.execute("SELECT COUNT(*) FROM etudiants;").fetchone()[0]
        if count > 0:
            return False

        filieres = {
            row["code"]: row["id_filiere"]
            for row in conn.execute("SELECT id_filiere, code FROM filieres;").fetchall()
        }
        ues = {
            row["code"]: row["id_ue"]
            for row in conn.execute("SELECT id_ue, code FROM ues;").fetchall()
        }

        etudiants_demo = [
            (1, "Amina Diallo", "Féminin", "IABD"),
            (2, "Lucas Bernard", "Masculin", "GL"),
            (3, "Kévin Ndjock", "Masculin", "GL"),
            (4, "Nadia Ouedraogo", "Féminin", "IABD"),
            (5, "Thomas Leroy", "Masculin", "GL"),
            (6, "Fatou Ndiaye", "Féminin", "IABD"),
            (7, "David Uwimana", "Masculin", "GL"),
            (14, "Chloé Martin", "Féminin", "IABD"),
            (27, "Ibrahim Traoré", "Masculin", "IABD"),
            (53, "Sarah Benali", "Féminin", "GL"),
        ]

        notes_demo = {
            1: {"GP": (15.5, 16.0), "MATH": (14.0, 15.0), "RES": (13.5, 14.5), "PROG": (16.5, 17.5)},
            2: {"GP": (12.0, 13.0), "MATH": (10.5, 11.0), "RES": (13.0, 12.0), "PROG": (15.0, 14.5)},
            3: {"GP": (8.0, 7.5), "MATH": (9.0, 8.0), "RES": (9.5, 10.0), "PROG": (11.0, 9.5)},
            4: {"GP": (13.5, 14.0), "MATH": (15.0, 16.0), "RES": (12.0, 11.5), "PROG": (14.0, 13.5)},
            5: {"GP": (10.5, 11.0), "MATH": (10.0, 9.5), "RES": (12.5, 13.0), "PROG": (13.5, 12.5)},
            6: {"GP": (16.0, 15.0), "MATH": (13.0, None), "RES": (14.0, 13.0), "PROG": (15.5, 16.0)},
            7: {"GP": (12.5, 14.0), "MATH": (11.0, 12.0), "RES": (15.0, 14.5), "PROG": (17.0, 16.5)},
            14: {"GP": (17.0, 18.0), "MATH": (16.0, 15.5), "RES": (14.5, 15.0), "PROG": (18.0, 17.0)},
            27: {"GP": (11.0, 9.5), "MATH": (8.5, 9.0), "RES": (10.0, 11.0), "PROG": (12.0, 10.5)},
            53: {"GP": (14.0, 13.5), "MATH": (12.5, 11.5), "RES": (13.0, 14.0), "PROG": (14.5, 15.5)},
        }

        for matricule, nom, sexe, code_filiere in etudiants_demo:
            cur = conn.execute(
                """
                INSERT INTO etudiants (matricule, nom, sexe, id_filiere)
                VALUES (?, ?, ?, ?);
                """,
                (matricule, nom, sexe, filieres[code_filiere]),
            )
            id_etu = cur.lastrowid
            for code_ue, (cc, exam) in notes_demo[matricule].items():
                conn.execute(
                    """
                    INSERT INTO notes (id_etudiant, id_ue, note_cc, note_examen)
                    VALUES (?, ?, ?, ?);
                    """,
                    (id_etu, ues[code_ue], cc, exam),
                )
    return True

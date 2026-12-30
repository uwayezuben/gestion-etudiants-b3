"""Gestionnaire de connexions SQLite avec intégrité référentielle activée."""

from contextlib import closing, contextmanager
from pathlib import Path
import shutil
import sqlite3
from typing import Iterator

from application.config import DEFAULT_DB_PATH


class DatabaseManager:
    """Encapsule l'accès à la base de données SQLite et sa persistance."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        self.db_path = Path(db_path) if db_path is not None else DEFAULT_DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        """Ouvre une connexion SQLite avec clés étrangères et accès par nom de colonne."""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def backup_to(self, destination_path: str | Path) -> Path:
        """Sauvegarde cohérente à chaud de la base SQLite via l'API backup."""
        dest = Path(destination_path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(str(self.db_path))) as source_conn:
            with closing(sqlite3.connect(str(dest))) as dest_conn:
                source_conn.backup(dest_conn)
        return dest

    def restore_from(self, source_path: str | Path) -> Path:
        """Restaure la base courante depuis un fichier de sauvegarde SQLite validé."""
        src = Path(source_path)
        if not src.exists() or not src.is_file():
            raise FileNotFoundError(f"Fichier de sauvegarde introuvable : {src}")

        # Vérification basique de l'intégrité SQLite et des tables attendues
        try:
            with closing(sqlite3.connect(str(src))) as test_conn:
                check = test_conn.execute("PRAGMA integrity_check;").fetchone()
                if not check or check[0] != "ok":
                    raise ValueError("Le fichier de sauvegarde est corrompu.")
                tables = {
                    row[0]
                    for row in test_conn.execute(
                        "SELECT name FROM sqlite_master WHERE type='table';"
                    ).fetchall()
                }
        except sqlite3.DatabaseError as exc:
            raise ValueError(f"Fichier SQLite invalide : {exc}") from exc

        required_tables = {"filieres", "etudiants", "ues", "notes"}
        missing = required_tables - tables
        if missing:
            raise ValueError(
                f"Sauvegarde incompatible : tables manquantes ({', '.join(sorted(missing))})."
            )

        # Création d'une copie de sécurité avant écrasement
        if self.db_path.exists():
            safety_copy = self.db_path.with_suffix(".db.before_restore")
            shutil.copy2(self.db_path, safety_copy)

        with closing(sqlite3.connect(str(src))) as src_conn:
            with closing(sqlite3.connect(str(self.db_path))) as dst_conn:
                src_conn.backup(dst_conn)
        return self.db_path

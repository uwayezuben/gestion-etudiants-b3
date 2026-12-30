"""Contrôleur de sauvegarde et restauration de la base de données."""

from datetime import datetime
from pathlib import Path

from application.config import BACKUP_DIR
from application.database.connection import DatabaseManager


class BackupController:
    """Fournit des sauvegardes horodatées et la restauration sécurisée de SQLite."""

    def __init__(self, db: DatabaseManager, backup_dir: Path | None = None) -> None:
        self.db = db
        self.backup_dir = backup_dir if backup_dir is not None else BACKUP_DIR

    def creer_sauvegarde(self, destination_path: str | Path | None = None) -> Path:
        """Crée une sauvegarde cohérente de la base SQLite."""
        if destination_path is None:
            horodatage = datetime.now().strftime("%Y%m%d_%H%M%S")
            destination_path = self.backup_dir / f"sauvegarde_etudiants_{horodatage}.db"
        return self.db.backup_to(destination_path)

    def restaurer_sauvegarde(self, source_path: str | Path) -> Path:
        """Restaure la base depuis un fichier de sauvegarde SQLite vérifié."""
        return self.db.restore_from(source_path)

    def lister_sauvegardes(self) -> list[Path]:
        """Retourne la liste des sauvegardes locales de la plus récente à la plus ancienne."""
        if not self.backup_dir.exists():
            return []
        return sorted(self.backup_dir.glob("*.db"), key=lambda p: p.stat().st_mtime, reverse=True)

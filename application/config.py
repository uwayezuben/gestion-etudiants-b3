"""Configuration centrale de l'application de gestion des étudiants et des notes."""

from pathlib import Path

APP_NAME = "GestÉtudiants B3"
APP_TITLE = "Gestion des Étudiants et des Notes — Bachelor 3 (IABD & GL)"
APP_VERSION = "1.0.0"

# Règles de gestion validées avec la maîtrise d'ouvrage (étudiante B3 IABD)
MATRICULE_MIN = 1
MATRICULE_MAX = 100
NOTE_MIN = 0.0
NOTE_MAX = 20.0
SEUIL_VALIDATION = 10.0
POIDS_CC = 0.50       # 50 % Contrôle continu / Devoir
POIDS_EXAMEN = 0.50   # 50 % Examen final

SEXES_AUTORISES = ("Masculin", "Féminin")

FILIERES_DEFAUT = (
    ("IABD", "Intelligence Artificielle et Big Data", "Parcours axé sur la science des données, l'IA et le Big Data."),
    ("GL", "Génie Logiciel", "Parcours axé sur la conception, le développement et la qualité logicielle."),
)

UES_DEFAUT = (
    ("GP", "Gestion de projet", 2.0, "Cycle de vie logiciel, recueil des besoins, UML, Agile et Scrum."),
    ("MATH", "Mathématiques", 3.0, "Algèbre linéaire, probabilités, statistiques et analyse appliquée."),
    ("RES", "Réseaux", 3.0, "Architecture réseau, protocoles TCP/IP, routage et sécurité de base."),
    ("PROG", "Programmation", 4.0, "Algorithmique, programmation orientée objet et bases de données."),
)

# Chemins du projet (compatible exécution source et exécutable PyInstaller)
import sys

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_DIR = BASE_DIR / "database"
BACKUP_DIR = DATABASE_DIR / "backups"
DEFAULT_DB_PATH = DATABASE_DIR / "gestion_etudiants.db"

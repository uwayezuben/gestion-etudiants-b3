# Documentation technique — GestÉtudiants B3

## 1. Vue d'ensemble
**GestÉtudiants B3** est une application locale hors ligne développée avec un **backend Python 3.12** (bibliothèque standard uniquement : `http.server`, `sqlite3`, `csv`, `json`, `unittest`), une base de données relationnelle **SQLite 3** et une interface graphique moderne en **HTML / CSS / JavaScript** servie sur `http://127.0.0.1:8765`.

L'architecture sépare strictement la persistance, les modèles métier, les contrôleurs, le serveur API REST JSON et la couche présentation.

## 2. Architecture logicielle

```text
projet_gestion_etudiants/
├── application/
│   ├── main.py                  # Point d'entrée (démarre le serveur local + ouvre le navigateur)
│   ├── config.py                # Règles métier (matricules 1–100, barème /20, pondérations)
│   ├── web_server.py            # Serveur HTTP stdlib + API REST JSON + exports CSV/TXT
│   ├── web/
│   │   ├── index.html           # Structure HTML5 (sidebar 6 rubriques, modale, toasts)
│   │   ├── styles.css           # Design minimaliste (blanc cassé, vert sauge, beige doux)
│   │   └── app.js               # Logique UI, validation 1–100 en direct, appels fetch /api/*
│   ├── database/
│   │   ├── connection.py        # DatabaseManager (SQLite, PRAGMA foreign_keys, backup/restore)
│   │   └── schema.py            # Schéma DDL, migration sécurisée [1..100], référentiels et démo
│   ├── models/
│   │   ├── filiere.py           # Entité Filiere + validation
│   │   ├── etudiant.py          # Entité Etudiant + valider_matricule() (entier 1 à 100 inclus)
│   │   ├── ue.py                # Entité UE + validation du coefficient
│   │   └── note.py              # Entité Note + parse_note() + fonctions de calcul académique
│   └── controllers/             # Logique métier conservée intégralement
│       ├── filiere_controller.py
│       ├── etudiant_controller.py
│       ├── ue_controller.py
│       ├── note_controller.py
│       ├── resultat_controller.py
│       └── backup_controller.py
├── tests/                       # Tests unitaires, validation 1–100, CRUD, migration & intégration
├── diagrammes/                  # UML, MCD, MLD, maquettes et captures réelles
├── documentation/               # rapport_projet.docx, rapport_projet.pdf, guide_utilisateur.docx
├── database/                    # gestion_etudiants.db (+ backups/)
└── scripts/                     # Génération des diagrammes, captures Chrome headless et rapports
```

## 3. Endpoints API REST locaux (`web_server.py`)
| Méthode | Route | Rôle |
|---|---|---|
| `GET` | `/api/meta` | Métadonnées et règles actives (matricule `1–100`, barème, pondérations) |
| `GET` | `/api/dashboard` | KPI, moyennes par UE, répartitions, Top 5 |
| `GET / POST` | `/api/etudiants` | Liste/recherche/filtre ou ajout d'un étudiant |
| `PUT / DELETE` | `/api/etudiants/<id>` | Modification ou suppression (cascade des notes) |
| `GET / POST` | `/api/filieres` | Liste ou ajout d'une filière |
| `PUT / DELETE` | `/api/filieres/<id>` | Modification ou suppression protégée |
| `GET / POST` | `/api/ues` | Liste (avec stats) ou ajout d'une UE |
| `PUT / DELETE` | `/api/ues/<id>` | Modification (recalcul auto) ou suppression protégée |
| `GET` | `/api/bulletin/<id_etudiant>` | Bulletin complet et moyenne générale pondérée |
| `GET` | `/api/notes/ue/<id_ue>` | Grille des notes et statistiques d'une UE |
| `POST / DELETE` | `/api/notes` | Enregistrement (UPSERT) ou suppression d'une note |
| `GET` | `/api/classement` | Classement général filtrable par filière |
| `GET` | `/api/export/classement.csv` | Export CSV UTF-8 BOM compatible Excel |
| `GET` | `/api/export/bulletin/<id>` | Export texte `.txt` du relevé individuel |
| `GET / POST` | `/api/backups` | Liste ou création d'une sauvegarde SQLite |
| `POST` | `/api/backups/restore` | Restauration vérifiée (`PRAGMA integrity_check`) |
| `GET` | `/api/backups/download/<name>` | Téléchargement d'une sauvegarde `.db` |

## 4. Modèle de données SQLite
Contraintes activées sur chaque connexion via `PRAGMA foreign_keys = ON;`.

| Table | Clé primaire | Contraintes notables | Relations |
|---|---|---|---|
| `filieres` | `id_filiere` | `code` UNIQUE NOT NULL | 1,N vers `etudiants` |
| `etudiants` | `id_etudiant` | `matricule` INTEGER UNIQUE `CHECK (matricule >= 1 AND matricule <= 100)`, `sexe IN ('Masculin','Féminin')` | N,1 vers `filieres` (`ON DELETE RESTRICT`) |
| `ues` | `id_ue` | `code` UNIQUE, `intitule` UNIQUE, `coefficient > 0` | 1,N vers `notes` |
| `notes` | `id_note` | `UNIQUE(id_etudiant, id_ue)`, notes `NULL` ou `[0, 20]` | `etudiants` (`ON DELETE CASCADE`), `ues` (`ON DELETE RESTRICT`) |

## 5. Lancement et tests
```powershell
cd D:\B3\GestionProjet\projet_gestion_etudiants
python application\main.py
python -m unittest discover -s tests -v
```

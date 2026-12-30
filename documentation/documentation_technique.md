# Documentation technique — GestÉtudiants B3

## 1. Vue d'ensemble
**GestÉtudiants B3** est une application Desktop hors ligne développée en **Python 3.12**, avec une interface graphique **Tkinter / ttk** et une base de données locale **SQLite 3**. Elle respecte une architecture en couches séparant strictement la persistance, les modèles métier, les contrôleurs et les vues graphiques.

## 2. Architecture logicielle

```text
projet_gestion_etudiants/
├── application/
│   ├── main.py                  # Point d'entrée de l'application
│   ├── config.py                # Paramètres globaux et règles validées (barème, pondérations, chemins)
│   ├── database/
│   │   ├── connection.py        # DatabaseManager (SQLite + PRAGMA foreign_keys, backup/restore)
│   │   └── schema.py            # Schéma DDL, données de référence (IABD/GL, 4 UE) et démo
│   ├── models/
│   │   ├── filiere.py           # Entité Filiere + validation
│   │   ├── etudiant.py          # Entité Etudiant + valider_matricule() (entier > 0 sans plafond)
│   │   ├── ue.py                # Entité UE + validation du coefficient
│   │   └── note.py              # Entité Note + parse_note() + fonctions de calcul académique
│   ├── controllers/
│   │   ├── filiere_controller.py
│   │   ├── etudiant_controller.py
│   │   ├── ue_controller.py
│   │   ├── note_controller.py
│   │   ├── resultat_controller.py
│   │   └── backup_controller.py
│   └── views/
│       ├── theme.py             # Charte graphique et styles ttk
│       ├── main_window.py       # Fenêtre principale, menu latéral et vue Sauvegarde
│       ├── dashboard_view.py    # KPI, graphiques Canvas, Top 5
│       ├── etudiants_view.py    # CRUD, recherche et filtre par filière
│       ├── filieres_view.py     # CRUD filières
│       ├── ues_view.py          # CRUD UE (coefficients dynamiques)
│       ├── notes_view.py        # Saisie par étudiant et par UE
│       └── resultats_view.py    # Classement général, bulletin, exports CSV/TXT
├── tests/                       # Tests unitaires et d'intégration (unittest)
├── diagrammes/                  # UML, MCD, MLD, maquettes et captures
├── documentation/               # Rapports académiques Word/PDF, guide utilisateur
├── database/                    # Fichier gestion_etudiants.db et sauvegardes
└── scripts/                     # Génération des diagrammes et rapports
```

## 3. Modèle de données SQLite
Contraintes activées sur chaque connexion via `PRAGMA foreign_keys = ON;`.

| Table | Clé primaire | Contraintes notables | Relations |
|---|---|---|---|
| `filieres` | `id_filiere` | `code` UNIQUE NOT NULL | 1,N vers `etudiants` |
| `etudiants` | `id_etudiant` | `matricule` INTEGER UNIQUE `CHECK(matricule > 0)`, `sexe IN ('Masculin','Féminin')` | N,1 vers `filieres` (`ON DELETE RESTRICT`) |
| `ues` | `id_ue` | `code` UNIQUE, `intitule` UNIQUE, `coefficient > 0` | 1,N vers `notes` |
| `notes` | `id_note` | `UNIQUE(id_etudiant, id_ue)`, notes `NULL` ou `[0, 20]` | `etudiants` (`ON DELETE CASCADE`), `ues` (`ON DELETE RESTRICT`) |

## 4. Règles de gestion implémentées
- **Matricule** : entier strictement positif (`>= 1`), unique, sans plafond artificiel (ex. 1, 101, 1001, 202601).
- **Évaluations** : 2 notes sur 20 par étudiant et par UE — Contrôle continu (`50 %`) et Examen final (`50 %`).
- **Moyenne UE** : `round(0.5 * note_cc + 0.5 * note_examen, 2)` lorsque les deux notes sont renseignées. Sinon `None` (`En attente`).
- **Validation UE** : `Validée` si moyenne ≥ `10/20`, `Non validée` si `< 10/20`.
- **Moyenne générale pondérée** : `∑(moyenne_ue × coeff_ue) / ∑(coeff_ue)` sur les UE évaluées.
- **Coefficients initiaux** (modifiables à chaud dans l'écran UE) : Gestion de projet `2`, Mathématiques `3`, Réseaux `3`, Programmation `4` (total `12`).
- **Mentions et décisions** : `Admis(e)` si toutes les UE sont évaluées et moyenne ≥ `10` (`Passable` 10–11,99 ; `Assez bien` 12–13,99 ; `Bien` 14–15,99 ; `Très bien` ≥ 16) ; `Ajourné(e)` si `< 10` ; `Partiel` si au moins une UE reste incomplète.

## 5. Sauvegarde et restauration
- **Sauvegarde à chaud** : `sqlite3.Connection.backup()` via `DatabaseManager.backup_to()`, garantissant un cliché transactionnel cohérent même si la base est ouverte.
- **Restauration sécurisée** : vérification `PRAGMA integrity_check`, vérification de la présence des 4 tables obligatoires, création automatique d'une copie `.db.before_restore` avant écrasement.

## 6. Compatibilité PyInstaller
Dans `application/config.py`, `getattr(sys, "frozen", False)` permet de résoudre `BASE_DIR` à côté de l'exécutable `.exe`, afin que le dossier `database/` reste persistant en dehors de l'archive temporaire `_MEIPASS`.

## 7. Exécution des tests
```powershell
python -m unittest discover -s tests -v
```

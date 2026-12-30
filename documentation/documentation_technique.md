# Documentation technique — GestÉtudiants B3 (Flet Desktop)

## 1. Vue d'ensemble
**GestÉtudiants B3** est une application Desktop hors ligne développée en **Python 3.12**, avec une interface graphique moderne **Flet** (rendu inspiré Flutter, `flet` / `flet-desktop`) et une base de données locale **SQLite 3**. Elle respecte une architecture en couches séparant strictement la persistance, les modèles métier, les contrôleurs et la couche graphique.

## 2. Architecture logicielle

```text
projet_gestion_etudiants/
├── application/
│   ├── main.py                  # Point d'entrée Flet Desktop (ft.run)
│   ├── config.py                # Paramètres globaux et règles (matricules 1–100, barème /20, pondérations)
│   ├── database/
│   │   ├── connection.py        # DatabaseManager (SQLite + PRAGMA foreign_keys, backup/restore)
│   │   └── schema.py            # Schéma DDL, migration sécurisée matricules [1..100], référentiels et démo
│   ├── models/
│   │   ├── filiere.py           # Entité Filiere + validation
│   │   ├── etudiant.py          # Entité Etudiant + valider_matricule() (entier 1 à 100 inclus)
│   │   ├── ue.py                # Entité UE + validation du coefficient
│   │   └── note.py              # Entité Note + parse_note() + fonctions de calcul académique
│   ├── controllers/             # Logique métier conservée intégralement
│   │   ├── filiere_controller.py
│   │   ├── etudiant_controller.py
│   │   ├── ue_controller.py
│   │   ├── note_controller.py
│   │   ├── resultat_controller.py
│   │   └── backup_controller.py
│   └── ui/                      # Nouvelle couche graphique Flet (minimaliste)
│       ├── theme.py             # Palette blanc cassé / gris très clair / vert sauge / beige doux
│       ├── app.py               # Shell GestEtudiantsApp + navigation latérale + FilePicker
│       ├── components/          # buttons, cards, dialogs, forms, sidebar, tables
│       └── pages/               # dashboard, etudiants, filieres, ues, notes, parametres
├── tests/                       # Tests unitaires, CRUD, validation 1–100, migration & intégration
├── diagrammes/                  # UML, MCD, MLD, maquettes et captures
├── documentation/               # Rapports académiques Word/PDF, guide utilisateur et résultats de tests
├── database/                    # Fichier gestion_etudiants.db et sauvegardes (backups/)
└── scripts/                     # Génération des diagrammes et rapports
```

## 3. Modèle de données SQLite
Contraintes activées sur chaque connexion via `PRAGMA foreign_keys = ON;`.

| Table | Clé primaire | Contraintes notables | Relations |
|---|---|---|---|
| `filieres` | `id_filiere` | `code` UNIQUE NOT NULL | 1,N vers `etudiants` |
| `etudiants` | `id_etudiant` | `matricule` INTEGER UNIQUE `CHECK (matricule >= 1 AND matricule <= 100)`, `sexe IN ('Masculin','Féminin')` | N,1 vers `filieres` (`ON DELETE RESTRICT`) |
| `ues` | `id_ue` | `code` UNIQUE, `intitule` UNIQUE, `coefficient > 0` | 1,N vers `notes` |
| `notes` | `id_note` | `UNIQUE(id_etudiant, id_ue)`, notes `NULL` ou `[0, 20]` | `etudiants` (`ON DELETE CASCADE`), `ues` (`ON DELETE RESTRICT`) |

## 4. Règles de gestion implémentées
- **Matricule** : nombre entier exclusivement compris entre **`1` et `100` inclus**, unique (aucun `0`, négatif, décimal, valeur `> 100` ou doublon). Validé côté formulaire Flet, côté modèle (`valider_matricule()`) et côté base SQLite (`CHECK`).
- **Migration sécurisée** : `migrate_matricule_constraint()` crée automatiquement une sauvegarde horodatée dans `database/backups/` avant de reconstruire la table `etudiants` avec la contrainte `[1, 100]`, tout en préservant intégralement `id_etudiant` et les notes associées.
- **Évaluations** : 2 notes sur 20 par étudiant et par UE — Contrôle continu (`50 %`) et Examen final (`50 %`).
- **Moyenne UE** : `round(0.5 * note_cc + 0.5 * note_examen, 2)` lorsque les deux notes sont renseignées. Sinon `None` (`En attente`).
- **Validation UE** : `Validée` si moyenne ≥ `10/20`, `Non validée` si `< 10/20`.
- **Moyenne générale pondérée** : `∑(moyenne_ue × coeff_ue) / ∑(coeff_ue)` sur les UE évaluées.
- **Coefficients initiaux** (modifiables à chaud) : Gestion de projet `2`, Mathématiques `3`, Réseaux `3`, Programmation `4` (total `12`).
- **Mentions et décisions** : `Admis(e)` si toutes les UE sont évaluées et moyenne ≥ `10` (`Passable` 10–11,99 ; `Assez bien` 12–13,99 ; `Bien` 14–15,99 ; `Très bien` ≥ 16) ; `Ajourné(e)` si `< 10` ; `Partiel` si au moins une UE reste incomplète.

## 5. Sauvegarde et restauration
- **Sauvegarde à chaud** : `sqlite3.Connection.backup()` via `DatabaseManager.backup_to()`.
- **Restauration sécurisée** : vérification `PRAGMA integrity_check`, vérification de la présence des 4 tables obligatoires, création automatique d'une copie `.db.before_restore` avant écrasement.

## 6. Lancement et tests
```powershell
pip install flet flet-desktop
python application\main.py
python -m unittest discover -s tests -v
```

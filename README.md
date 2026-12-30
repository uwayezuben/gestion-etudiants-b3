# GestÉtudiants B3 — Application Desktop de Gestion des Étudiants et des Notes (Flet)

Application Desktop moderne, minimaliste et professionnelle réalisée avec **Flet (Python)** — rendu inspiré de **Flutter** — et **SQLite 3** pour la gestion des étudiants et des notes des filières **Bachelor 3 IABD & GL**.

## Fonctionnalités principales

- **Tableau de bord** : effectif total, effectif IABD, effectif GL, nombre d'UE, moyenne de la promotion, taux de réussite, performance par UE et meilleurs résultats.
- **Étudiants** : tableau moderne épuré, recherche par nom ou matricule, filtrage par filière (`IABD`, `GL`), ajout, modification, suppression avec confirmation et accès rapide au bulletin.
- **Règle des matricules** : exclusivement des **entiers uniques compris entre `1` et `100` inclus** (aucun `0`, négatif, décimal, valeur `> 100` ou doublon). Contrôle côté formulaire, côté modèle et côté base SQLite (`CHECK (matricule >= 1 AND matricule <= 100)`).
- **Filières** : cartes épurées et gestion complète de `IABD` et `GL` (avec effectifs et moyennes calculées dynamiquement).
- **Unités d'enseignement** : gestion des 4 UE communes (*Gestion de projet* coeff. `2`, *Mathématiques* coeff. `3`, *Réseaux* coeff. `3`, *Programmation* coeff. `4`). La modification d'un coefficient recalcule instantanément les moyennes.
- **Notes & Résultats** : 3 onglets épurés — *Par étudiant & Bulletin* (export `.txt`), *Par UE* (statistiques de classe) et *Classement général* (export CSV compatible Excel UTF-8 BOM). Barème `/20`, **50 % CC + 50 % Examen**, validation `≥ 10/20`.
- **Paramètres** : sauvegarde à chaud SQLite, sauvegarde sous…, restauration vérifiée (`PRAGMA integrity_check` + copie `.before_restore`), historique local et rappel des règles actives.

## Direction artistique

Palette minimaliste de logiciel universitaire :
- Fond principal blanc cassé (`#F7F6F2`)
- Surfaces secondaires gris très clair (`#EFEFE9`)
- Accent vert sauge (`#6B8E71`)
- Éléments secondaires beige doux (`#EAE1D3`)
- Textes principaux gris foncé (`#2F3437`)

## Structure du projet

```text
projet_gestion_etudiants/
├── application/
│   ├── main.py                # Point d'entrée Flet Desktop
│   ├── config.py              # Règles métier (matricules 1–100, barème /20, pondérations)
│   ├── database/              # Connexion SQLite, schéma, migration sécurisée
│   ├── models/                # Validation métier et calculs académiques
│   ├── controllers/           # Logique CRUD, moyennes, exports et sauvegardes (inchangée)
│   └── ui/                    # Nouvelle couche graphique Flet modulaire
│       ├── theme.py
│       ├── app.py
│       ├── components/        # buttons, cards, dialogs, forms, sidebar, tables
│       └── pages/             # dashboard, etudiants, filieres, ues, notes, parametres
├── tests/                     # Tests unitaires, CRUD, validation 1–100, migration & intégration
├── database/                  # Base SQLite gestion_etudiants.db (+ backups/)
├── documentation/             # Rapports Word/PDF, guide utilisateur et doc technique
├── diagrammes/                # Diagrammes UML, MCD, MLD et maquettes
├── requirements.txt
└── README.md
```

## Installation et lancement

### 1. Installer la dépendance graphique Flet
```powershell
pip install flet
```

### 2. Lancer l'application Desktop
```powershell
python application\main.py
```

### 3. Lancer les tests automatisés
```powershell
python -m unittest discover -s tests -v
```

## Migration de la base de données existante

Lors du passage à la règle stricte des matricules `1–100`, une sauvegarde préalable automatique est créée dans `database/backups/` et les matricules existants `> 100` reçoivent les plus petits entiers libres entre `1` et `100` tout en préservant intégralement les identifiants internes et les 40 fiches de notes existantes (`101→3`, `102→4`, `150→5`, `204→6`, `1001→7`).

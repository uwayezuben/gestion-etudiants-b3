# GestÉtudiants B3 — Application Desktop de Gestion des Étudiants et des Notes

Application Desktop complète réalisée dans le cadre d'un projet de **Bachelor 3 (spécialité IABD)**, conçue et documentée selon les six activités de développement logiciel et les notions Scrum/UML du support de cours `Gestion_de_projetsv1.pdf` (Saliha Yacoub, Collège Lionel-Groulx).

## Fonctionnalités principales

- **Tableau de bord** : indicateurs clés (effectifs, moyenne générale, taux de réussite), graphiques de synthèse par UE, répartition par filière et par sexe, Top 5.
- **Gestion des étudiants** : ajout, modification, suppression avec confirmation, recherche par matricule ou nom, filtrage par filière (`IABD`, `GL`).
- **Matricules** : entiers strictement positifs et uniques (`>= 1`), **sans limite supérieure arbitraire**.
- **Gestion des filières** : `IABD` et `GL` préconfigurées, CRUD complet avec protection contre la suppression si des étudiants sont rattachés.
- **Gestion des UE communes** : *Gestion de projet* (coeff. 2), *Mathématiques* (coeff. 3), *Réseaux* (coeff. 3), *Programmation* (coeff. 4). Coefficients modifiables avec recalcul immédiat.
- **Gestion des notes** : saisie/modification **par étudiant** ou **par UE**, barème `/20`, 2 évaluations (**50 % Contrôle continu + 50 % Examen final**), validation automatique à `10/20`.
- **Résultats & bulletins** : classement général pondéré filtrable par filière, bulletin individuel détaillé, export **CSV (Excel UTF-8 BOM)** et relevé **.txt**.
- **Persistance & sécurité** : base de données **SQLite 3** (`database/gestion_etudiants.db`), intégrité référentielle active, **sauvegarde à chaud** et **restauration vérifiée**.

## Technologies utilisées

- **Python 3.12** (bibliothèque standard : `tkinter`, `ttk`, `sqlite3`, `csv`, `unittest`)
- **SQLite 3** (base embarquée persistante, zéro serveur à installer)
- **python-docx / matplotlib / Pillow** (génération des diagrammes et rapports)
- **PyInstaller** (empaquetage en exécutable Windows `.exe`)

## Structure du projet

```text
projet_gestion_etudiants/
├── application/        # Code source Desktop (config, database, models, controllers, views, main.py)
├── tests/              # Suite de tests unitaires et d'intégration
├── documentation/      # rapport_projet.docx, rapport_projet.pdf, guide_utilisateur.docx, documentation_technique.md
├── diagrammes/         # UML (cas d'utilisation, classes, séquences, activités), MCD, MLD, maquettes et captures
├── database/           # Base SQLite gestion_etudiants.db (+ backups/)
├── dist/               # Exécutable Windows (si compilé)
├── requirements.txt
└── README.md
```

## Installation et lancement

### 1. Lancer depuis les sources Python
```powershell
python application\main.py
```
Aucune installation de dépendance externe n'est nécessaire pour exécuter l'application elle-même.

### 2. Lancer les tests automatisés
```powershell
python -m unittest discover -s tests -v
```

### 3. Générer les diagrammes et rapports (optionnel)
```powershell
pip install -r requirements.txt
python scripts\generate_diagrams.py
python scripts\generate_reports.py
```

## Règles de calcul validées

- **Barème** : notes comprises entre `0` et `20`.
- **Moyenne d'une UE** : `0,50 × note_cc + 0,50 × note_examen` (calculée lorsque les deux notes sont renseignées).
- **Validation d'une UE** : `moyenne_ue ≥ 10/20`.
- **Moyenne générale** : moyenne pondérée par les coefficients des UE (`GP×2`, `MATH×3`, `RES×3`, `PROG×4`, total `12`).
- **Mentions** : *Passable* (`10–11,99`), *Assez bien* (`12–13,99`), *Bien* (`14–15,99`), *Très bien* (`16–20`), *Insuffisant* (`< 10`).

## Livrables documentaires

- `documentation/rapport_projet.docx` et `documentation/rapport_projet.pdf`
- `documentation/guide_utilisateur.docx`
- `documentation/documentation_technique.md`
- `diagrammes/` (UML, MCD, MLD, maquettes, captures d'écran réelles)

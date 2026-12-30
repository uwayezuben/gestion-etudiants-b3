# GestÉtudiants B3 — Application de Gestion des Étudiants et des Notes (HTML/CSS + Python/SQLite)

Interface moderne, minimaliste et élégante en **HTML / CSS / JavaScript**, servie instantanément par un backend **Python** (bibliothèque standard, **zéro installation `pip` requise**) connecté directement à la base de données **SQLite 3**.

## Lancer l'application (en 1 seconde)

```powershell
cd D:\B3\GestionProjet\projet_gestion_etudiants
python application\main.py
```

Le navigateur s'ouvre automatiquement sur `http://127.0.0.1:8765` avec toutes tes données existantes.

## Fonctionnalités

- **Tableau de bord** : total étudiants, effectif IABD, effectif GL, nombre d'UE, moyenne de la promotion, taux de réussite, performance par UE et meilleurs résultats.
- **Étudiants** : tableau moderne, recherche par nom ou matricule, filtre par filière (`IABD`, `GL`), ajout, modification, suppression avec confirmation et accès direct au bulletin.
- **Règle stricte des matricules** : nombres entiers uniques compris entre **`1` et `100` inclus** (aucun `0`, négatif, décimal, valeur `> 100` ou doublon). Validé côté interface JS, modèle Python et SQLite (`CHECK`).
- **Filières** : cartes épurées et gestion complète de `IABD` et `GL`.
- **Unités d'enseignement** : les 4 UE communes (*Gestion de projet* coeff. 2, *Mathématiques* coeff. 3, *Réseaux* coeff. 3, *Programmation* coeff. 4), coefficients modifiables avec recalcul immédiat.
- **Notes & Résultats** : saisie par étudiant (avec bulletin `.txt`), saisie par UE (avec stats), et classement général (export CSV Excel). Barème `/20`, **50 % CC + 50 % Examen**.
- **Paramètres** : sauvegarde rapide, téléchargement et restauration vérifiée de la base SQLite + rappel des règles.

## Direction artistique

Palette minimaliste universitaire :
- Fond principal blanc cassé (`#F7F6F2`)
- Surfaces secondaires gris très clair (`#EFEFE9`)
- Accent vert sauge (`#6B8E71`)
- Éléments secondaires beige doux (`#EAE1D3`)
- Textes principaux gris foncé (`#2F3437`)

## Tests automatisés

```powershell
python -m unittest discover -s tests -v
```

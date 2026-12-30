"""Contrôleur de calcul des moyennes, statistiques et synthèse des résultats."""

import csv
from pathlib import Path

from application.config import SEUIL_VALIDATION
from application.controllers.note_controller import NoteController
from application.database.connection import DatabaseManager
from application.models.note import (
    calculer_moyenne_generale,
    calculer_moyenne_ue,
    determiner_mention,
)


class ResultatController:
    """Fournit les bulletins, classements et statistiques du tableau de bord."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db
        self.note_ctrl = NoteController(db)

    def bulletin_etudiant(self, id_etudiant: int) -> dict:
        """Construit le relevé détaillé d'un étudiant avec sa moyenne générale pondérée."""
        with self.db.connect() as conn:
            etu = conn.execute(
                """
                SELECT e.id_etudiant, e.matricule, e.nom, e.sexe,
                       f.id_filiere, f.code AS code_filiere, f.libelle AS libelle_filiere
                FROM etudiants e
                INNER JOIN filieres f ON f.id_filiere = e.id_filiere
                WHERE e.id_etudiant = ?;
                """,
                (id_etudiant,),
            ).fetchone()
        if not etu:
            raise ValueError("Étudiant introuvable.")

        lignes_ue = self.note_ctrl.lister_notes_etudiant(id_etudiant)
        paires = [(l["moyenne"], l["coefficient"]) for l in lignes_ue]
        moyenne_gen = calculer_moyenne_generale(paires)
        nb_total = len(lignes_ue)
        nb_completes = sum(1 for l in lignes_ue if l["moyenne"] is not None)
        nb_validees = sum(1 for l in lignes_ue if l["statut"] == "Validée")
        total_coeff = sum(l["coefficient"] for l in lignes_ue)

        if nb_completes == 0:
            decision = "Non évalué(e)"
        elif nb_completes < nb_total:
            decision = "Partiel"
        elif moyenne_gen is not None and moyenne_gen >= SEUIL_VALIDATION:
            decision = "Admis(e)"
        else:
            decision = "Ajourné(e)"

        return {
            "id_etudiant": etu["id_etudiant"],
            "matricule": etu["matricule"],
            "nom": etu["nom"],
            "sexe": etu["sexe"],
            "code_filiere": etu["code_filiere"],
            "libelle_filiere": etu["libelle_filiere"],
            "ues": lignes_ue,
            "nb_ue_completes": nb_completes,
            "nb_ue_total": nb_total,
            "nb_ue_validees": nb_validees,
            "total_coefficients": round(total_coeff, 2),
            "moyenne_generale": moyenne_gen,
            "mention": determiner_mention(moyenne_gen) if nb_completes == nb_total else (
                f"Partiel ({nb_completes}/{nb_total})" if nb_completes > 0 else "Non évalué"
            ),
            "decision": decision,
        }

    def classement_general(self, id_filiere: int | None = None) -> list[dict]:
        """Retourne les résultats globaux des étudiants classés par moyenne décroissante."""
        requete = "SELECT id_etudiant FROM etudiants WHERE 1 = 1"
        params: list[object] = []
        if id_filiere is not None:
            requete += " AND id_filiere = ?"
            params.append(id_filiere)
        with self.db.connect() as conn:
            ids = [row["id_etudiant"] for row in conn.execute(requete, params).fetchall()]

        bulletins = [self.bulletin_etudiant(i) for i in ids]
        bulletins.sort(
            key=lambda b: (
                b["moyenne_generale"] is not None,
                b["moyenne_generale"] if b["moyenne_generale"] is not None else -1.0,
                -b["matricule"],
            ),
            reverse=True,
        )
        rang = 1
        for b in bulletins:
            if b["moyenne_generale"] is not None:
                b["rang"] = rang
                rang += 1
            else:
                b["rang"] = None
        return bulletins

    def statistiques_par_ue(self, id_ue: int, id_filiere: int | None = None) -> dict:
        """Calcule les indicateurs statistiques d'une UE (moyenne, min, max, taux de réussite)."""
        lignes = self.note_ctrl.lister_notes_par_ue(id_ue, id_filiere=id_filiere)
        moyennes = [l["moyenne"] for l in lignes if l["moyenne"] is not None]
        nb_total = len(lignes)
        nb_evalues = len(moyennes)
        nb_valides = sum(1 for m in moyennes if m >= SEUIL_VALIDATION)
        return {
            "nb_total": nb_total,
            "nb_evalues": nb_evalues,
            "nb_valides": nb_valides,
            "nb_non_valides": nb_evalues - nb_valides,
            "moyenne_classe": round(sum(moyennes) / nb_evalues, 2) if nb_evalues else None,
            "note_min": min(moyennes) if moyennes else None,
            "note_max": max(moyennes) if moyennes else None,
            "taux_reussite": round((nb_valides / nb_evalues) * 100, 1) if nb_evalues else 0.0,
        }

    def statistiques_globales(self) -> dict:
        """Calcule les indicateurs clés pour le tableau de bord."""
        with self.db.connect() as conn:
            nb_etudiants = conn.execute("SELECT COUNT(*) FROM etudiants;").fetchone()[0]
            nb_filieres = conn.execute("SELECT COUNT(*) FROM filieres;").fetchone()[0]
            nb_ues = conn.execute("SELECT COUNT(*) FROM ues;").fetchone()[0]
            repartition_filieres = [
                {"code": r["code"], "libelle": r["libelle"], "effectif": r["effectif"]}
                for r in conn.execute(
                    """
                    SELECT f.code, f.libelle, COUNT(e.id_etudiant) AS effectif
                    FROM filieres f
                    LEFT JOIN etudiants e ON e.id_filiere = f.id_filiere
                    GROUP BY f.id_filiere
                    ORDER BY f.code ASC;
                    """
                ).fetchall()
            ]
            repartition_sexe = {
                r["sexe"]: r["effectif"]
                for r in conn.execute(
                    "SELECT sexe, COUNT(*) AS effectif FROM etudiants GROUP BY sexe;"
                ).fetchall()
            }
            ues = conn.execute("SELECT id_ue, code, intitule, coefficient FROM ues ORDER BY id_ue;").fetchall()

        classement = self.classement_general()
        complets = [b for b in classement if b["decision"] in ("Admis(e)", "Ajourné(e)")]
        admis = sum(1 for b in complets if b["decision"] == "Admis(e)")
        moyennes_gen = [b["moyenne_generale"] for b in classement if b["moyenne_generale"] is not None]

        stats_ues = []
        for u in ues:
            st = self.statistiques_par_ue(u["id_ue"])
            st["code"] = u["code"]
            st["intitule"] = u["intitule"]
            st["coefficient"] = u["coefficient"]
            stats_ues.append(st)

        return {
            "nb_etudiants": nb_etudiants,
            "nb_filieres": nb_filieres,
            "nb_ues": nb_ues,
            "nb_admis": admis,
            "nb_complets": len(complets),
            "taux_reussite": round((admis / len(complets)) * 100, 1) if complets else 0.0,
            "moyenne_generale": round(sum(moyennes_gen) / len(moyennes_gen), 2) if moyennes_gen else None,
            "repartition_filieres": repartition_filieres,
            "repartition_sexe": repartition_sexe,
            "stats_ues": stats_ues,
            "top_etudiants": [b for b in classement if b["moyenne_generale"] is not None][:5],
        }

    def exporter_classement_csv(self, chemin_csv: str | Path, id_filiere: int | None = None) -> Path:
        """Exporte le classement général au format CSV (séparateur ';', UTF-8 BOM pour Excel)."""
        dest = Path(chemin_csv)
        dest.parent.mkdir(parents=True, exist_ok=True)
        classement = self.classement_general(id_filiere=id_filiere)
        with dest.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(
                [
                    "Rang",
                    "Matricule",
                    "Nom",
                    "Sexe",
                    "Filière",
                    "UE évaluées",
                    "UE validées",
                    "Moyenne générale (/20)",
                    "Mention",
                    "Décision",
                ]
            )
            for b in classement:
                writer.writerow(
                    [
                        b["rang"] if b["rang"] is not None else "-",
                        b["matricule"],
                        b["nom"],
                        b["sexe"],
                        b["code_filiere"],
                        f"{b['nb_ue_completes']}/{b['nb_ue_total']}",
                        b["nb_ue_validees"],
                        f"{b['moyenne_generale']:.2f}".replace(".", ",")
                        if b["moyenne_generale"] is not None
                        else "",
                        b["mention"],
                        b["decision"],
                    ]
                )
        return dest

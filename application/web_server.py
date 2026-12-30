"""Serveur HTTP local (stdlib Python) exposant la logique métier existante en API JSON.

Zéro dépendance externe : démarre instantanément et sert l'interface HTML/CSS/JS
connectée directement à la base SQLite existante et aux contrôleurs métier.
"""

from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import csv
import json
from pathlib import Path
import mimetypes
import sys
import urllib.parse

from application.config import (
    APP_NAME,
    APP_TITLE,
    APP_VERSION,
    MATRICULE_MAX,
    MATRICULE_MIN,
    NOTE_MAX,
    NOTE_MIN,
    POIDS_CC,
    POIDS_EXAMEN,
    SEUIL_VALIDATION,
    SEXES_AUTORISES,
)
from application.controllers import (
    BackupController,
    EtudiantController,
    FiliereController,
    NoteController,
    ResultatController,
    UEController,
)
from application.database import DatabaseManager, init_database, seed_demo_data

if getattr(sys, "frozen", False):
    WEB_DIR = Path(sys._MEIPASS) / "application" / "web"  # type: ignore[attr-defined]
else:
    WEB_DIR = Path(__file__).resolve().parent / "web"


class AppContext:
    """Regroupe la base SQLite et l'ensemble des contrôleurs métier existants."""

    def __init__(self, db_path: str | Path | None = None, load_demo_if_empty: bool = True) -> None:
        self.db = DatabaseManager(db_path)
        init_database(self.db, with_reference_data=True)
        if load_demo_if_empty:
            seed_demo_data(self.db)

        self.filiere_ctrl = FiliereController(self.db)
        self.etudiant_ctrl = EtudiantController(self.db)
        self.ue_ctrl = UEController(self.db)
        self.note_ctrl = NoteController(self.db)
        self.resultat_ctrl = ResultatController(self.db)
        self.backup_ctrl = BackupController(self.db)


def make_handler(ctx: AppContext):
    """Crée une classe de handler HTTP liée au contexte applicatif."""

    class AppHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args) -> None:
            # Silence verbose request logs in console
            return

        def _send_json(self, payload: object, status: int = HTTPStatus.OK) -> None:
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def _send_bytes(
            self,
            data: bytes,
            content_type: str,
            filename: str | None = None,
            status: int = HTTPStatus.OK,
        ) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            if filename:
                self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            self.end_headers()
            self.wfile.write(data)

        def _read_json(self) -> dict:
            length = int(self.headers.get("Content-Length", "0") or 0)
            if length == 0:
                return {}
            raw = self.rfile.read(length).decode("utf-8")
            return json.loads(raw)

        def _serve_static(self, path: str) -> None:
            rel = "index.html" if path in ("/", "") else path.lstrip("/")
            if ".." in rel:
                self._send_json({"error": "Chemin interdit."}, HTTPStatus.FORBIDDEN)
                return
            target = (WEB_DIR / rel).resolve()
            if not str(target).startswith(str(WEB_DIR.resolve())) or not target.is_file():
                self._send_json({"error": "Fichier introuvable."}, HTTPStatus.NOT_FOUND)
                return
            mime, _ = mimetypes.guess_type(str(target))
            if target.suffix == ".js":
                mime = "application/javascript; charset=utf-8"
            elif target.suffix == ".css":
                mime = "text/css; charset=utf-8"
            elif target.suffix == ".html":
                mime = "text/html; charset=utf-8"
            self._send_bytes(target.read_bytes(), mime or "application/octet-stream")

        def _handle_api(self, method: str, path: str, query: dict[str, list[str]]) -> None:
            try:
                # Meta / règles de gestion
                if method == "GET" and path == "/api/meta":
                    return self._send_json(
                        {
                            "app_name": APP_NAME,
                            "app_title": APP_TITLE,
                            "app_version": APP_VERSION,
                            "matricule_min": MATRICULE_MIN,
                            "matricule_max": MATRICULE_MAX,
                            "note_min": NOTE_MIN,
                            "note_max": NOTE_MAX,
                            "poids_cc": POIDS_CC,
                            "poids_examen": POIDS_EXAMEN,
                            "seuil_validation": SEUIL_VALIDATION,
                            "sexes": list(SEXES_AUTORISES),
                            "db_path": str(ctx.db.db_path),
                        }
                    )

                # Tableau de bord
                if method == "GET" and path == "/api/dashboard":
                    return self._send_json(ctx.resultat_ctrl.statistiques_globales())

                # Filières
                if method == "GET" and path == "/api/filieres":
                    filieres = ctx.filiere_ctrl.lister_filieres()
                    items = []
                    for f in filieres:
                        classement = ctx.resultat_ctrl.classement_general(id_filiere=f.id_filiere)
                        moys = [b["moyenne_generale"] for b in classement if b["moyenne_generale"] is not None]
                        items.append(
                            {
                                "id_filiere": f.id_filiere,
                                "code": f.code,
                                "libelle": f.libelle,
                                "description": f.description,
                                "nb_etudiants": f.nb_etudiants,
                                "moyenne_filiere": round(sum(moys) / len(moys), 2) if moys else None,
                            }
                        )
                    return self._send_json(items)

                if method == "POST" and path == "/api/filieres":
                    d = self._read_json()
                    f = ctx.filiere_ctrl.ajouter_filiere(
                        d.get("code", ""), d.get("libelle", ""), d.get("description", "")
                    )
                    return self._send_json(f.__dict__, HTTPStatus.CREATED)

                if path.startswith("/api/filieres/"):
                    fid = int(path.split("/")[3])
                    if method == "PUT":
                        d = self._read_json()
                        f = ctx.filiere_ctrl.modifier_filiere(
                            fid, d.get("code", ""), d.get("libelle", ""), d.get("description", "")
                        )
                        return self._send_json(f.__dict__)
                    if method == "DELETE":
                        ctx.filiere_ctrl.supprimer_filiere(fid)
                        return self._send_json({"ok": True})

                # Étudiants
                if method == "GET" and path == "/api/etudiants":
                    q = query.get("q", [""])[0]
                    fil_param = query.get("id_filiere", [""])[0]
                    id_fil = int(fil_param) if fil_param and fil_param != "ALL" else None
                    etus = ctx.etudiant_ctrl.lister_etudiants(recherche=q, id_filiere=id_fil)
                    return self._send_json([e.__dict__ for e in etus])

                if method == "POST" and path == "/api/etudiants":
                    d = self._read_json()
                    e = ctx.etudiant_ctrl.ajouter_etudiant(
                        d.get("matricule", ""),
                        d.get("nom", ""),
                        d.get("sexe", ""),
                        int(d.get("id_filiere") or 0),
                    )
                    return self._send_json(e.__dict__, HTTPStatus.CREATED)

                if path.startswith("/api/etudiants/"):
                    eid = int(path.split("/")[3])
                    if method == "PUT":
                        d = self._read_json()
                        e = ctx.etudiant_ctrl.modifier_etudiant(
                            eid,
                            d.get("matricule", ""),
                            d.get("nom", ""),
                            d.get("sexe", ""),
                            int(d.get("id_filiere") or 0),
                        )
                        return self._send_json(e.__dict__)
                    if method == "DELETE":
                        ctx.etudiant_ctrl.supprimer_etudiant(eid)
                        return self._send_json({"ok": True})

                # Unités d'enseignement
                if method == "GET" and path == "/api/ues":
                    ues = ctx.ue_ctrl.lister_ues()
                    items = []
                    for u in ues:
                        st = ctx.resultat_ctrl.statistiques_par_ue(u.id_ue)
                        items.append(
                            {
                                "id_ue": u.id_ue,
                                "code": u.code,
                                "intitule": u.intitule,
                                "coefficient": u.coefficient,
                                "description": u.description,
                                "stats": st,
                            }
                        )
                    return self._send_json(items)

                if method == "POST" and path == "/api/ues":
                    d = self._read_json()
                    u = ctx.ue_ctrl.ajouter_ue(
                        d.get("code", ""),
                        d.get("intitule", ""),
                        d.get("coefficient", ""),
                        d.get("description", ""),
                    )
                    return self._send_json(u.__dict__, HTTPStatus.CREATED)

                if path.startswith("/api/ues/"):
                    uid = int(path.split("/")[3])
                    if method == "PUT":
                        d = self._read_json()
                        u = ctx.ue_ctrl.modifier_ue(
                            uid,
                            d.get("code", ""),
                            d.get("intitule", ""),
                            d.get("coefficient", ""),
                            d.get("description", ""),
                        )
                        return self._send_json(u.__dict__)
                    if method == "DELETE":
                        ctx.ue_ctrl.supprimer_ue(uid)
                        return self._send_json({"ok": True})

                # Notes & Résultats
                if method == "GET" and path.startswith("/api/bulletin/"):
                    eid = int(path.split("/")[3])
                    return self._send_json(ctx.resultat_ctrl.bulletin_etudiant(eid))

                if method == "GET" and path.startswith("/api/notes/ue/"):
                    uid = int(path.split("/")[4])
                    fil_param = query.get("id_filiere", [""])[0]
                    id_fil = int(fil_param) if fil_param and fil_param != "ALL" else None
                    return self._send_json(
                        {
                            "rows": ctx.note_ctrl.lister_notes_par_ue(uid, id_filiere=id_fil),
                            "stats": ctx.resultat_ctrl.statistiques_par_ue(uid, id_filiere=id_fil),
                        }
                    )

                if method == "POST" and path == "/api/notes":
                    d = self._read_json()
                    n = ctx.note_ctrl.enregistrer_note(
                        int(d.get("id_etudiant") or 0),
                        int(d.get("id_ue") or 0),
                        d.get("note_cc"),
                        d.get("note_examen"),
                    )
                    return self._send_json(
                        {
                            "id_note": n.id_note,
                            "note_cc": n.note_cc,
                            "note_examen": n.note_examen,
                            "moyenne": n.moyenne,
                            "statut": n.statut,
                        }
                    )

                if method == "DELETE" and path == "/api/notes":
                    eid = int(query.get("id_etudiant", ["0"])[0])
                    uid = int(query.get("id_ue", ["0"])[0])
                    ctx.note_ctrl.supprimer_note(eid, uid)
                    return self._send_json({"ok": True})

                if method == "GET" and path == "/api/classement":
                    fil_param = query.get("id_filiere", [""])[0]
                    id_fil = int(fil_param) if fil_param and fil_param != "ALL" else None
                    return self._send_json(ctx.resultat_ctrl.classement_general(id_filiere=id_fil))

                # Exports
                if method == "GET" and path == "/api/export/classement.csv":
                    fil_param = query.get("id_filiere", [""])[0]
                    id_fil = int(fil_param) if fil_param and fil_param != "ALL" else None
                    classement = ctx.resultat_ctrl.classement_general(id_filiere=id_fil)
                    buf = io.StringIO()
                    writer = csv.writer(buf, delimiter=";")
                    writer.writerow(
                        ["Rang", "Matricule", "Nom", "Sexe", "Filière", "UE évaluées", "UE validées", "Moyenne /20", "Mention", "Décision"]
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
                                f"{b['moyenne_generale']:.2f}".replace(".", ",") if b["moyenne_generale"] is not None else "",
                                b["mention"],
                                b["decision"],
                            ]
                        )
                    return self._send_bytes(
                        buf.getvalue().encode("utf-8-sig"),
                        "text/csv; charset=utf-8",
                        filename="classement_b3.csv",
                    )

                if method == "GET" and path.startswith("/api/export/bulletin/"):
                    eid = int(path.split("/")[4])
                    b = ctx.resultat_ctrl.bulletin_etudiant(eid)

                    def fmt(v):
                        return "—" if v is None else f"{v:.2f}".replace(".", ",")

                    lines = [
                        "============================================================",
                        "             RELEVÉ DE NOTES — BACHELOR 3",
                        "============================================================",
                        f"Matricule : {b['matricule']}",
                        f"Nom       : {b['nom']}",
                        f"Sexe      : {b['sexe']}",
                        f"Filière   : {b['code_filiere']} — {b['libelle_filiere']}",
                        "------------------------------------------------------------",
                        f"{'Code':<6} {'Unité d\'enseignement':<24} {'Coeff':>5} {'CC':>6} {'Exam':>6} {'Moy':>6} {'Statut'}",
                        "------------------------------------------------------------",
                    ]
                    for u in b["ues"]:
                        lines.append(
                            f"{u['code_ue']:<6} {u['intitule_ue']:<24} {u['coefficient']:>5g} "
                            f"{fmt(u['note_cc']):>6} {fmt(u['note_examen']):>6} {fmt(u['moyenne']):>6} {u['statut']}"
                        )
                    lines.extend(
                        [
                            "------------------------------------------------------------",
                            f"Moyenne générale pondérée : {fmt(b['moyenne_generale'])} / 20",
                            f"Mention                   : {b['mention']}",
                            f"Décision                  : {b['decision']}",
                            "============================================================",
                        ]
                    )
                    return self._send_bytes(
                        "\n".join(lines).encode("utf-8"),
                        "text/plain; charset=utf-8",
                        filename=f"bulletin_{b['matricule']}.txt",
                    )

                # Sauvegardes
                if method == "GET" and path == "/api/backups":
                    items = []
                    for p in ctx.backup_ctrl.lister_sauvegardes():
                        st = p.stat()
                        items.append(
                            {
                                "name": p.name,
                                "date": datetime.fromtimestamp(st.st_mtime).strftime("%d/%m/%Y %H:%M:%S"),
                                "size_kb": round(st.st_size / 1024, 1),
                            }
                        )
                    return self._send_json(items)

                if method == "POST" and path == "/api/backups":
                    dest = ctx.backup_ctrl.creer_sauvegarde()
                    return self._send_json({"name": dest.name, "path": str(dest)}, HTTPStatus.CREATED)

                if method == "POST" and path == "/api/backups/restore":
                    d = self._read_json()
                    name = Path(d.get("name", "")).name
                    src = ctx.backup_ctrl.backup_dir / name
                    ctx.backup_ctrl.restaurer_sauvegarde(src)
                    return self._send_json({"ok": True, "name": name})

                if method == "GET" and path.startswith("/api/backups/download/"):
                    name = Path(urllib.parse.unquote(path.split("/")[4])).name
                    target = ctx.backup_ctrl.backup_dir / name
                    if not target.is_file():
                        return self._send_json({"error": "Sauvegarde introuvable."}, HTTPStatus.NOT_FOUND)
                    return self._send_bytes(
                        target.read_bytes(),
                        "application/octet-stream",
                        filename=name,
                    )

                return self._send_json({"error": f"Route inconnue : {method} {path}"}, HTTPStatus.NOT_FOUND)
            except ValueError as exc:
                return self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
            except FileNotFoundError as exc:
                return self._send_json({"error": str(exc)}, HTTPStatus.NOT_FOUND)
            except Exception as exc:
                return self._send_json({"error": f"Erreur interne : {exc}"}, HTTPStatus.INTERNAL_SERVER_ERROR)

        def do_GET(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path.startswith("/api/"):
                self._handle_api("GET", parsed.path, urllib.parse.parse_qs(parsed.query))
            else:
                self._serve_static(parsed.path)

        def do_POST(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            self._handle_api("POST", parsed.path, urllib.parse.parse_qs(parsed.query))

        def do_PUT(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            self._handle_api("PUT", parsed.path, urllib.parse.parse_qs(parsed.query))

        def do_DELETE(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            self._handle_api("DELETE", parsed.path, urllib.parse.parse_qs(parsed.query))

    return AppHandler


def create_server(host: str = "127.0.0.1", port: int = 0, db_path: str | Path | None = None) -> ThreadingHTTPServer:
    """Instancie le serveur HTTP local (port=0 choisit automatiquement un port libre)."""
    ctx = AppContext(db_path=db_path)
    return ThreadingHTTPServer((host, port), make_handler(ctx))

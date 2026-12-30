"""Vue Consultation des Résultats (classement général et bulletin individuel)."""

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from application.views.theme import (
    CARD_BG,
    DANGER,
    FONT_BODY,
    FONT_BODY_BOLD,
    FONT_KPI,
    FONT_SECTION,
    FONT_SMALL,
    PAGE_BG,
    PRIMARY,
    SUCCESS,
    TEXT_MUTED,
    TEXT_PRIMARY,
    WARNING,
    create_card,
    format_note,
    make_page_header,
)


class ResultatsView(tk.Frame):
    """Affiche les classements généraux, statistiques et bulletins individuels."""

    def __init__(self, parent: tk.Widget, app) -> None:
        super().__init__(parent, bg=PAGE_BG)
        self.app = app
        self.filiere_filter_map: dict[str, int | None] = {"Toutes": None}
        self.etu_map: dict[str, int] = {}
        self._build_ui()

    def _build_ui(self) -> None:
        make_page_header(
            self,
            "Consultation des résultats",
            "Classement général pondéré (GP×2, Maths×3, Réseaux×3, Prog×4), décisions académiques et bulletins individuels.",
        ).pack(fill="x", padx=20, pady=(18, 10))

        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=20, pady=(0, 18))

        self.tab_classement = tk.Frame(self.nb, bg=PAGE_BG)
        self.tab_bulletin = tk.Frame(self.nb, bg=PAGE_BG)
        self.nb.add(self.tab_classement, text="  Classement général  ")
        self.nb.add(self.tab_bulletin, text="  Bulletin individuel  ")

        self._build_tab_classement()
        self._build_tab_bulletin()

    def _build_tab_classement(self) -> None:
        card = create_card(self.tab_classement, padding=16)
        card.pack(fill="both", expand=True, pady=(10, 0))
        f = card.inner

        bar = tk.Frame(f, bg=CARD_BG)
        bar.pack(fill="x", pady=(0, 12))
        tk.Label(bar, text="Filtrer par filière :", font=FONT_BODY_BOLD, bg=CARD_BG).pack(side="left", padx=(0, 6))
        self.var_fil = tk.StringVar(value="Toutes")
        self.cb_fil = ttk.Combobox(bar, textvariable=self.var_fil, state="readonly", width=16)
        self.cb_fil.pack(side="left", padx=(0, 12))
        self.cb_fil.bind("<<ComboboxSelected>>", lambda _e: self._charger_classement())

        ttk.Button(bar, text="Exporter en CSV (Excel)", style="Success.TButton", command=self._export_csv).pack(
            side="right"
        )
        ttk.Button(bar, text="Voir bulletin", style="Secondary.TButton", command=self._voir_bulletin_selection).pack(
            side="right", padx=(0, 8)
        )

        tf = tk.Frame(f, bg=CARD_BG)
        tf.pack(fill="both", expand=True)
        cols = ("rang", "matricule", "nom", "sexe", "filiere", "evaluees", "validees", "moyenne", "mention", "decision")
        self.tree = ttk.Treeview(tf, columns=cols, show="headings", selectmode="browse")
        for cid, txt, w, anchor in (
            ("rang", "Rang", 55, "center"),
            ("matricule", "Matricule", 80, "center"),
            ("nom", "Nom", 180, "w"),
            ("sexe", "Sexe", 80, "center"),
            ("filiere", "Filière", 70, "center"),
            ("evaluees", "UE éval.", 70, "center"),
            ("validees", "UE valid.", 70, "center"),
            ("moyenne", "Moyenne /20", 95, "center"),
            ("mention", "Mention", 105, "center"),
            ("decision", "Décision", 95, "center"),
        ):
            self.tree.heading(cid, text=txt)
            self.tree.column(cid, width=w, anchor=anchor)

        sb = ttk.Scrollbar(tf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.tag_configure("admis", foreground=SUCCESS)
        self.tree.tag_configure("ajourne", foreground=DANGER)
        self.tree.tag_configure("partiel", foreground=WARNING)

        self.lbl_resume = tk.Label(f, text="", font=FONT_SMALL, bg=CARD_BG, fg=TEXT_MUTED)
        self.lbl_resume.pack(anchor="w", pady=(8, 0))

    def _build_tab_bulletin(self) -> None:
        card = create_card(self.tab_bulletin, padding=16)
        card.pack(fill="both", expand=True, pady=(10, 0))
        f = card.inner

        bar = tk.Frame(f, bg=CARD_BG)
        bar.pack(fill="x", pady=(0, 14))
        tk.Label(bar, text="Sélectionner un étudiant :", font=FONT_BODY_BOLD, bg=CARD_BG).pack(
            side="left", padx=(0, 8)
        )
        self.var_etu = tk.StringVar()
        self.cb_etu = ttk.Combobox(bar, textvariable=self.var_etu, state="readonly", width=44)
        self.cb_etu.pack(side="left")
        self.cb_etu.bind("<<ComboboxSelected>>", lambda _e: self._charger_bulletin())

        ttk.Button(bar, text="Exporter le relevé (.txt)", style="Secondary.TButton", command=self._export_bulletin_txt).pack(
            side="right"
        )

        # Carte identité étudiant
        info_frame = tk.Frame(f, bg="#F1F5F9", padx=14, pady=10)
        info_frame.pack(fill="x", pady=(0, 12))
        self.lbl_bul_ident = tk.Label(
            info_frame, text="—", font=FONT_SECTION, bg="#F1F5F9", fg=TEXT_PRIMARY
        )
        self.lbl_bul_ident.pack(anchor="w")
        self.lbl_bul_sub = tk.Label(
            info_frame, text="—", font=FONT_BODY, bg="#F1F5F9", fg=TEXT_MUTED
        )
        self.lbl_bul_sub.pack(anchor="w", pady=(2, 0))

        cols = ("code", "intitule", "coeff", "cc", "examen", "moyenne", "pondere", "statut")
        self.tree_bul = ttk.Treeview(f, columns=cols, show="headings", height=6)
        for cid, txt, w, anchor in (
            ("code", "Code", 70, "center"),
            ("intitule", "Unité d'enseignement", 220, "w"),
            ("coeff", "Coeff.", 65, "center"),
            ("cc", "CC /20", 85, "center"),
            ("examen", "Examen /20", 90, "center"),
            ("moyenne", "Moy. UE", 90, "center"),
            ("pondere", "Points pond.", 95, "center"),
            ("statut", "Statut", 105, "center"),
        ):
            self.tree_bul.heading(cid, text=txt)
            self.tree_bul.column(cid, width=w, anchor=anchor)
        self.tree_bul.pack(fill="both", expand=True, pady=(0, 14))
        self.tree_bul.tag_configure("ok", foreground=SUCCESS)
        self.tree_bul.tag_configure("ko", foreground=DANGER)

        # Pied de bulletin
        footer = tk.Frame(f, bg=CARD_BG)
        footer.pack(fill="x")
        self.lbl_bul_moy = tk.Label(footer, text="—", font=FONT_KPI, bg=CARD_BG, fg=PRIMARY)
        self.lbl_bul_moy.pack(side="left")
        self.lbl_bul_dec = tk.Label(footer, text="", font=FONT_SECTION, bg=CARD_BG, fg=TEXT_PRIMARY)
        self.lbl_bul_dec.pack(side="right")

    def refresh(self) -> None:
        self.filiere_filter_map = {"Toutes": None}
        for fil in self.app.filiere_ctrl.lister_filieres():
            self.filiere_filter_map[fil.code] = fil.id_filiere
        self.cb_fil["values"] = list(self.filiere_filter_map.keys())
        if self.var_fil.get() not in self.filiere_filter_map:
            self.var_fil.set("Toutes")

        etudiants = self.app.etudiant_ctrl.lister_etudiants()
        self.etu_map = {f"{e.matricule} — {e.nom} ({e.code_filiere})": e.id_etudiant for e in etudiants if e.id_etudiant}
        labels = list(self.etu_map.keys())
        self.cb_etu["values"] = labels
        if labels and self.var_etu.get() not in self.etu_map:
            self.var_etu.set(labels[0])

        self._charger_classement()
        self._charger_bulletin()

    def focus_student_bulletin(self, id_etudiant: int) -> None:
        self.refresh()
        for label, eid in self.etu_map.items():
            if eid == id_etudiant:
                self.var_etu.set(label)
                break
        self.nb.select(self.tab_bulletin)
        self._charger_bulletin()

    def _charger_classement(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        id_fil = self.filiere_filter_map.get(self.var_fil.get())
        classement = self.app.resultat_ctrl.classement_general(id_filiere=id_fil)
        admis = sum(1 for b in classement if b["decision"] == "Admis(e)")
        complets = sum(1 for b in classement if b["decision"] in ("Admis(e)", "Ajourné(e)"))
        for b in classement:
            tag = (
                "admis" if b["decision"] == "Admis(e)"
                else "ajourne" if b["decision"] == "Ajourné(e)"
                else "partiel" if b["decision"] == "Partiel"
                else ""
            )
            self.tree.insert(
                "",
                "end",
                iid=str(b["id_etudiant"]),
                values=(
                    b["rang"] if b["rang"] is not None else "—",
                    b["matricule"],
                    b["nom"],
                    b["sexe"],
                    b["code_filiere"],
                    f"{b['nb_ue_completes']}/{b['nb_ue_total']}",
                    b["nb_ue_validees"],
                    format_note(b["moyenne_generale"]),
                    b["mention"],
                    b["decision"],
                ),
                tags=(tag,),
            )
        taux = (admis / complets * 100) if complets else 0.0
        self.lbl_resume.config(
            text=f"{len(classement)} étudiant(s) affichés | {complets} dossier(s) complets | "
            f"{admis} admis(e)s | Taux de réussite : {taux:.1f} %"
        )

    def _voir_bulletin_selection(self) -> None:
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Sélection requise", "Sélectionnez un étudiant dans le classement.", parent=self)
            return
        self.focus_student_bulletin(int(sel[0]))

    def _charger_bulletin(self) -> None:
        for item in self.tree_bul.get_children():
            self.tree_bul.delete(item)
        id_etu = self.etu_map.get(self.var_etu.get())
        if not id_etu:
            self.lbl_bul_ident.config(text="Aucun étudiant sélectionné")
            self.lbl_bul_sub.config(text="")
            self.lbl_bul_moy.config(text="—")
            self.lbl_bul_dec.config(text="")
            return
        b = self.app.resultat_ctrl.bulletin_etudiant(id_etu)
        self.lbl_bul_ident.config(text=f"{b['nom']}  —  Matricule : {b['matricule']}")
        self.lbl_bul_sub.config(
            text=f"Sexe : {b['sexe']}   |   Filière : {b['code_filiere']} ({b['libelle_filiere']})   |   "
            f"UE évaluées : {b['nb_ue_completes']}/{b['nb_ue_total']}"
        )
        for row in b["ues"]:
            pts = (row["moyenne"] * row["coefficient"]) if row["moyenne"] is not None else None
            tag = "ok" if row["statut"] == "Validée" else ("ko" if row["statut"] == "Non validée" else "")
            self.tree_bul.insert(
                "",
                "end",
                values=(
                    row["code_ue"],
                    row["intitule_ue"],
                    f"{row['coefficient']:g}",
                    format_note(row["note_cc"]),
                    format_note(row["note_examen"]),
                    format_note(row["moyenne"]),
                    format_note(pts),
                    row["statut"],
                ),
                tags=(tag,),
            )
        moy = b["moyenne_generale"]
        self.lbl_bul_moy.config(
            text=f"Moyenne : {format_note(moy)} /20" if moy is not None else "Non évalué",
            fg=SUCCESS if (moy is not None and moy >= 10) else (DANGER if moy is not None else TEXT_MUTED),
        )
        self.lbl_bul_dec.config(text=f"Mention : {b['mention']}   |   Décision : {b['decision']}")

    def _export_csv(self) -> None:
        id_fil = self.filiere_filter_map.get(self.var_fil.get())
        default_name = f"classement_{self.var_fil.get().lower()}.csv"
        chemin = filedialog.asksaveasfilename(
            parent=self,
            title="Exporter le classement en CSV",
            defaultextension=".csv",
            initialfile=default_name,
            filetypes=[("Fichier CSV", "*.csv")],
        )
        if not chemin:
            return
        self.app.resultat_ctrl.exporter_classement_csv(chemin, id_filiere=id_fil)
        self.app.set_status(f"Classement exporté : {chemin}")
        messagebox.showinfo("Export réussi", f"Le classement a été exporté vers :\n{chemin}", parent=self)

    def _export_bulletin_txt(self) -> None:
        id_etu = self.etu_map.get(self.var_etu.get())
        if not id_etu:
            return
        b = self.app.resultat_ctrl.bulletin_etudiant(id_etu)
        chemin = filedialog.asksaveasfilename(
            parent=self,
            title="Exporter le relevé de notes",
            defaultextension=".txt",
            initialfile=f"bulletin_{b['matricule']}.txt",
            filetypes=[("Fichier texte", "*.txt")],
        )
        if not chemin:
            return
        lignes = [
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
            lignes.append(
                f"{u['code_ue']:<6} {u['intitule_ue']:<24} {u['coefficient']:>5g} "
                f"{format_note(u['note_cc']):>6} {format_note(u['note_examen']):>6} "
                f"{format_note(u['moyenne']):>6} {u['statut']}"
            )
        lignes.extend(
            [
                "------------------------------------------------------------",
                f"Moyenne générale pondérée : {format_note(b['moyenne_generale'])} / 20",
                f"Mention                   : {b['mention']}",
                f"Décision                  : {b['decision']}",
                "============================================================",
            ]
        )
        Path(chemin).write_text("\n".join(lignes), encoding="utf-8")
        self.app.set_status(f"Bulletin exporté : {chemin}")
        messagebox.showinfo("Export réussi", f"Relevé enregistré vers :\n{chemin}", parent=self)

"""Vue Gestion des Notes (saisie par étudiant et saisie/consultation par UE)."""

import tkinter as tk
from tkinter import messagebox, ttk

from application.views.theme import (
    CARD_BG,
    DANGER,
    FONT_BODY_BOLD,
    FONT_SECTION,
    FONT_SMALL,
    PAGE_BG,
    SUCCESS,
    TEXT_MUTED,
    TEXT_PRIMARY,
    create_card,
    format_note,
    make_page_header,
)


class NotesView(tk.Frame):
    """Permet d'enregistrer et modifier les notes CC (50%) et Examen (50%) sur 20."""

    def __init__(self, parent: tk.Widget, app) -> None:
        super().__init__(parent, bg=PAGE_BG)
        self.app = app
        self.etu_map: dict[str, int] = {}
        self.ue_map: dict[str, int] = {}
        self.filiere_filter_map: dict[str, int | None] = {"Toutes": None}
        self._selected_ue_tab1: int | None = None
        self._selected_etu_tab2: int | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        make_page_header(
            self,
            "Gestion des notes",
            "Saisir et modifier les notes sur 20 (50 % Contrôle continu + 50 % Examen final — Validation ≥ 10/20).",
        ).pack(fill="x", padx=20, pady=(18, 10))

        self.nb = ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=20, pady=(0, 18))

        self.tab_etu = tk.Frame(self.nb, bg=PAGE_BG)
        self.tab_ue = tk.Frame(self.nb, bg=PAGE_BG)
        self.nb.add(self.tab_etu, text="  Par étudiant  ")
        self.nb.add(self.tab_ue, text="  Par UE  ")

        self._build_tab_etudiant()
        self._build_tab_ue()

    def _build_tab_etudiant(self) -> None:
        card = create_card(self.tab_etu, padding=16)
        card.pack(fill="both", expand=True, pady=(10, 0))
        f = card.inner

        top = tk.Frame(f, bg=CARD_BG)
        top.pack(fill="x", pady=(0, 12))
        tk.Label(top, text="Étudiant :", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY).pack(
            side="left", padx=(0, 8)
        )
        self.var_etu = tk.StringVar()
        self.cb_etu = ttk.Combobox(top, textvariable=self.var_etu, state="readonly", width=44)
        self.cb_etu.pack(side="left")
        self.cb_etu.bind("<<ComboboxSelected>>", lambda _e: self._charger_notes_etudiant())

        self.lbl_etu_moy = tk.Label(top, text="", font=FONT_SECTION, bg=CARD_BG, fg=SUCCESS)
        self.lbl_etu_moy.pack(side="right")

        # Tableau UE de l'étudiant
        cols = ("code", "intitule", "coeff", "cc", "examen", "moyenne", "statut")
        self.tree_etu = ttk.Treeview(f, columns=cols, show="headings", height=6, selectmode="browse")
        for cid, txt, width, anchor in (
            ("code", "Code", 70, "center"),
            ("intitule", "Unité d'enseignement", 220, "w"),
            ("coeff", "Coeff.", 65, "center"),
            ("cc", "CC /20 (50%)", 105, "center"),
            ("examen", "Examen /20 (50%)", 115, "center"),
            ("moyenne", "Moyenne UE", 105, "center"),
            ("statut", "Statut", 110, "center"),
        ):
            self.tree_etu.heading(cid, text=txt)
            self.tree_etu.column(cid, width=width, anchor=anchor)
        self.tree_etu.pack(fill="both", expand=True, pady=(0, 12))
        self.tree_etu.tag_configure("ok", foreground=SUCCESS)
        self.tree_etu.tag_configure("ko", foreground=DANGER)
        self.tree_etu.bind("<<TreeviewSelect>>", self._on_select_tab1)

        # Barre de saisie
        edit = tk.Frame(f, bg=CARD_BG)
        edit.pack(fill="x")
        self.lbl_edit_ue = tk.Label(
            edit, text="Sélectionnez une UE dans le tableau", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY
        )
        self.lbl_edit_ue.pack(side="left", padx=(0, 14))

        tk.Label(edit, text="CC /20 :", font=FONT_BODY_BOLD, bg=CARD_BG).pack(side="left", padx=(0, 4))
        self.var_t1_cc = tk.StringVar()
        ttk.Entry(edit, textvariable=self.var_t1_cc, width=9).pack(side="left", padx=(0, 12))

        tk.Label(edit, text="Examen /20 :", font=FONT_BODY_BOLD, bg=CARD_BG).pack(side="left", padx=(0, 4))
        self.var_t1_exam = tk.StringVar()
        ttk.Entry(edit, textvariable=self.var_t1_exam, width=9).pack(side="left", padx=(0, 12))

        ttk.Button(edit, text="Enregistrer", style="Primary.TButton", command=self._save_tab1).pack(
            side="left", padx=(0, 6)
        )
        ttk.Button(edit, text="Supprimer la note", style="Danger.TButton", command=self._delete_tab1).pack(
            side="left"
        )

    def _build_tab_ue(self) -> None:
        card = create_card(self.tab_ue, padding=16)
        card.pack(fill="both", expand=True, pady=(10, 0))
        f = card.inner

        top = tk.Frame(f, bg=CARD_BG)
        top.pack(fill="x", pady=(0, 12))

        tk.Label(top, text="UE :", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY).pack(
            side="left", padx=(0, 6)
        )
        self.var_ue = tk.StringVar()
        self.cb_ue = ttk.Combobox(top, textvariable=self.var_ue, state="readonly", width=32)
        self.cb_ue.pack(side="left", padx=(0, 14))
        self.cb_ue.bind("<<ComboboxSelected>>", lambda _e: self._charger_notes_ue())

        tk.Label(top, text="Filière :", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY).pack(
            side="left", padx=(0, 6)
        )
        self.var_t2_fil = tk.StringVar(value="Toutes")
        self.cb_t2_fil = ttk.Combobox(top, textvariable=self.var_t2_fil, state="readonly", width=12)
        self.cb_t2_fil.pack(side="left")
        self.cb_t2_fil.bind("<<ComboboxSelected>>", lambda _e: self._charger_notes_ue())

        self.lbl_ue_stats = tk.Label(top, text="", font=FONT_SMALL, bg=CARD_BG, fg=TEXT_MUTED)
        self.lbl_ue_stats.pack(side="right")

        table_frame = tk.Frame(f, bg=CARD_BG)
        table_frame.pack(fill="both", expand=True, pady=(0, 12))

        cols = ("matricule", "nom", "filiere", "cc", "examen", "moyenne", "statut")
        self.tree_ue = ttk.Treeview(table_frame, columns=cols, show="headings", selectmode="browse")
        for cid, txt, width, anchor in (
            ("matricule", "Matricule", 85, "center"),
            ("nom", "Étudiant", 220, "w"),
            ("filiere", "Filière", 75, "center"),
            ("cc", "CC /20 (50%)", 105, "center"),
            ("examen", "Examen /20 (50%)", 115, "center"),
            ("moyenne", "Moyenne UE", 105, "center"),
            ("statut", "Statut", 105, "center"),
        ):
            self.tree_ue.heading(cid, text=txt)
            self.tree_ue.column(cid, width=width, anchor=anchor)

        sb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree_ue.yview)
        self.tree_ue.configure(yscrollcommand=sb.set)
        self.tree_ue.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree_ue.tag_configure("ok", foreground=SUCCESS)
        self.tree_ue.tag_configure("ko", foreground=DANGER)
        self.tree_ue.bind("<<TreeviewSelect>>", self._on_select_tab2)

        edit = tk.Frame(f, bg=CARD_BG)
        edit.pack(fill="x")
        self.lbl_edit_etu = tk.Label(
            edit, text="Sélectionnez un étudiant dans le tableau", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY
        )
        self.lbl_edit_etu.pack(side="left", padx=(0, 14))

        tk.Label(edit, text="CC /20 :", font=FONT_BODY_BOLD, bg=CARD_BG).pack(side="left", padx=(0, 4))
        self.var_t2_cc = tk.StringVar()
        ttk.Entry(edit, textvariable=self.var_t2_cc, width=9).pack(side="left", padx=(0, 12))

        tk.Label(edit, text="Examen /20 :", font=FONT_BODY_BOLD, bg=CARD_BG).pack(side="left", padx=(0, 4))
        self.var_t2_exam = tk.StringVar()
        ttk.Entry(edit, textvariable=self.var_t2_exam, width=9).pack(side="left", padx=(0, 12))

        ttk.Button(edit, text="Enregistrer", style="Primary.TButton", command=self._save_tab2).pack(
            side="left", padx=(0, 6)
        )
        ttk.Button(edit, text="Supprimer la note", style="Danger.TButton", command=self._delete_tab2).pack(
            side="left"
        )

    def refresh(self) -> None:
        etudiants = self.app.etudiant_ctrl.lister_etudiants()
        self.etu_map = {f"{e.matricule} — {e.nom} ({e.code_filiere})": e.id_etudiant for e in etudiants if e.id_etudiant}
        etu_labels = list(self.etu_map.keys())
        self.cb_etu["values"] = etu_labels
        if etu_labels and self.var_etu.get() not in self.etu_map:
            self.var_etu.set(etu_labels[0])

        ues = self.app.ue_ctrl.lister_ues()
        self.ue_map = {f"{u.code} — {u.intitule} (coeff {u.coefficient:g})": u.id_ue for u in ues if u.id_ue}
        ue_labels = list(self.ue_map.keys())
        self.cb_ue["values"] = ue_labels
        if ue_labels and self.var_ue.get() not in self.ue_map:
            self.var_ue.set(ue_labels[0])

        self.filiere_filter_map = {"Toutes": None}
        for fil in self.app.filiere_ctrl.lister_filieres():
            self.filiere_filter_map[fil.code] = fil.id_filiere
        self.cb_t2_fil["values"] = list(self.filiere_filter_map.keys())
        if self.var_t2_fil.get() not in self.filiere_filter_map:
            self.var_t2_fil.set("Toutes")

        self._charger_notes_etudiant()
        self._charger_notes_ue()

    def _charger_notes_etudiant(self) -> None:
        for item in self.tree_etu.get_children():
            self.tree_etu.delete(item)
        id_etu = self.etu_map.get(self.var_etu.get())
        if not id_etu:
            self.lbl_etu_moy.config(text="")
            return
        bulletin = self.app.resultat_ctrl.bulletin_etudiant(id_etu)
        for row in bulletin["ues"]:
            tag = "ok" if row["statut"] == "Validée" else ("ko" if row["statut"] == "Non validée" else "")
            self.tree_etu.insert(
                "",
                "end",
                iid=str(row["id_ue"]),
                values=(
                    row["code_ue"],
                    row["intitule_ue"],
                    f"{row['coefficient']:g}",
                    format_note(row["note_cc"]),
                    format_note(row["note_examen"]),
                    format_note(row["moyenne"]),
                    row["statut"],
                ),
                tags=(tag,),
            )
        moy = bulletin["moyenne_generale"]
        color = SUCCESS if (moy is not None and moy >= 10) else DANGER
        self.lbl_etu_moy.config(
            text=f"Moyenne générale : {format_note(moy)} /20 — {bulletin['decision']}",
            fg=color if moy is not None else TEXT_MUTED,
        )

    def _on_select_tab1(self, _event=None) -> None:
        sel = self.tree_etu.selection()
        id_etu = self.etu_map.get(self.var_etu.get())
        if not sel or not id_etu:
            return
        self._selected_ue_tab1 = int(sel[0])
        vals = self.tree_etu.item(sel[0], "values")
        self.lbl_edit_ue.config(text=f"UE : {vals[1]}")
        note = self.app.note_ctrl.obtenir_note(id_etu, self._selected_ue_tab1)
        self.var_t1_cc.set("" if (not note or note.note_cc is None) else f"{note.note_cc:g}")
        self.var_t1_exam.set("" if (not note or note.note_examen is None) else f"{note.note_examen:g}")

    def _save_tab1(self) -> None:
        id_etu = self.etu_map.get(self.var_etu.get())
        if not id_etu or self._selected_ue_tab1 is None:
            messagebox.showinfo("Sélection requise", "Sélectionnez un étudiant et une UE.", parent=self)
            return
        try:
            self.app.note_ctrl.enregistrer_note(
                id_etu, self._selected_ue_tab1, self.var_t1_cc.get(), self.var_t1_exam.get()
            )
        except ValueError as exc:
            messagebox.showerror("Erreur de saisie", str(exc), parent=self)
            return
        self.app.set_status("Notes enregistrées avec succès.")
        self._charger_notes_etudiant()
        self._charger_notes_ue()

    def _delete_tab1(self) -> None:
        id_etu = self.etu_map.get(self.var_etu.get())
        if not id_etu or self._selected_ue_tab1 is None:
            messagebox.showinfo("Sélection requise", "Sélectionnez une ligne à supprimer.", parent=self)
            return
        if not messagebox.askyesno("Confirmation", "Supprimer les notes de cette UE pour cet étudiant ?", parent=self):
            return
        try:
            self.app.note_ctrl.supprimer_note(id_etu, self._selected_ue_tab1)
        except ValueError as exc:
            messagebox.showerror("Erreur", str(exc), parent=self)
            return
        self.var_t1_cc.set("")
        self.var_t1_exam.set("")
        self.app.set_status("Note supprimée.")
        self._charger_notes_etudiant()
        self._charger_notes_ue()

    def _charger_notes_ue(self) -> None:
        for item in self.tree_ue.get_children():
            self.tree_ue.delete(item)
        id_ue = self.ue_map.get(self.var_ue.get())
        if not id_ue:
            self.lbl_ue_stats.config(text="")
            return
        id_fil = self.filiere_filter_map.get(self.var_t2_fil.get())
        lignes = self.app.note_ctrl.lister_notes_par_ue(id_ue, id_filiere=id_fil)
        for row in lignes:
            tag = "ok" if row["statut"] == "Validée" else ("ko" if row["statut"] == "Non validée" else "")
            self.tree_ue.insert(
                "",
                "end",
                iid=str(row["id_etudiant"]),
                values=(
                    row["matricule"],
                    row["nom"],
                    row["code_filiere"],
                    format_note(row["note_cc"]),
                    format_note(row["note_examen"]),
                    format_note(row["moyenne"]),
                    row["statut"],
                ),
                tags=(tag,),
            )
        st = self.app.resultat_ctrl.statistiques_par_ue(id_ue, id_filiere=id_fil)
        self.lbl_ue_stats.config(
            text=f"Moy. classe : {format_note(st['moyenne_classe'])} | "
            f"Min : {format_note(st['note_min'])} | Max : {format_note(st['note_max'])} | "
            f"Réussite : {st['taux_reussite']:.1f}%"
        )

    def _on_select_tab2(self, _event=None) -> None:
        sel = self.tree_ue.selection()
        id_ue = self.ue_map.get(self.var_ue.get())
        if not sel or not id_ue:
            return
        self._selected_etu_tab2 = int(sel[0])
        vals = self.tree_ue.item(sel[0], "values")
        self.lbl_edit_etu.config(text=f"Étudiant : {vals[1]} (#{vals[0]})")
        note = self.app.note_ctrl.obtenir_note(self._selected_etu_tab2, id_ue)
        self.var_t2_cc.set("" if (not note or note.note_cc is None) else f"{note.note_cc:g}")
        self.var_t2_exam.set("" if (not note or note.note_examen is None) else f"{note.note_examen:g}")

    def _save_tab2(self) -> None:
        id_ue = self.ue_map.get(self.var_ue.get())
        if not id_ue or self._selected_etu_tab2 is None:
            messagebox.showinfo("Sélection requise", "Sélectionnez une UE et un étudiant.", parent=self)
            return
        try:
            self.app.note_ctrl.enregistrer_note(
                self._selected_etu_tab2, id_ue, self.var_t2_cc.get(), self.var_t2_exam.get()
            )
        except ValueError as exc:
            messagebox.showerror("Erreur de saisie", str(exc), parent=self)
            return
        self.app.set_status("Notes enregistrées avec succès.")
        self._charger_notes_ue()
        self._charger_notes_etudiant()

    def _delete_tab2(self) -> None:
        id_ue = self.ue_map.get(self.var_ue.get())
        if not id_ue or self._selected_etu_tab2 is None:
            messagebox.showinfo("Sélection requise", "Sélectionnez une ligne à supprimer.", parent=self)
            return
        if not messagebox.askyesno("Confirmation", "Supprimer les notes de cet étudiant pour cette UE ?", parent=self):
            return
        try:
            self.app.note_ctrl.supprimer_note(self._selected_etu_tab2, id_ue)
        except ValueError as exc:
            messagebox.showerror("Erreur", str(exc), parent=self)
            return
        self.var_t2_cc.set("")
        self.var_t2_exam.set("")
        self.app.set_status("Note supprimée.")
        self._charger_notes_ue()
        self._charger_notes_etudiant()

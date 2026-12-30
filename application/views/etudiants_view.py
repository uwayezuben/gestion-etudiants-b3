"""Vue Gestion des Étudiants (CRUD, recherche et filtrage par filière)."""

import tkinter as tk
from tkinter import messagebox, ttk

from application.config import SEXES_AUTORISES
from application.views.theme import (
    CARD_BG,
    FONT_BODY_BOLD,
    FONT_SECTION,
    FONT_SMALL,
    PAGE_BG,
    TEXT_MUTED,
    TEXT_PRIMARY,
    create_card,
    make_page_header,
)


class EtudiantsView(tk.Frame):
    """Interface complète pour gérer les étudiants (IABD & GL)."""

    def __init__(self, parent: tk.Widget, app) -> None:
        super().__init__(parent, bg=PAGE_BG)
        self.app = app
        self.selected_id: int | None = None
        self.filiere_map: dict[str, int] = {}
        self.filtre_filiere_map: dict[str, int | None] = {"Toutes": None}
        self._build_ui()

    def _build_ui(self) -> None:
        make_page_header(
            self,
            "Gestion des étudiants",
            "Enregistrer, modifier, rechercher, filtrer et supprimer les étudiants (matricule entier positif unique, sans limite haute).",
        ).pack(fill="x", padx=20, pady=(18, 12))

        body = tk.Frame(self, bg=PAGE_BG)
        body.pack(fill="both", expand=True, padx=20, pady=(0, 18))
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        # Panneau formulaire (gauche)
        form_card = create_card(body, padding=16)
        form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        f = form_card.inner

        tk.Label(f, text="Fiche étudiant", font=FONT_SECTION, bg=CARD_BG, fg=TEXT_PRIMARY).pack(
            anchor="w", pady=(0, 12)
        )

        self.var_matricule = tk.StringVar()
        self.var_nom = tk.StringVar()
        self.var_sexe = tk.StringVar(value=SEXES_AUTORISES[0])
        self.var_filiere = tk.StringVar()

        tk.Label(f, text="Matricule *", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY).pack(anchor="w")
        ttk.Entry(f, textvariable=self.var_matricule).pack(fill="x", pady=(2, 2))
        tk.Label(
            f,
            text="Entier positif unique (ex. 1, 42, 101, 202601...)",
            font=FONT_SMALL,
            bg=CARD_BG,
            fg=TEXT_MUTED,
        ).pack(anchor="w", pady=(0, 10))

        tk.Label(f, text="Nom complet *", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY).pack(anchor="w")
        ttk.Entry(f, textvariable=self.var_nom).pack(fill="x", pady=(2, 10))

        tk.Label(f, text="Sexe *", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY).pack(anchor="w")
        self.cb_sexe = ttk.Combobox(f, textvariable=self.var_sexe, values=list(SEXES_AUTORISES), state="readonly")
        self.cb_sexe.pack(fill="x", pady=(2, 10))

        tk.Label(f, text="Filière *", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY).pack(anchor="w")
        self.cb_filiere = ttk.Combobox(f, textvariable=self.var_filiere, state="readonly")
        self.cb_filiere.pack(fill="x", pady=(2, 16))

        btn_grid = tk.Frame(f, bg=CARD_BG)
        btn_grid.pack(fill="x")
        btn_grid.columnconfigure(0, weight=1)
        btn_grid.columnconfigure(1, weight=1)

        ttk.Button(btn_grid, text="Ajouter", style="Primary.TButton", command=self._ajouter).grid(
            row=0, column=0, sticky="ew", padx=(0, 4), pady=(0, 6)
        )
        ttk.Button(btn_grid, text="Modifier", style="Success.TButton", command=self._modifier).grid(
            row=0, column=1, sticky="ew", padx=(4, 0), pady=(0, 6)
        )
        ttk.Button(btn_grid, text="Supprimer", style="Danger.TButton", command=self._supprimer).grid(
            row=1, column=0, sticky="ew", padx=(0, 4), pady=(0, 6)
        )
        ttk.Button(btn_grid, text="Effacer", style="Secondary.TButton", command=self._effacer).grid(
            row=1, column=1, sticky="ew", padx=(4, 0), pady=(0, 6)
        )

        ttk.Separator(f, orient="horizontal").pack(fill="x", pady=14)
        ttk.Button(
            f,
            text="Consulter le bulletin de l'étudiant",
            style="Secondary.TButton",
            command=self._ouvrir_bulletin,
        ).pack(fill="x")

        # Panneau liste (droite)
        list_card = create_card(body, padding=16)
        list_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        lf = list_card.inner

        # Barre de recherche et filtrage
        search_bar = tk.Frame(lf, bg=CARD_BG)
        search_bar.pack(fill="x", pady=(0, 10))

        tk.Label(search_bar, text="Rechercher :", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY).pack(
            side="left", padx=(0, 6)
        )
        self.var_recherche = tk.StringVar()
        self.var_recherche.trace_add("write", lambda *_: self._charger_liste())
        ttk.Entry(search_bar, textvariable=self.var_recherche, width=24).pack(side="left", padx=(0, 12))

        tk.Label(search_bar, text="Filière :", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY).pack(
            side="left", padx=(0, 6)
        )
        self.var_filtre_filiere = tk.StringVar(value="Toutes")
        self.cb_filtre_filiere = ttk.Combobox(
            search_bar, textvariable=self.var_filtre_filiere, state="readonly", width=16
        )
        self.cb_filtre_filiere.pack(side="left")
        self.cb_filtre_filiere.bind("<<ComboboxSelected>>", lambda _e: self._charger_liste())

        self.lbl_count = tk.Label(search_bar, text="", font=FONT_SMALL, bg=CARD_BG, fg=TEXT_MUTED)
        self.lbl_count.pack(side="right")

        # Tableau
        table_frame = tk.Frame(lf, bg=CARD_BG)
        table_frame.pack(fill="both", expand=True)

        cols = ("matricule", "nom", "sexe", "filiere", "date_creation")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", selectmode="browse")
        self.tree.heading("matricule", text="Matricule")
        self.tree.heading("nom", text="Nom")
        self.tree.heading("sexe", text="Sexe")
        self.tree.heading("filiere", text="Filière")
        self.tree.heading("date_creation", text="Date d'inscription")

        self.tree.column("matricule", width=90, anchor="center")
        self.tree.column("nom", width=210, anchor="w")
        self.tree.column("sexe", width=95, anchor="center")
        self.tree.column("filiere", width=85, anchor="center")
        self.tree.column("date_creation", width=135, anchor="center")

        sb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self._on_select)

    def refresh(self) -> None:
        filieres = self.app.filiere_ctrl.lister_filieres()
        self.filiere_map = {f"{f.code} — {f.libelle}": f.id_filiere for f in filieres if f.id_filiere}
        labels = list(self.filiere_map.keys())
        self.cb_filiere["values"] = labels
        if labels and self.var_filiere.get() not in self.filiere_map:
            self.var_filiere.set(labels[0])

        self.filtre_filiere_map = {"Toutes": None}
        for f in filieres:
            self.filtre_filiere_map[f.code] = f.id_filiere
        self.cb_filtre_filiere["values"] = list(self.filtre_filiere_map.keys())
        if self.var_filtre_filiere.get() not in self.filtre_filiere_map:
            self.var_filtre_filiere.set("Toutes")

        self._charger_liste()

    def _charger_liste(self) -> None:
        id_filiere = self.filtre_filiere_map.get(self.var_filtre_filiere.get())
        etudiants = self.app.etudiant_ctrl.lister_etudiants(
            recherche=self.var_recherche.get(),
            id_filiere=id_filiere,
        )
        for item in self.tree.get_children():
            self.tree.delete(item)
        for e in etudiants:
            self.tree.insert(
                "",
                "end",
                iid=str(e.id_etudiant),
                values=(e.matricule, e.nom, e.sexe, e.code_filiere, e.date_creation[:16]),
            )
        self.lbl_count.config(text=f"{len(etudiants)} étudiant(s)")

    def _on_select(self, _event=None) -> None:
        sel = self.tree.selection()
        if not sel:
            return
        id_etu = int(sel[0])
        etu = self.app.etudiant_ctrl.obtenir_par_id(id_etu)
        if not etu:
            return
        self.selected_id = etu.id_etudiant
        self.var_matricule.set(str(etu.matricule))
        self.var_nom.set(etu.nom)
        self.var_sexe.set(etu.sexe)
        for label, fid in self.filiere_map.items():
            if fid == etu.id_filiere:
                self.var_filiere.set(label)
                break

    def _ajouter(self) -> None:
        id_filiere = self.filiere_map.get(self.var_filiere.get())
        if not id_filiere:
            messagebox.showwarning("Filière manquante", "Veuillez sélectionner une filière.", parent=self)
            return
        try:
            etu = self.app.etudiant_ctrl.ajouter_etudiant(
                matricule=self.var_matricule.get(),
                nom=self.var_nom.get(),
                sexe=self.var_sexe.get(),
                id_filiere=id_filiere,
            )
        except ValueError as exc:
            messagebox.showerror("Erreur de validation", str(exc), parent=self)
            return
        self.app.set_status(f"Étudiant « {etu.nom} » (matricule {etu.matricule}) ajouté.")
        self._effacer()
        self._charger_liste()

    def _modifier(self) -> None:
        if self.selected_id is None:
            messagebox.showinfo(
                "Sélection requise",
                "Veuillez sélectionner un étudiant dans la liste avant de modifier.",
                parent=self,
            )
            return
        id_filiere = self.filiere_map.get(self.var_filiere.get())
        if not id_filiere:
            messagebox.showwarning("Filière manquante", "Veuillez sélectionner une filière.", parent=self)
            return
        try:
            etu = self.app.etudiant_ctrl.modifier_etudiant(
                id_etudiant=self.selected_id,
                matricule=self.var_matricule.get(),
                nom=self.var_nom.get(),
                sexe=self.var_sexe.get(),
                id_filiere=id_filiere,
            )
        except ValueError as exc:
            messagebox.showerror("Erreur de validation", str(exc), parent=self)
            return
        self.app.set_status(f"Étudiant « {etu.nom} » (matricule {etu.matricule}) modifié.")
        self._charger_liste()

    def _supprimer(self) -> None:
        if self.selected_id is None:
            messagebox.showinfo(
                "Sélection requise",
                "Veuillez sélectionner un étudiant à supprimer.",
                parent=self,
            )
            return
        nom = self.var_nom.get()
        mat = self.var_matricule.get()
        confirme = messagebox.askyesno(
            "Confirmer la suppression",
            f"Voulez-vous vraiment supprimer l'étudiant « {nom} » (matricule {mat}) ?\n\n"
            "Attention : toutes ses notes associées seront également supprimées.",
            icon="warning",
            parent=self,
        )
        if not confirme:
            return
        try:
            self.app.etudiant_ctrl.supprimer_etudiant(self.selected_id)
        except ValueError as exc:
            messagebox.showerror("Erreur", str(exc), parent=self)
            return
        self.app.set_status(f"Étudiant « {nom} » supprimé.")
        self._effacer()
        self._charger_liste()

    def _effacer(self) -> None:
        self.selected_id = None
        self.var_matricule.set("")
        self.var_nom.set("")
        self.var_sexe.set(SEXES_AUTORISES[0])
        if self.tree.selection():
            self.tree.selection_remove(*self.tree.selection())

    def _ouvrir_bulletin(self) -> None:
        if self.selected_id is None:
            messagebox.showinfo(
                "Sélection requise",
                "Sélectionnez un étudiant pour afficher son bulletin.",
                parent=self,
            )
            return
        self.app.show_student_bulletin(self.selected_id)

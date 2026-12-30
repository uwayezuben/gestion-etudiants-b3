"""Vue Gestion des Filières (IABD, GL)."""

import tkinter as tk
from tkinter import messagebox, ttk

from application.views.theme import (
    CARD_BG,
    FONT_BODY_BOLD,
    FONT_SECTION,
    PAGE_BG,
    TEXT_PRIMARY,
    create_card,
    make_page_header,
)


class FilieresView(tk.Frame):
    """Interface de gestion des filières d'enseignement."""

    def __init__(self, parent: tk.Widget, app) -> None:
        super().__init__(parent, bg=PAGE_BG)
        self.app = app
        self.selected_id: int | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        make_page_header(
            self,
            "Gestion des filières",
            "Gérer les filières de la formation Bachelor 3 (IABD et GL préconfigurées).",
        ).pack(fill="x", padx=20, pady=(18, 12))

        body = tk.Frame(self, bg=PAGE_BG)
        body.pack(fill="both", expand=True, padx=20, pady=(0, 18))
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        form_card = create_card(body, padding=16)
        form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        f = form_card.inner

        tk.Label(f, text="Fiche filière", font=FONT_SECTION, bg=CARD_BG, fg=TEXT_PRIMARY).pack(
            anchor="w", pady=(0, 12)
        )

        self.var_code = tk.StringVar()
        self.var_libelle = tk.StringVar()
        self.var_desc = tk.StringVar()

        tk.Label(f, text="Code *", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY).pack(anchor="w")
        ttk.Entry(f, textvariable=self.var_code).pack(fill="x", pady=(2, 10))

        tk.Label(f, text="Libellé *", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY).pack(anchor="w")
        ttk.Entry(f, textvariable=self.var_libelle).pack(fill="x", pady=(2, 10))

        tk.Label(f, text="Description", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY).pack(anchor="w")
        ttk.Entry(f, textvariable=self.var_desc).pack(fill="x", pady=(2, 16))

        btns = tk.Frame(f, bg=CARD_BG)
        btns.pack(fill="x")
        btns.columnconfigure(0, weight=1)
        btns.columnconfigure(1, weight=1)

        ttk.Button(btns, text="Ajouter", style="Primary.TButton", command=self._ajouter).grid(
            row=0, column=0, sticky="ew", padx=(0, 4), pady=(0, 6)
        )
        ttk.Button(btns, text="Modifier", style="Success.TButton", command=self._modifier).grid(
            row=0, column=1, sticky="ew", padx=(4, 0), pady=(0, 6)
        )
        ttk.Button(btns, text="Supprimer", style="Danger.TButton", command=self._supprimer).grid(
            row=1, column=0, sticky="ew", padx=(0, 4)
        )
        ttk.Button(btns, text="Effacer", style="Secondary.TButton", command=self._effacer).grid(
            row=1, column=1, sticky="ew", padx=(4, 0)
        )

        list_card = create_card(body, padding=16)
        list_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        lf = list_card.inner

        cols = ("code", "libelle", "effectif", "description")
        self.tree = ttk.Treeview(lf, columns=cols, show="headings", selectmode="browse")
        self.tree.heading("code", text="Code")
        self.tree.heading("libelle", text="Libellé")
        self.tree.heading("effectif", text="Étudiants")
        self.tree.heading("description", text="Description")

        self.tree.column("code", width=80, anchor="center")
        self.tree.column("libelle", width=210, anchor="w")
        self.tree.column("effectif", width=80, anchor="center")
        self.tree.column("description", width=240, anchor="w")

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

    def refresh(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        for fil in self.app.filiere_ctrl.lister_filieres():
            self.tree.insert(
                "",
                "end",
                iid=str(fil.id_filiere),
                values=(fil.code, fil.libelle, fil.nb_etudiants, fil.description),
            )

    def _on_select(self, _event=None) -> None:
        sel = self.tree.selection()
        if not sel:
            return
        fid = int(sel[0])
        fil = self.app.filiere_ctrl.obtenir_par_id(fid)
        if not fil:
            return
        self.selected_id = fil.id_filiere
        self.var_code.set(fil.code)
        self.var_libelle.set(fil.libelle)
        self.var_desc.set(fil.description)

    def _ajouter(self) -> None:
        try:
            fil = self.app.filiere_ctrl.ajouter_filiere(
                self.var_code.get(), self.var_libelle.get(), self.var_desc.get()
            )
        except ValueError as exc:
            messagebox.showerror("Erreur", str(exc), parent=self)
            return
        self.app.set_status(f"Filière « {fil.code} » ajoutée.")
        self._effacer()
        self.refresh()

    def _modifier(self) -> None:
        if self.selected_id is None:
            messagebox.showinfo("Sélection requise", "Sélectionnez une filière à modifier.", parent=self)
            return
        try:
            fil = self.app.filiere_ctrl.modifier_filiere(
                self.selected_id, self.var_code.get(), self.var_libelle.get(), self.var_desc.get()
            )
        except ValueError as exc:
            messagebox.showerror("Erreur", str(exc), parent=self)
            return
        self.app.set_status(f"Filière « {fil.code} » modifiée.")
        self.refresh()

    def _supprimer(self) -> None:
        if self.selected_id is None:
            messagebox.showinfo("Sélection requise", "Sélectionnez une filière à supprimer.", parent=self)
            return
        code = self.var_code.get()
        if not messagebox.askyesno(
            "Confirmer la suppression",
            f"Supprimer la filière « {code} » ?",
            parent=self,
        ):
            return
        try:
            self.app.filiere_ctrl.supprimer_filiere(self.selected_id)
        except ValueError as exc:
            messagebox.showerror("Suppression impossible", str(exc), parent=self)
            return
        self.app.set_status(f"Filière « {code} » supprimée.")
        self._effacer()
        self.refresh()

    def _effacer(self) -> None:
        self.selected_id = None
        self.var_code.set("")
        self.var_libelle.set("")
        self.var_desc.set("")
        if self.tree.selection():
            self.tree.selection_remove(*self.tree.selection())

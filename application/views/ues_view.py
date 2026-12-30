"""Vue Gestion des Unités d'Enseignement (UE)."""

import tkinter as tk
from tkinter import messagebox, ttk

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


class UEsView(tk.Frame):
    """Interface de gestion des 4 UE communes aux deux filières (coefficients modifiables)."""

    def __init__(self, parent: tk.Widget, app) -> None:
        super().__init__(parent, bg=PAGE_BG)
        self.app = app
        self.selected_id: int | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        make_page_header(
            self,
            "Unités d'enseignement (UE)",
            "UE communes aux filières IABD et GL. La modification d'un coefficient met automatiquement à jour les moyennes.",
        ).pack(fill="x", padx=20, pady=(18, 12))

        body = tk.Frame(self, bg=PAGE_BG)
        body.pack(fill="both", expand=True, padx=20, pady=(0, 18))
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        form_card = create_card(body, padding=16)
        form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        f = form_card.inner

        tk.Label(f, text="Fiche UE", font=FONT_SECTION, bg=CARD_BG, fg=TEXT_PRIMARY).pack(
            anchor="w", pady=(0, 12)
        )

        self.var_code = tk.StringVar()
        self.var_intitule = tk.StringVar()
        self.var_coeff = tk.StringVar()
        self.var_desc = tk.StringVar()

        tk.Label(f, text="Code *", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY).pack(anchor="w")
        ttk.Entry(f, textvariable=self.var_code).pack(fill="x", pady=(2, 10))

        tk.Label(f, text="Intitulé *", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY).pack(anchor="w")
        ttk.Entry(f, textvariable=self.var_intitule).pack(fill="x", pady=(2, 10))

        tk.Label(f, text="Coefficient *", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY).pack(anchor="w")
        ttk.Entry(f, textvariable=self.var_coeff).pack(fill="x", pady=(2, 2))
        tk.Label(
            f,
            text="Ex. Gestion de projet: 2 | Maths: 3 | Réseaux: 3 | Prog: 4",
            font=FONT_SMALL,
            bg=CARD_BG,
            fg=TEXT_MUTED,
        ).pack(anchor="w", pady=(0, 10))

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

        cols = ("code", "intitule", "coefficient", "description")
        self.tree = ttk.Treeview(lf, columns=cols, show="headings", selectmode="browse")
        self.tree.heading("code", text="Code")
        self.tree.heading("intitule", text="Intitulé")
        self.tree.heading("coefficient", text="Coefficient")
        self.tree.heading("description", text="Description")

        self.tree.column("code", width=75, anchor="center")
        self.tree.column("intitule", width=180, anchor="w")
        self.tree.column("coefficient", width=90, anchor="center")
        self.tree.column("description", width=265, anchor="w")

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        self.lbl_total_coeff = tk.Label(lf, text="", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY)
        self.lbl_total_coeff.pack(anchor="e", pady=(8, 0))

    def refresh(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        ues = self.app.ue_ctrl.lister_ues()
        total = 0.0
        for u in ues:
            total += u.coefficient
            self.tree.insert(
                "",
                "end",
                iid=str(u.id_ue),
                values=(u.code, u.intitule, f"{u.coefficient:g}", u.description),
            )
        self.lbl_total_coeff.config(text=f"Total des coefficients : {total:g}")

    def _on_select(self, _event=None) -> None:
        sel = self.tree.selection()
        if not sel:
            return
        ue = self.app.ue_ctrl.obtenir_par_id(int(sel[0]))
        if not ue:
            return
        self.selected_id = ue.id_ue
        self.var_code.set(ue.code)
        self.var_intitule.set(ue.intitule)
        self.var_coeff.set(f"{ue.coefficient:g}")
        self.var_desc.set(ue.description)

    def _ajouter(self) -> None:
        try:
            ue = self.app.ue_ctrl.ajouter_ue(
                self.var_code.get(), self.var_intitule.get(), self.var_coeff.get(), self.var_desc.get()
            )
        except ValueError as exc:
            messagebox.showerror("Erreur", str(exc), parent=self)
            return
        self.app.set_status(f"UE « {ue.intitule} » (coeff {ue.coefficient:g}) ajoutée.")
        self._effacer()
        self.refresh()

    def _modifier(self) -> None:
        if self.selected_id is None:
            messagebox.showinfo("Sélection requise", "Sélectionnez une UE à modifier.", parent=self)
            return
        try:
            ue = self.app.ue_ctrl.modifier_ue(
                self.selected_id,
                self.var_code.get(),
                self.var_intitule.get(),
                self.var_coeff.get(),
                self.var_desc.get(),
            )
        except ValueError as exc:
            messagebox.showerror("Erreur", str(exc), parent=self)
            return
        self.app.set_status(f"UE « {ue.intitule} » mise à jour (coeff {ue.coefficient:g}).")
        self.refresh()

    def _supprimer(self) -> None:
        if self.selected_id is None:
            messagebox.showinfo("Sélection requise", "Sélectionnez une UE à supprimer.", parent=self)
            return
        nom = self.var_intitule.get()
        if not messagebox.askyesno(
            "Confirmer la suppression",
            f"Supprimer l'UE « {nom} » ?",
            parent=self,
        ):
            return
        try:
            self.app.ue_ctrl.supprimer_ue(self.selected_id)
        except ValueError as exc:
            messagebox.showerror("Suppression impossible", str(exc), parent=self)
            return
        self.app.set_status(f"UE « {nom} » supprimée.")
        self._effacer()
        self.refresh()

    def _effacer(self) -> None:
        self.selected_id = None
        self.var_code.set("")
        self.var_intitule.set("")
        self.var_coeff.set("")
        self.var_desc.set("")
        if self.tree.selection():
            self.tree.selection_remove(*self.tree.selection())

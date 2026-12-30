"""Fenêtre principale de l'application Desktop GestÉtudiants B3."""

from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from application.config import APP_NAME, APP_TITLE, APP_VERSION
from application.controllers import (
    BackupController,
    EtudiantController,
    FiliereController,
    NoteController,
    ResultatController,
    UEController,
)
from application.database import DatabaseManager, init_database, seed_demo_data
from application.views.dashboard_view import DashboardView
from application.views.etudiants_view import EtudiantsView
from application.views.filieres_view import FilieresView
from application.views.notes_view import NotesView
from application.views.resultats_view import ResultatsView
from application.views.theme import (
    CARD_BG,
    FONT_BODY,
    FONT_BODY_BOLD,
    FONT_SECTION,
    FONT_SMALL,
    PAGE_BG,
    SIDEBAR_ACTIVE,
    SIDEBAR_BG,
    SIDEBAR_HOVER,
    SIDEBAR_MUTED,
    SIDEBAR_TEXT,
    TEXT_MUTED,
    TEXT_PRIMARY,
    apply_theme,
    create_card,
    make_page_header,
)
from application.views.ues_view import UEsView


class SauvegardeView(tk.Frame):
    """Vue de sauvegarde et restauration de la base SQLite."""

    def __init__(self, parent: tk.Widget, app) -> None:
        super().__init__(parent, bg=PAGE_BG)
        self.app = app
        self._build_ui()

    def _build_ui(self) -> None:
        make_page_header(
            self,
            "Sauvegarde et restauration",
            "Protégez vos données grâce aux sauvegardes cohérentes de la base SQLite.",
        ).pack(fill="x", padx=20, pady=(18, 12))

        card = create_card(self, padding=18)
        card.pack(fill="both", expand=True, padx=20, pady=(0, 18))
        f = card.inner

        tk.Label(f, text="Base de données active :", font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_PRIMARY).pack(
            anchor="w"
        )
        tk.Label(f, text=str(self.app.db.db_path), font=FONT_BODY, bg=CARD_BG, fg=TEXT_MUTED).pack(
            anchor="w", pady=(2, 14)
        )

        btns = tk.Frame(f, bg=CARD_BG)
        btns.pack(anchor="w", pady=(0, 16))
        ttk.Button(btns, text="Sauvegarde rapide", style="Primary.TButton", command=self.app.quick_backup).pack(
            side="left", padx=(0, 8)
        )
        ttk.Button(
            btns,
            text="Sauvegarder sous...",
            style="Success.TButton",
            command=self._backup_as,
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            btns,
            text="Restaurer depuis un fichier...",
            style="Danger.TButton",
            command=self._restore_from_file,
        ).pack(side="left")

        tk.Label(f, text="Historique des sauvegardes locales", font=FONT_SECTION, bg=CARD_BG, fg=TEXT_PRIMARY).pack(
            anchor="w", pady=(6, 8)
        )
        cols = ("fichier", "date", "taille")
        self.tree = ttk.Treeview(f, columns=cols, show="headings", height=8)
        self.tree.heading("fichier", text="Nom du fichier")
        self.tree.heading("date", text="Date de création")
        self.tree.heading("taille", text="Taille")
        self.tree.column("fichier", width=360, anchor="w")
        self.tree.column("date", width=180, anchor="center")
        self.tree.column("taille", width=110, anchor="center")
        self.tree.pack(fill="both", expand=True)

    def refresh(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        for p in self.app.backup_ctrl.lister_sauvegardes():
            st = p.stat()
            dt = datetime.fromtimestamp(st.st_mtime).strftime("%d/%m/%Y %H:%M:%S")
            size_kb = f"{st.st_size / 1024:.1f} Ko"
            self.tree.insert("", "end", iid=str(p), values=(p.name, dt, size_kb))

    def _backup_as(self) -> None:
        horo = datetime.now().strftime("%Y%m%d_%H%M%S")
        chemin = filedialog.asksaveasfilename(
            parent=self,
            title="Enregistrer une sauvegarde",
            defaultextension=".db",
            initialfile=f"sauvegarde_etudiants_{horo}.db",
            filetypes=[("Base SQLite", "*.db")],
        )
        if not chemin:
            return
        try:
            dest = self.app.backup_ctrl.creer_sauvegarde(chemin)
        except Exception as exc:
            messagebox.showerror("Erreur de sauvegarde", str(exc), parent=self)
            return
        self.app.set_status(f"Sauvegarde créée : {dest}")
        messagebox.showinfo("Sauvegarde réussie", f"Base sauvegardée vers :\n{dest}", parent=self)
        self.refresh()

    def _restore_from_file(self) -> None:
        chemin = filedialog.askopenfilename(
            parent=self,
            title="Choisir un fichier de sauvegarde",
            filetypes=[("Base SQLite", "*.db"), ("Tous les fichiers", "*.*")],
        )
        if not chemin:
            return
        if not messagebox.askyesno(
            "Confirmer la restauration",
            f"Restaurer la base de données depuis :\n{chemin}\n\n"
            "Une copie de sécurité de la base actuelle sera créée avant remplacement.",
            icon="warning",
            parent=self,
        ):
            return
        try:
            self.app.backup_ctrl.restaurer_sauvegarde(chemin)
        except Exception as exc:
            messagebox.showerror("Erreur de restauration", str(exc), parent=self)
            return
        self.app.set_status("Base restaurée avec succès.")
        messagebox.showinfo("Restauration réussie", "La base de données a été restaurée.", parent=self)
        self.app.refresh_current_view()


class MainWindow(tk.Tk):
    """Fenêtre principale contenant la barre de navigation latérale et les vues."""

    def __init__(self, db_path: str | Path | None = None, load_demo_if_empty: bool = True) -> None:
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1220x780")
        self.minsize(1040, 680)

        apply_theme(self)

        # Initialisation de la persistance et des contrôleurs métier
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

        self.current_view_key = ""
        self.nav_buttons: dict[str, tk.Button] = {}
        self.views: dict[str, tk.Frame] = {}

        self._build_layout()
        self.show_view("dashboard")

    def _build_layout(self) -> None:
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self.rowconfigure(1, weight=0)

        # Barre latérale
        sidebar = tk.Frame(self, bg=SIDEBAR_BG, width=225)
        sidebar.grid(row=0, column=0, rowspan=2, sticky="ns")
        sidebar.pack_propagate(False)

        brand = tk.Frame(sidebar, bg=SIDEBAR_BG, padx=18, pady=20)
        brand.pack(fill="x")
        tk.Label(brand, text=APP_NAME, font=("Segoe UI", 15, "bold"), bg=SIDEBAR_BG, fg="#FFFFFF").pack(anchor="w")
        tk.Label(
            brand,
            text="Bachelor 3 • IABD & GL",
            font=FONT_SMALL,
            bg=SIDEBAR_BG,
            fg=SIDEBAR_MUTED,
        ).pack(anchor="w", pady=(2, 0))

        tk.Frame(sidebar, bg="#2C3E66", height=1).pack(fill="x", padx=16, pady=(0, 12))

        nav_items = [
            ("dashboard", "  Tableau de bord"),
            ("etudiants", "  Étudiants"),
            ("filieres", "  Filières"),
            ("ues", "  Unités d'enseignement"),
            ("notes", "  Notes"),
            ("resultats", "  Résultats & Bulletins"),
            ("sauvegarde", "  Sauvegarde / BD"),
        ]
        for key, label in nav_items:
            btn = tk.Button(
                sidebar,
                text=label,
                anchor="w",
                font=FONT_BODY_BOLD,
                bg=SIDEBAR_BG,
                fg=SIDEBAR_TEXT,
                activebackground=SIDEBAR_HOVER,
                activeforeground="#FFFFFF",
                relief="flat",
                bd=0,
                padx=18,
                pady=11,
                cursor="hand2",
                command=lambda k=key: self.show_view(k),
            )
            btn.pack(fill="x", padx=8, pady=2)
            self.nav_buttons[key] = btn

        # Pied de barre latérale
        tk.Label(
            sidebar,
            text=f"Version {APP_VERSION}\nSQLite • Python Tkinter",
            font=FONT_SMALL,
            bg=SIDEBAR_BG,
            fg=SIDEBAR_MUTED,
            justify="left",
        ).pack(side="bottom", anchor="w", padx=18, pady=14)

        # Zone de contenu principale
        self.content = tk.Frame(self, bg=PAGE_BG)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.rowconfigure(0, weight=1)
        self.content.columnconfigure(0, weight=1)

        self.views["dashboard"] = DashboardView(self.content, self)
        self.views["etudiants"] = EtudiantsView(self.content, self)
        self.views["filieres"] = FilieresView(self.content, self)
        self.views["ues"] = UEsView(self.content, self)
        self.views["notes"] = NotesView(self.content, self)
        self.views["resultats"] = ResultatsView(self.content, self)
        self.views["sauvegarde"] = SauvegardeView(self.content, self)

        for v in self.views.values():
            v.grid(row=0, column=0, sticky="nsew")

        # Barre d'état
        status_bar = tk.Frame(self, bg="#E8EDF5", height=28)
        status_bar.grid(row=1, column=1, sticky="ew")
        self.var_status = tk.StringVar(value="Prêt — Base SQLite connectée.")
        tk.Label(
            status_bar,
            textvariable=self.var_status,
            font=FONT_SMALL,
            bg="#E8EDF5",
            fg=TEXT_PRIMARY,
            anchor="w",
            padx=14,
            pady=5,
        ).pack(side="left", fill="x", expand=True)

    def show_view(self, key: str) -> None:
        if key not in self.views:
            return
        self.current_view_key = key
        for k, btn in self.nav_buttons.items():
            btn.configure(bg=SIDEBAR_ACTIVE if k == key else SIDEBAR_BG, fg="#FFFFFF" if k == key else SIDEBAR_TEXT)
        view = self.views[key]
        view.tkraise()
        if hasattr(view, "refresh"):
            view.refresh()

    def refresh_current_view(self) -> None:
        if self.current_view_key in self.views:
            view = self.views[self.current_view_key]
            if hasattr(view, "refresh"):
                view.refresh()

    def show_student_bulletin(self, id_etudiant: int) -> None:
        self.show_view("resultats")
        res_view: ResultatsView = self.views["resultats"]  # type: ignore[assignment]
        res_view.focus_student_bulletin(id_etudiant)

    def quick_backup(self) -> None:
        try:
            dest = self.backup_ctrl.creer_sauvegarde()
        except Exception as exc:
            messagebox.showerror("Erreur de sauvegarde", str(exc), parent=self)
            return
        self.set_status(f"Sauvegarde locale créée : {dest.name}")
        messagebox.showinfo("Sauvegarde réussie", f"Copie enregistrée dans :\n{dest}", parent=self)
        if self.current_view_key == "sauvegarde":
            self.refresh_current_view()

    def set_status(self, message: str) -> None:
        self.var_status.set(message)

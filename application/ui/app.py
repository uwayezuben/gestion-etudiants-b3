"""Shell principal de l'application Desktop Flet (navigation latérale et pages)."""

from pathlib import Path
import flet as ft

from application.config import APP_TITLE
from application.controllers import (
    BackupController,
    EtudiantController,
    FiliereController,
    NoteController,
    ResultatController,
    UEController,
)
from application.database import DatabaseManager, init_database, seed_demo_data
from application.ui.components import Sidebar
from application.ui.pages.dashboard_page import build_dashboard_page
from application.ui.pages.etudiants_page import build_etudiants_page
from application.ui.pages.filieres_page import build_filieres_page
from application.ui.pages.notes_page import build_notes_page
from application.ui.pages.parametres_page import build_parametres_page
from application.ui.pages.ues_page import build_ues_page
from application.ui.theme import BG_MAIN, FONT_FAMILY, SAGE


class GestEtudiantsApp:
    """Orchestre les contrôleurs métier existants et l'interface graphique Flet."""

    def __init__(
        self,
        page: ft.Page,
        db_path: str | Path | None = None,
        load_demo_if_empty: bool = True,
    ) -> None:
        self.page = page

        # Persistance et logique métier existantes (inchangées)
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

        # Service FilePicker Flet pour les exports CSV/TXT et sauvegardes
        self.file_picker = ft.FilePicker()
        self.page.services.append(self.file_picker)

        # État partagé de la page Notes
        self.notes_state = {
            "tab": "etudiant",
            "student_id": None,
            "ue_id": None,
            "filter_filiere_id": "ALL",
        }
        self.current_page_key = "dashboard"

        self._configure_window()
        self.sidebar = Sidebar(on_navigate=self.navigate, active_key="dashboard")
        self.content_area = ft.Container(
            expand=True,
            bgcolor=BG_MAIN,
            padding=ft.Padding.symmetric(horizontal=32, vertical=26),
        )

        self.page.add(
            ft.Row(
                expand=True,
                spacing=0,
                controls=[self.sidebar, self.content_area],
            )
        )
        self.navigate("dashboard")

    def _configure_window(self) -> None:
        self.page.title = APP_TITLE
        self.page.bgcolor = BG_MAIN
        self.page.padding = 0
        self.page.spacing = 0
        self.page.theme_mode = ft.ThemeMode.LIGHT
        self.page.theme = ft.Theme(
            color_scheme_seed=SAGE,
            font_family=FONT_FAMILY,
            use_material3=True,
        )
        self.page.window.width = 1280
        self.page.window.height = 800
        self.page.window.min_width = 1040
        self.page.window.min_height = 680

    def navigate(self, key: str) -> None:
        self.current_page_key = key
        self.sidebar.set_active(key)
        self.refresh_page()

    def open_notes_tab(self, tab_key: str) -> None:
        self.notes_state["tab"] = tab_key
        self.navigate("notes")

    def open_bulletin_for(self, id_etudiant: int) -> None:
        self.notes_state["student_id"] = id_etudiant
        self.notes_state["tab"] = "etudiant"
        self.navigate("notes")

    def refresh_page(self) -> None:
        builders = {
            "dashboard": build_dashboard_page,
            "etudiants": build_etudiants_page,
            "filieres": build_filieres_page,
            "ues": build_ues_page,
            "notes": build_notes_page,
            "parametres": build_parametres_page,
        }
        builder = builders.get(self.current_page_key, build_dashboard_page)
        self.content_area.content = builder(self)
        self.page.update()


def launch_app(main_page: ft.Page) -> None:
    GestEtudiantsApp(main_page)

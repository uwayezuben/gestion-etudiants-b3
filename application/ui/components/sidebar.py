"""Barre de navigation latérale minimaliste (6 rubriques)."""

import flet as ft

from application.config import APP_NAME, APP_VERSION
from application.ui.theme import (
    BG_SIDEBAR,
    BORDER_SUBTLE,
    SAGE,
    SAGE_SOFT,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)

NAV_ITEMS = [
    ("dashboard", "Tableau de bord", ft.Icons.DASHBOARD_ROUNDED),
    ("etudiants", "Étudiants", ft.Icons.PEOPLE_OUTLINE_ROUNDED),
    ("filieres", "Filières", ft.Icons.SCHOOL_OUTLINED),
    ("ues", "Unités d'enseignement", ft.Icons.MENU_BOOK_OUTLINED),
    ("notes", "Notes", ft.Icons.EDIT_NOTE_ROUNDED),
    ("parametres", "Paramètres", ft.Icons.SETTINGS_OUTLINED),
]


class Sidebar(ft.Container):
    """Navigation latérale fixe épurée inspirée d'une interface Flutter moderne."""

    def __init__(self, on_navigate, active_key: str = "dashboard") -> None:
        self._on_navigate = on_navigate
        self._active_key = active_key
        self._item_containers: dict[str, ft.Container] = {}
        self._item_icons: dict[str, ft.Icon] = {}
        self._item_labels: dict[str, ft.Text] = {}

        nav_controls: list[ft.Control] = []
        for key, label, icon in NAV_ITEMS:
            ic = ft.Icon(icon, size=19)
            tx = ft.Text(label, size=13)
            box = ft.Container(
                content=ft.Row(controls=[ic, tx], spacing=12),
                border_radius=9,
                padding=ft.Padding.symmetric(horizontal=14, vertical=11),
                ink=True,
                on_click=lambda _e, k=key: self._on_navigate(k),
            )
            self._item_containers[key] = box
            self._item_icons[key] = ic
            self._item_labels[key] = tx
            nav_controls.append(box)

        brand = ft.Row(
            spacing=11,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Container(
                    width=36,
                    height=36,
                    border_radius=10,
                    bgcolor=SAGE,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(ft.Icons.AUTO_STORIES_ROUNDED, color=ft.Colors.WHITE, size=20),
                ),
                ft.Column(
                    spacing=1,
                    controls=[
                        ft.Text(APP_NAME, size=15, weight=ft.FontWeight.W_700, color=TEXT_PRIMARY),
                        ft.Text("Bachelor 3 • IABD & GL", size=11, color=TEXT_MUTED),
                    ],
                ),
            ],
        )

        super().__init__(
            width=242,
            bgcolor=BG_SIDEBAR,
            border=ft.Border.only(right=ft.BorderSide(1, BORDER_SUBTLE)),
            padding=ft.Padding.symmetric(horizontal=16, vertical=24),
            content=ft.Column(
                expand=True,
                controls=[
                    brand,
                    ft.Container(height=28),
                    ft.Text(
                        "NAVIGATION",
                        size=10,
                        weight=ft.FontWeight.W_600,
                        color=TEXT_MUTED,
                    ),
                    ft.Container(height=8),
                    ft.Column(controls=nav_controls, spacing=4),
                    ft.Container(expand=True),
                    ft.Divider(height=1, color=BORDER_SUBTLE),
                    ft.Container(height=8),
                    ft.Text(
                        f"Version {APP_VERSION}  •  SQLite local",
                        size=11,
                        color=TEXT_MUTED,
                    ),
                ],
            ),
        )
        self.set_active(active_key)

    def set_active(self, key: str) -> None:
        self._active_key = key
        for k, box in self._item_containers.items():
            active = k == key
            box.bgcolor = SAGE_SOFT if active else ft.Colors.TRANSPARENT
            self._item_icons[k].color = SAGE if active else TEXT_SECONDARY
            self._item_labels[k].color = SAGE if active else TEXT_SECONDARY
            self._item_labels[k].weight = (
                ft.FontWeight.W_600 if active else ft.FontWeight.W_500
            )

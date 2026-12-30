"""Boutons minimalistes aux coins légèrement arrondis et palette douce."""

import flet as ft

from application.ui.theme import (
    BEIGE,
    BEIGE_DARK,
    BORDER_SUBTLE,
    ERR_BG,
    ERR_FG,
    RADIUS_BTN,
    SAGE,
    SAGE_DARK,
    TEXT_PRIMARY,
)


def primary_button(
    text: str,
    on_click,
    icon: ft.IconData | None = None,
    height: int = 40,
) -> ft.Button:
    """Bouton d'action principal vert sauge."""
    return ft.Button(
        content=ft.Text(text, size=13, weight=ft.FontWeight.W_600),
        icon=icon,
        on_click=on_click,
        height=height,
        style=ft.ButtonStyle(
            bgcolor={
                ft.ControlState.DEFAULT: SAGE,
                ft.ControlState.HOVERED: SAGE_DARK,
            },
            color=ft.Colors.WHITE,
            elevation=0,
            padding=ft.Padding.symmetric(horizontal=18, vertical=0),
            shape=ft.RoundedRectangleBorder(radius=RADIUS_BTN),
        ),
    )


def secondary_button(
    text: str,
    on_click,
    icon: ft.IconData | None = None,
    height: int = 40,
    beige: bool = False,
) -> ft.OutlinedButton:
    """Bouton secondaire discret (surface claire ou beige doux)."""
    return ft.OutlinedButton(
        content=ft.Text(text, size=13, weight=ft.FontWeight.W_500),
        icon=icon,
        on_click=on_click,
        height=height,
        style=ft.ButtonStyle(
            bgcolor={
                ft.ControlState.DEFAULT: BEIGE if beige else ft.Colors.WHITE,
                ft.ControlState.HOVERED: "#E2D7C6" if beige else "#F5F4EF",
            },
            color=BEIGE_DARK if beige else TEXT_PRIMARY,
            side=ft.BorderSide(1, "#DDD2C2" if beige else BORDER_SUBTLE),
            padding=ft.Padding.symmetric(horizontal=16, vertical=0),
            shape=ft.RoundedRectangleBorder(radius=RADIUS_BTN),
        ),
    )


def soft_danger_button(
    text: str,
    on_click,
    icon: ft.IconData | None = None,
    height: int = 40,
) -> ft.Button:
    """Bouton d'action destructive tout en douceur."""
    return ft.Button(
        content=ft.Text(text, size=13, weight=ft.FontWeight.W_600),
        icon=icon,
        on_click=on_click,
        height=height,
        style=ft.ButtonStyle(
            bgcolor={
                ft.ControlState.DEFAULT: ERR_BG,
                ft.ControlState.HOVERED: "#EFDDDD",
            },
            color=ERR_FG,
            elevation=0,
            padding=ft.Padding.symmetric(horizontal=16, vertical=0),
            shape=ft.RoundedRectangleBorder(radius=RADIUS_BTN),
        ),
    )


def icon_action(
    icon: ft.IconData,
    tooltip: str,
    on_click,
    color: str = TEXT_PRIMARY,
) -> ft.IconButton:
    """Petite icône d'action épurée pour les lignes de tableau."""
    return ft.IconButton(
        icon=icon,
        icon_size=18,
        icon_color=color,
        tooltip=tooltip,
        on_click=on_click,
        style=ft.ButtonStyle(
            padding=ft.Padding.all(6),
            shape=ft.RoundedRectangleBorder(radius=8),
        ),
    )

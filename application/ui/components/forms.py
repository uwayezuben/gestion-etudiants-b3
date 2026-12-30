"""Champs de formulaire minimalistes et cohérents."""

import flet as ft

from application.ui.theme import (
    BG_MAIN,
    BORDER_FOCUS,
    BORDER_SUBTLE,
    ERR_FG,
    RADIUS_INPUT,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)


def text_field(
    label: str,
    value: str = "",
    hint_text: str = "",
    helper_text: str = "",
    prefix_icon: ft.IconData | None = None,
    width: int | float | None = None,
    expand: bool | int | None = None,
    on_change=None,
    keyboard_type: ft.KeyboardType | None = None,
    input_filter: ft.InputFilter | None = None,
    dense: bool = False,
) -> ft.TextField:
    """Champ texte sobre avec bordure fine et focus vert sauge."""
    return ft.TextField(
        label=label,
        value=value,
        hint_text=hint_text or None,
        helper=ft.Text(helper_text, size=11, color=TEXT_MUTED) if helper_text else None,
        prefix_icon=prefix_icon,
        width=width,
        expand=expand,
        dense=dense,
        on_change=on_change,
        keyboard_type=keyboard_type,
        input_filter=input_filter,
        text_size=13,
        color=TEXT_PRIMARY,
        bgcolor=ft.Colors.WHITE,
        border_radius=RADIUS_INPUT,
        border_color=BORDER_SUBTLE,
        focused_border_color=BORDER_FOCUS,
        error_style=ft.TextStyle(color=ERR_FG, size=11),
        label_style=ft.TextStyle(color=TEXT_SECONDARY, size=12),
        hint_style=ft.TextStyle(color=TEXT_MUTED, size=12),
        cursor_color=BORDER_FOCUS,
        content_padding=ft.Padding.symmetric(horizontal=12, vertical=10),
    )


def dropdown_field(
    label: str,
    options: list[tuple[str, str]],
    value: str | None = None,
    width: int | float | None = None,
    expand: bool | int | None = None,
    on_select=None,
    dense: bool = False,
) -> ft.Dropdown:
    """Liste déroulante harmonisée avec les champs texte."""
    return ft.Dropdown(
        label=label,
        value=value,
        width=width,
        expand=expand,
        dense=dense,
        enable_search=False,
        on_select=on_select,
        options=[ft.dropdown.Option(key=k, text=t) for k, t in options],
        text_size=13,
        color=TEXT_PRIMARY,
        bgcolor=ft.Colors.WHITE,
        filled=True,
        fill_color=ft.Colors.WHITE,
        label_style=ft.TextStyle(color=TEXT_SECONDARY, size=12),
        border_radius=RADIUS_INPUT,
        border_color=BORDER_SUBTLE,
        focused_border_color=BORDER_FOCUS,
        content_padding=ft.Padding.symmetric(horizontal=12, vertical=10),
    )

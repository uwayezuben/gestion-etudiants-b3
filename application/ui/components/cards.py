"""Cartes discrètes, en-têtes, badges, barres de progression et onglets épurés."""

import flet as ft

from application.ui.theme import (
    BEIGE,
    BEIGE_DARK,
    BG_CARD,
    BG_SECONDARY,
    BORDER_SUBTLE,
    RADIUS_BADGE,
    RADIUS_CARD,
    SAGE,
    SAGE_SOFT,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)


def surface_card(
    content: ft.Control,
    padding: int = 20,
    expand: bool | int | None = None,
    bgcolor: str = BG_CARD,
) -> ft.Container:
    """Carte minimaliste blanche à bordure ultra fine, sans ombre agressive."""
    return ft.Container(
        content=content,
        bgcolor=bgcolor,
        border=ft.Border.all(1, BORDER_SUBTLE),
        border_radius=RADIUS_CARD,
        padding=ft.Padding.all(padding),
        expand=expand,
    )


def page_header(
    title: str,
    subtitle: str,
    actions: list[ft.Control] | None = None,
) -> ft.Row:
    """En-tête épuré d'une page avec titre, sous-titre et actions éventuelles."""
    right = ft.Row(controls=actions or [], spacing=10)
    return ft.Row(
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Column(
                spacing=3,
                controls=[
                    ft.Text(title, size=24, weight=ft.FontWeight.W_600, color=TEXT_PRIMARY),
                    ft.Text(subtitle, size=13, color=TEXT_SECONDARY),
                ],
            ),
            right,
        ],
    )


def kpi_card(
    label: str,
    value: str,
    subtitle: str,
    icon: ft.IconData,
    accent: str = SAGE,
    icon_bg: str = SAGE_SOFT,
) -> ft.Container:
    """Carte indicateur clé sobre et aérée."""
    return surface_card(
        padding=18,
        expand=True,
        content=ft.Column(
            spacing=10,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text(label, size=12, weight=ft.FontWeight.W_500, color=TEXT_SECONDARY),
                        ft.Container(
                            content=ft.Icon(icon, size=18, color=accent),
                            bgcolor=icon_bg,
                            border_radius=9,
                            padding=ft.Padding.all(7),
                        ),
                    ],
                ),
                ft.Text(value, size=28, weight=ft.FontWeight.W_600, color=TEXT_PRIMARY),
                ft.Text(subtitle, size=12, color=TEXT_MUTED),
            ],
        ),
    )


def badge(
    text: str,
    fg: str = BEIGE_DARK,
    bg: str = BEIGE,
) -> ft.Container:
    """Pastille discrète pour les filières, mentions et statuts."""
    return ft.Container(
        content=ft.Text(text, size=11, weight=ft.FontWeight.W_600, color=fg),
        bgcolor=bg,
        border_radius=RADIUS_BADGE,
        padding=ft.Padding.symmetric(horizontal=10, vertical=4),
    )


def progress_bar_row(
    label: str,
    right_text: str,
    ratio: float,
    color: str = SAGE,
    helper: str = "",
) -> ft.Column:
    """Ligne de statistique horizontale minimaliste (0.0 à 1.0)."""
    clamped = max(0.0, min(1.0, ratio))
    controls: list[ft.Control] = [
        ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Text(label, size=13, weight=ft.FontWeight.W_500, color=TEXT_PRIMARY),
                ft.Text(right_text, size=12, weight=ft.FontWeight.W_600, color=TEXT_SECONDARY),
            ],
        ),
        ft.ProgressBar(
            value=clamped,
            height=7,
            color=color,
            bgcolor=BG_SECONDARY,
            border_radius=4,
        ),
    ]
    if helper:
        controls.append(ft.Text(helper, size=11, color=TEXT_MUTED))
    return ft.Column(spacing=5, controls=controls)


def segmented_tabs(
    items: list[tuple[str, str]],
    active_key: str,
    on_select,
) -> ft.Container:
    """Sélecteur d'onglets minimaliste en pilules (blanc cassé / vert sauge)."""
    pills: list[ft.Control] = []
    for key, label in items:
        is_active = key == active_key
        pills.append(
            ft.Container(
                content=ft.Text(
                    label,
                    size=13,
                    weight=ft.FontWeight.W_600 if is_active else ft.FontWeight.W_500,
                    color=ft.Colors.WHITE if is_active else TEXT_SECONDARY,
                ),
                bgcolor=SAGE if is_active else ft.Colors.TRANSPARENT,
                border_radius=8,
                padding=ft.Padding.symmetric(horizontal=16, vertical=8),
                ink=True,
                on_click=lambda _e, k=key: on_select(k),
            )
        )
    return ft.Container(
        content=ft.Row(controls=pills, spacing=4, tight=True),
        bgcolor=BG_SECONDARY,
        border=ft.Border.all(1, BORDER_SUBTLE),
        border_radius=10,
        padding=ft.Padding.all(4),
    )

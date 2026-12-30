"""Boîtes de dialogue modales et notifications discrètes."""

import flet as ft

from application.ui.components.buttons import primary_button, secondary_button, soft_danger_button
from application.ui.theme import (
    BG_CARD,
    ERR_BG,
    ERR_FG,
    OK_BG,
    OK_FG,
    RADIUS_CARD,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    WARN_BG,
    WARN_FG,
)


def show_snackbar(page: ft.Page, message: str, kind: str = "ok") -> None:
    """Affiche une notification discrète en bas d'écran (ok / warn / err)."""
    palette = {
        "ok": (OK_BG, OK_FG),
        "warn": (WARN_BG, WARN_FG),
        "err": (ERR_BG, ERR_FG),
    }
    bg, fg = palette.get(kind, (OK_BG, OK_FG))
    sb = ft.SnackBar(
        content=ft.Text(message, color=fg, size=13, weight=ft.FontWeight.W_500),
        bgcolor=bg,
        duration=3200,
        behavior=ft.SnackBarBehavior.FLOATING,
        shape=ft.RoundedRectangleBorder(radius=10),
    )
    page.show_dialog(sb)


def confirm_dialog(
    page: ft.Page,
    title: str,
    message: str,
    on_confirm,
    confirm_label: str = "Supprimer",
    destructive: bool = True,
) -> None:
    """Ouvre une confirmation modale épurée avant une action sensible."""

    def _close(_e=None):
        page.pop_dialog()

    def _ok(_e):
        page.pop_dialog()
        on_confirm()

    action_btn = (
        soft_danger_button(confirm_label, _ok)
        if destructive
        else primary_button(confirm_label, _ok)
    )

    dlg = ft.AlertDialog(
        modal=True,
        bgcolor=BG_CARD,
        shape=ft.RoundedRectangleBorder(radius=RADIUS_CARD),
        title=ft.Text(title, size=17, weight=ft.FontWeight.W_600, color=TEXT_PRIMARY),
        content=ft.Container(
            width=400,
            content=ft.Text(message, size=13, color=TEXT_SECONDARY),
        ),
        actions=[
            secondary_button("Annuler", _close),
            action_btn,
        ],
        actions_alignment=ft.MainAxisAlignment.END,
        actions_padding=ft.Padding.only(left=20, right=20, bottom=18),
    )
    page.show_dialog(dlg)


def form_dialog(
    page: ft.Page,
    title: str,
    content: ft.Control,
    on_save,
    save_label: str = "Enregistrer",
    width: int = 440,
) -> ft.AlertDialog:
    """Ouvre une modale de formulaire propre et centrée."""

    def _close(_e=None):
        page.pop_dialog()

    dlg = ft.AlertDialog(
        modal=True,
        bgcolor=BG_CARD,
        shape=ft.RoundedRectangleBorder(radius=RADIUS_CARD),
        title=ft.Text(title, size=18, weight=ft.FontWeight.W_600, color=TEXT_PRIMARY),
        content=ft.Container(width=width, content=content),
        actions=[
            secondary_button("Annuler", _close),
            primary_button(save_label, lambda e: on_save(dlg)),
        ],
        actions_alignment=ft.MainAxisAlignment.END,
        actions_padding=ft.Padding.only(left=22, right=22, bottom=18),
    )
    page.show_dialog(dlg)
    return dlg

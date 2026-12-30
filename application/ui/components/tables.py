"""Tableaux minimalistes à séparateurs horizontaux très discrets."""

import flet as ft

from application.ui.theme import (
    BG_CARD,
    BG_SECONDARY,
    BORDER_SUBTLE,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)


def clean_table(
    columns: list[tuple[str, bool]],
    rows: list[list[ft.Control]],
    empty_message: str = "Aucune donnée à afficher.",
) -> ft.Control:
    """Construit un DataTable épuré sans lignes verticales ni bordures épaisses.

    columns : liste de tuples (libellé, numérique)
    rows : liste de lignes (chacune étant une liste de ft.Control)
    """
    if not rows:
        return ft.Container(
            alignment=ft.Alignment.CENTER,
            padding=ft.Padding.symmetric(vertical=36, horizontal=16),
            content=ft.Text(empty_message, size=13, color=TEXT_SECONDARY, italic=True),
        )

    dt_columns = [
        ft.DataColumn(
            label=ft.Text(label, size=12, weight=ft.FontWeight.W_600, color=TEXT_SECONDARY),
            numeric=is_num,
        )
        for label, is_num in columns
    ]
    dt_rows = [
        ft.DataRow(
            cells=[ft.DataCell(cell) for cell in cells],
            color={ft.ControlState.HOVERED: "#F8F7F3"},
        )
        for cells in rows
    ]

    return ft.Container(
        bgcolor=BG_CARD,
        content=ft.DataTable(
            columns=dt_columns,
            rows=dt_rows,
            heading_row_color=BG_SECONDARY,
            heading_row_height=42,
            data_row_min_height=46,
            data_row_max_height=54,
            divider_thickness=0.6,
            horizontal_lines=ft.BorderSide(0.6, BORDER_SUBTLE),
            column_spacing=22,
            horizontal_margin=16,
            show_bottom_border=False,
        ),
    )

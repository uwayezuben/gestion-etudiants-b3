"""Composants graphiques réutilisables (design minimaliste)."""

from .buttons import icon_action, primary_button, secondary_button, soft_danger_button
from .cards import (
    badge,
    kpi_card,
    page_header,
    progress_bar_row,
    segmented_tabs,
    surface_card,
)
from .dialogs import confirm_dialog, form_dialog, show_snackbar
from .forms import dropdown_field, text_field
from .sidebar import Sidebar
from .tables import clean_table

__all__ = [
    "badge",
    "clean_table",
    "confirm_dialog",
    "dropdown_field",
    "form_dialog",
    "icon_action",
    "kpi_card",
    "page_header",
    "primary_button",
    "progress_bar_row",
    "secondary_button",
    "segmented_tabs",
    "show_snackbar",
    "Sidebar",
    "soft_danger_button",
    "surface_card",
    "text_field",
]

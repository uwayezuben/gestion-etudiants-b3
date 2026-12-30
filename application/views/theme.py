"""Charte graphique et styles ttk modernes pour GestÉtudiants B3."""

import tkinter as tk
from tkinter import ttk

# Palette sobre et professionnelle
SIDEBAR_BG = "#1B2A4A"
SIDEBAR_HOVER = "#263B63"
SIDEBAR_ACTIVE = "#2563EB"
SIDEBAR_TEXT = "#E2E8F0"
SIDEBAR_MUTED = "#94A3B8"

PAGE_BG = "#F4F6FA"
CARD_BG = "#FFFFFF"
BORDER_COLOR = "#DCE3EE"

TEXT_PRIMARY = "#0F172A"
TEXT_SECONDARY = "#475569"
TEXT_MUTED = "#64748B"

PRIMARY = "#2563EB"
PRIMARY_DARK = "#1D4ED8"
SUCCESS = "#0F766E"
SUCCESS_BG = "#CCFBF1"
DANGER = "#BE123C"
DANGER_BG = "#FFE4E6"
WARNING = "#B45309"
WARNING_BG = "#FEF3C7"
NEUTRAL_BTN = "#E2E8F0"
NEUTRAL_BTN_HOVER = "#CBD5E1"

FONT_FAMILY = "Segoe UI"
FONT_TITLE = (FONT_FAMILY, 16, "bold")
FONT_SUBTITLE = (FONT_FAMILY, 10)
FONT_SECTION = (FONT_FAMILY, 11, "bold")
FONT_BODY = (FONT_FAMILY, 9)
FONT_BODY_BOLD = (FONT_FAMILY, 9, "bold")
FONT_KPI = (FONT_FAMILY, 22, "bold")
FONT_SMALL = (FONT_FAMILY, 8)


def apply_theme(root: tk.Tk) -> ttk.Style:
    """Configure les styles ttk globaux de l'application."""
    style = ttk.Style(root)
    style.theme_use("clam")

    root.configure(bg=PAGE_BG)

    style.configure(".", font=FONT_BODY, background=PAGE_BG, foreground=TEXT_PRIMARY)

    # Frame & Card
    style.configure("Page.TFrame", background=PAGE_BG)
    style.configure("Card.TFrame", background=CARD_BG, relief="flat")
    style.configure("Sidebar.TFrame", background=SIDEBAR_BG)

    # Labels
    style.configure("PageTitle.TLabel", font=FONT_TITLE, background=PAGE_BG, foreground=TEXT_PRIMARY)
    style.configure("PageSubtitle.TLabel", font=FONT_SUBTITLE, background=PAGE_BG, foreground=TEXT_MUTED)
    style.configure("CardTitle.TLabel", font=FONT_SECTION, background=CARD_BG, foreground=TEXT_PRIMARY)
    style.configure("CardBody.TLabel", font=FONT_BODY, background=CARD_BG, foreground=TEXT_SECONDARY)
    style.configure("FormLabel.TLabel", font=FONT_BODY_BOLD, background=CARD_BG, foreground=TEXT_PRIMARY)
    style.configure("KpiValue.TLabel", font=FONT_KPI, background=CARD_BG, foreground=PRIMARY)
    style.configure("KpiLabel.TLabel", font=FONT_BODY, background=CARD_BG, foreground=TEXT_MUTED)

    # Buttons
    style.configure(
        "Primary.TButton",
        font=FONT_BODY_BOLD,
        background=PRIMARY,
        foreground="#FFFFFF",
        padding=(12, 6),
        borderwidth=0,
        relief="flat",
    )
    style.map(
        "Primary.TButton",
        background=[("active", PRIMARY_DARK), ("pressed", PRIMARY_DARK), ("disabled", "#94A3B8")],
        foreground=[("disabled", "#F1F5F9")],
    )

    style.configure(
        "Success.TButton",
        font=FONT_BODY_BOLD,
        background=SUCCESS,
        foreground="#FFFFFF",
        padding=(12, 6),
        borderwidth=0,
        relief="flat",
    )
    style.map("Success.TButton", background=[("active", "#115E59")])

    style.configure(
        "Danger.TButton",
        font=FONT_BODY_BOLD,
        background=DANGER,
        foreground="#FFFFFF",
        padding=(12, 6),
        borderwidth=0,
        relief="flat",
    )
    style.map("Danger.TButton", background=[("active", "#9F1239")])

    style.configure(
        "Secondary.TButton",
        font=FONT_BODY_BOLD,
        background=NEUTRAL_BTN,
        foreground=TEXT_PRIMARY,
        padding=(12, 6),
        borderwidth=0,
        relief="flat",
    )
    style.map("Secondary.TButton", background=[("active", NEUTRAL_BTN_HOVER)])

    # Entries & Comboboxes
    style.configure("TEntry", padding=(6, 4), fieldbackground="#FFFFFF", bordercolor=BORDER_COLOR)
    style.configure("TCombobox", padding=(6, 4), fieldbackground="#FFFFFF", bordercolor=BORDER_COLOR)

    # Treeview
    style.configure(
        "Treeview",
        background="#FFFFFF",
        foreground=TEXT_PRIMARY,
        fieldbackground="#FFFFFF",
        rowheight=28,
        font=FONT_BODY,
        borderwidth=1,
        bordercolor=BORDER_COLOR,
    )
    style.configure(
        "Treeview.Heading",
        background="#EEF2F8",
        foreground=TEXT_PRIMARY,
        font=FONT_BODY_BOLD,
        padding=(8, 6),
        relief="flat",
        borderwidth=1,
        bordercolor=BORDER_COLOR,
    )
    style.map(
        "Treeview",
        background=[("selected", "#DBEAFE")],
        foreground=[("selected", TEXT_PRIMARY)],
    )
    style.map("Treeview.Heading", background=[("active", "#E2E8F0")])

    # Notebook
    style.configure("TNotebook", background=PAGE_BG, borderwidth=0)
    style.configure(
        "TNotebook.Tab",
        font=FONT_BODY_BOLD,
        padding=(14, 7),
        background="#E2E8F0",
        foreground=TEXT_SECONDARY,
        borderwidth=0,
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", CARD_BG)],
        foreground=[("selected", PRIMARY)],
    )

    return style


def create_card(parent: tk.Widget, padding: int = 14) -> tk.Frame:
    """Crée un conteneur de type carte blanche avec bordure fine."""
    frame = tk.Frame(
        parent,
        bg=CARD_BG,
        highlightbackground=BORDER_COLOR,
        highlightthickness=1,
        bd=0,
    )
    inner = tk.Frame(frame, bg=CARD_BG, padx=padding, pady=padding)
    inner.pack(fill="both", expand=True)
    frame.inner = inner  # type: ignore[attr-defined]
    return frame


def format_note(val: float | None) -> str:
    """Formate une note numérique sur 20 avec 2 décimales."""
    if val is None:
        return "—"
    return f"{val:.2f}".replace(".", ",")


def make_page_header(parent: tk.Widget, title: str, subtitle: str) -> tk.Frame:
    """Crée l'en-tête standard d'une vue."""
    header = tk.Frame(parent, bg=PAGE_BG)
    tk.Label(header, text=title, font=FONT_TITLE, bg=PAGE_BG, fg=TEXT_PRIMARY).pack(anchor="w")
    tk.Label(header, text=subtitle, font=FONT_SUBTITLE, bg=PAGE_BG, fg=TEXT_MUTED).pack(
        anchor="w", pady=(2, 0)
    )
    return header

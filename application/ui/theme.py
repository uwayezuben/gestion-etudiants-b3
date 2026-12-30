"""Charte graphique minimaliste et élégante pour l'interface Flet (GestÉtudiants B3).

Palette inspirée d'un logiciel universitaire moderne :
- Fond principal blanc cassé (#F7F6F2)
- Surfaces secondaires gris très clair (#EFEFE9)
- Accent vert sauge (#6B8E71)
- Éléments secondaires beige doux (#EAE1D3)
- Textes principaux gris foncé (#2F3437)
"""

# Couleurs principales
BG_MAIN = "#F7F6F2"          # Blanc cassé
BG_SECONDARY = "#EFEFE9"     # Gris très clair
BG_CARD = "#FFFFFF"          # Carte discrète
BG_SIDEBAR = "#F1EFEA"       # Barre latérale épurée

BORDER_SUBTLE = "#E4E1D9"    # Bordure fine et douce
BORDER_FOCUS = "#6B8E71"     # Vert sauge

# Accents & neutres
SAGE = "#6B8E71"             # Vert sauge principal
SAGE_DARK = "#54745A"
SAGE_SOFT = "#E7EFE8"        # Fond léger vert sauge

BEIGE = "#EAE1D3"            # Beige doux
BEIGE_DARK = "#5E5240"

TEXT_PRIMARY = "#2F3437"     # Gris foncé
TEXT_SECONDARY = "#64696C"
TEXT_MUTED = "#8E9295"

# Sémantique douce (sans couleurs criardes)
OK_FG = "#4B7654"
OK_BG = "#E6F0E8"
WARN_FG = "#93713E"
WARN_BG = "#F6EFE2"
ERR_FG = "#AE5555"
ERR_BG = "#F7EBEB"

RADIUS_CARD = 12
RADIUS_BTN = 9
RADIUS_INPUT = 8
RADIUS_BADGE = 20

FONT_FAMILY = "Segoe UI"


def format_note(val: float | None) -> str:
    """Formate une note sur 20 avec virgule française."""
    if val is None:
        return "—"
    return f"{val:.2f}".replace(".", ",")

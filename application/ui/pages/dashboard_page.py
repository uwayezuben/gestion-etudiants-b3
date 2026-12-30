"""Page Tableau de bord — indicateurs clés et synthèses épurées."""

import flet as ft

from application.ui.components import (
    badge,
    clean_table,
    kpi_card,
    page_header,
    primary_button,
    progress_bar_row,
    secondary_button,
    surface_card,
)
from application.ui.theme import (
    BEIGE,
    BEIGE_DARK,
    ERR_BG,
    ERR_FG,
    OK_BG,
    OK_FG,
    SAGE,
    SAGE_SOFT,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    WARN_BG,
    WARN_FG,
    format_note,
)


def build_dashboard_page(app) -> ft.Control:
    """Construit la vue Tableau de bord avec des données temps réel."""
    stats = app.resultat_ctrl.statistiques_globales()
    filieres_map = {f["code"]: f["effectif"] for f in stats["repartition_filieres"]}
    nb_total = stats["nb_etudiants"]
    nb_iabd = filieres_map.get("IABD", 0)
    nb_gl = filieres_map.get("GL", 0)
    nb_ues = stats["nb_ues"]

    header = page_header(
        "Tableau de bord",
        "Vue d'ensemble de la promotion Bachelor 3 — Filières IABD & GL",
        actions=[
            secondary_button(
                "Saisir des notes",
                lambda _e: app.navigate("notes"),
                icon=ft.Icons.EDIT_NOTE_ROUNDED,
            ),
            primary_button(
                "Nouvel étudiant",
                lambda _e: app.navigate("etudiants"),
                icon=ft.Icons.ADD_ROUNDED,
            ),
        ],
    )

    kpis = ft.Row(
        spacing=16,
        controls=[
            kpi_card(
                "Total étudiants",
                str(nb_total),
                "Effectif global inscrit",
                ft.Icons.PEOPLE_OUTLINE_ROUNDED,
                accent=SAGE,
                icon_bg=SAGE_SOFT,
            ),
            kpi_card(
                "Filière IABD",
                str(nb_iabd),
                "IA et Big Data",
                ft.Icons.INSIGHTS_ROUNDED,
                accent=SAGE,
                icon_bg=SAGE_SOFT,
            ),
            kpi_card(
                "Filière GL",
                str(nb_gl),
                "Génie Logiciel",
                ft.Icons.CODE_ROUNDED,
                accent=BEIGE_DARK,
                icon_bg=BEIGE,
            ),
            kpi_card(
                "Unités d'enseignement",
                str(nb_ues),
                "Communes aux deux filières",
                ft.Icons.MENU_BOOK_OUTLINED,
                accent=BEIGE_DARK,
                icon_bg=BEIGE,
            ),
        ],
    )

    # Synthèse par UE
    ue_rows: list[ft.Control] = []
    for u in stats["stats_ues"]:
        moy = u["moyenne_classe"]
        ratio = (moy / 20.0) if moy is not None else 0.0
        col = SAGE if (moy is not None and moy >= 10) else (ERR_FG if moy is not None else "#C7C4BC")
        ue_rows.append(
            progress_bar_row(
                f"{u['intitule']}  (coeff. {u['coefficient']:g})",
                f"{format_note(moy)} / 20" if moy is not None else "—",
                ratio,
                color=col,
                helper=f"Réussite : {u['taux_reussite']:.0f} %  •  {u['nb_evalues']}/{u['nb_total']} évalué(s)",
            )
        )

    ue_card = surface_card(
        padding=22,
        expand=3,
        content=ft.Column(
            spacing=16,
            controls=[
                ft.Text(
                    "Performance par unité d'enseignement",
                    size=15,
                    weight=ft.FontWeight.W_600,
                    color=TEXT_PRIMARY,
                ),
                ft.Column(controls=ue_rows, spacing=14),
            ],
        ),
    )

    # Carte récapitulative
    moy_gen = stats["moyenne_generale"]
    sexe_map = stats["repartition_sexe"]
    nb_f = sexe_map.get("Féminin", 0)
    nb_m = sexe_map.get("Masculin", 0)
    total_s = max(nb_f + nb_m, 1)

    summary_card = surface_card(
        padding=22,
        expand=2,
        content=ft.Column(
            spacing=16,
            controls=[
                ft.Text(
                    "Récapitulatif académique",
                    size=15,
                    weight=ft.FontWeight.W_600,
                    color=TEXT_PRIMARY,
                ),
                ft.Row(
                    spacing=12,
                    controls=[
                        ft.Container(
                            expand=True,
                            bgcolor=SAGE_SOFT,
                            border_radius=10,
                            padding=ft.Padding.all(14),
                            content=ft.Column(
                                spacing=2,
                                controls=[
                                    ft.Text("Moyenne promo", size=11, color=TEXT_SECONDARY),
                                    ft.Text(
                                        f"{format_note(moy_gen)}" if moy_gen is not None else "—",
                                        size=22,
                                        weight=ft.FontWeight.W_600,
                                        color=OK_FG,
                                    ),
                                    ft.Text("sur 20", size=11, color=TEXT_MUTED),
                                ],
                            ),
                        ),
                        ft.Container(
                            expand=True,
                            bgcolor=BEIGE,
                            border_radius=10,
                            padding=ft.Padding.all(14),
                            content=ft.Column(
                                spacing=2,
                                controls=[
                                    ft.Text("Taux de réussite", size=11, color=TEXT_SECONDARY),
                                    ft.Text(
                                        f"{stats['taux_reussite']:.1f} %".replace(".", ","),
                                        size=22,
                                        weight=ft.FontWeight.W_600,
                                        color=BEIGE_DARK,
                                    ),
                                    ft.Text(
                                        f"{stats['nb_admis']}/{stats['nb_complets']} complet(s)",
                                        size=11,
                                        color=TEXT_MUTED,
                                    ),
                                ],
                            ),
                        ),
                    ],
                ),
                progress_bar_row(
                    "Féminin",
                    f"{nb_f} étudiante(s)",
                    nb_f / total_s,
                    color=SAGE,
                ),
                progress_bar_row(
                    "Masculin",
                    f"{nb_m} étudiant(s)",
                    nb_m / total_s,
                    color="#A99980",
                ),
                ft.Text(
                    "Règles actives : matricules 1 à 100 • barème /20 • 50 % CC / 50 % Examen",
                    size=11,
                    color=TEXT_MUTED,
                ),
            ],
        ),
    )

    # Top 5
    top_rows = []
    for b in stats["top_etudiants"]:
        dec = b["decision"]
        bg, fg = (
            (OK_BG, OK_FG)
            if dec == "Admis(e)"
            else (ERR_BG, ERR_FG)
            if dec == "Ajourné(e)"
            else (WARN_BG, WARN_FG)
        )
        top_rows.append(
            [
                ft.Text(f"#{b['rang']}", size=13, weight=ft.FontWeight.W_600, color=TEXT_SECONDARY),
                ft.Text(str(b["matricule"]), size=13, color=TEXT_PRIMARY),
                ft.Text(b["nom"], size=13, weight=ft.FontWeight.W_500, color=TEXT_PRIMARY),
                badge(b["code_filiere"]),
                ft.Text(
                    f"{format_note(b['moyenne_generale'])} / 20",
                    size=13,
                    weight=ft.FontWeight.W_600,
                    color=TEXT_PRIMARY,
                ),
                badge(dec, fg=fg, bg=bg),
            ]
        )

    top_card = surface_card(
        padding=20,
        content=ft.Column(
            spacing=12,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text(
                            "Meilleurs résultats actuels",
                            size=15,
                            weight=ft.FontWeight.W_600,
                            color=TEXT_PRIMARY,
                        ),
                        secondary_button(
                            "Voir tout le classement",
                            lambda _e: app.open_notes_tab("classement"),
                            height=34,
                        ),
                    ],
                ),
                clean_table(
                    columns=[
                        ("Rang", False),
                        ("Matricule", True),
                        ("Étudiant", False),
                        ("Filière", False),
                        ("Moyenne", True),
                        ("Décision", False),
                    ],
                    rows=top_rows,
                    empty_message="Aucun résultat complet pour le moment.",
                ),
            ],
        ),
    )

    return ft.Column(
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        spacing=22,
        controls=[
            header,
            kpis,
            ft.Row(spacing=18, vertical_alignment=ft.CrossAxisAlignment.START, controls=[ue_card, summary_card]),
            top_card,
        ],
    )

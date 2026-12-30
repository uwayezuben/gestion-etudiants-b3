"""Page Filières — présentation épurée et gestion de IABD et GL."""

import flet as ft

from application.ui.components import (
    badge,
    confirm_dialog,
    form_dialog,
    icon_action,
    page_header,
    primary_button,
    show_snackbar,
    surface_card,
    text_field,
)
from application.ui.theme import (
    BEIGE,
    BEIGE_DARK,
    ERR_FG,
    SAGE,
    SAGE_SOFT,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    format_note,
)


def build_filieres_page(app) -> ft.Control:
    """Affiche les filières (IABD et GL) sous forme de cartes élégantes."""

    def open_filiere_form(filiere=None):
        is_edit = filiere is not None
        tf_code = text_field("Code *", value=filiere.code if is_edit else "", hint_text="Ex. IABD")
        tf_lib = text_field("Libellé *", value=filiere.libelle if is_edit else "", hint_text="Ex. Intelligence Artificielle et Big Data")
        tf_desc = text_field("Description", value=filiere.description if is_edit else "", hint_text="Courte description du parcours")
        err_lbl = ft.Text("", size=12, color=ERR_FG, visible=False)

        def save(_dlg):
            try:
                if is_edit:
                    app.filiere_ctrl.modifier_filiere(
                        filiere.id_filiere, tf_code.value or "", tf_lib.value or "", tf_desc.value or ""
                    )
                    msg = f"Filière « {(tf_code.value or '').strip().upper()} » mise à jour."
                else:
                    f = app.filiere_ctrl.ajouter_filiere(
                        tf_code.value or "", tf_lib.value or "", tf_desc.value or ""
                    )
                    msg = f"Filière « {f.code} » ajoutée."
            except ValueError as exc:
                err_lbl.value = str(exc)
                err_lbl.visible = True
                err_lbl.update()
                return
            app.page.pop_dialog()
            show_snackbar(app.page, msg, "ok")
            app.refresh_page()

        form_dialog(
            app.page,
            title="Modifier la filière" if is_edit else "Nouvelle filière",
            content=ft.Column(tight=True, spacing=14, controls=[tf_code, tf_lib, tf_desc, err_lbl]),
            on_save=save,
        )

    def ask_delete(filiere):
        def do_delete():
            try:
                app.filiere_ctrl.supprimer_filiere(filiere.id_filiere)
                show_snackbar(app.page, f"Filière « {filiere.code} » supprimée.", "ok")
                app.refresh_page()
            except ValueError as exc:
                show_snackbar(app.page, str(exc), "err")

        confirm_dialog(
            app.page,
            title="Supprimer la filière ?",
            message=f"Souhaitez-vous supprimer la filière « {filiere.code} — {filiere.libelle} » ?",
            on_confirm=do_delete,
        )

    filieres = app.filiere_ctrl.lister_filieres()
    cards: list[ft.Control] = []

    for f in filieres:
        is_iabd = f.code == "IABD"
        classement = app.resultat_ctrl.classement_general(id_filiere=f.id_filiere)
        moys = [b["moyenne_generale"] for b in classement if b["moyenne_generale"] is not None]
        moy_fil = (sum(moys) / len(moys)) if moys else None

        cards.append(
            surface_card(
                padding=24,
                expand=True,
                content=ft.Column(
                    spacing=14,
                    controls=[
                        ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.Row(
                                    spacing=10,
                                    controls=[
                                        ft.Container(
                                            width=42,
                                            height=42,
                                            border_radius=11,
                                            bgcolor=SAGE_SOFT if is_iabd else BEIGE,
                                            alignment=ft.Alignment.CENTER,
                                            content=ft.Icon(
                                                ft.Icons.INSIGHTS_ROUNDED if is_iabd else ft.Icons.CODE_ROUNDED,
                                                color=SAGE if is_iabd else BEIGE_DARK,
                                                size=22,
                                            ),
                                        ),
                                        badge(
                                            f.code,
                                            fg=SAGE if is_iabd else BEIGE_DARK,
                                            bg=SAGE_SOFT if is_iabd else BEIGE,
                                        ),
                                    ],
                                ),
                                ft.Row(
                                    spacing=2,
                                    controls=[
                                        icon_action(
                                            ft.Icons.EDIT_OUTLINED,
                                            "Modifier",
                                            lambda _e, fil=f: open_filiere_form(fil),
                                            color=SAGE,
                                        ),
                                        icon_action(
                                            ft.Icons.DELETE_OUTLINE_ROUNDED,
                                            "Supprimer",
                                            lambda _e, fil=f: ask_delete(fil),
                                            color=ERR_FG,
                                        ),
                                    ],
                                ),
                            ],
                        ),
                        ft.Text(f.libelle, size=18, weight=ft.FontWeight.W_600, color=TEXT_PRIMARY),
                        ft.Text(
                            f.description or "Aucune description renseignée.",
                            size=13,
                            color=TEXT_SECONDARY,
                        ),
                        ft.Divider(height=1, color="#EAE7DF"),
                        ft.Row(
                            spacing=24,
                            controls=[
                                ft.Column(
                                    spacing=2,
                                    controls=[
                                        ft.Text("Effectif inscrit", size=11, color=TEXT_MUTED),
                                        ft.Text(
                                            f"{f.nb_etudiants} étudiant(s)",
                                            size=15,
                                            weight=ft.FontWeight.W_600,
                                            color=TEXT_PRIMARY,
                                        ),
                                    ],
                                ),
                                ft.Column(
                                    spacing=2,
                                    controls=[
                                        ft.Text("Moyenne filière", size=11, color=TEXT_MUTED),
                                        ft.Text(
                                            f"{format_note(moy_fil)} / 20" if moy_fil is not None else "—",
                                            size=15,
                                            weight=ft.FontWeight.W_600,
                                            color=SAGE if is_iabd else BEIGE_DARK,
                                        ),
                                    ],
                                ),
                                ft.Column(
                                    spacing=2,
                                    controls=[
                                        ft.Text("UE communes", size=11, color=TEXT_MUTED),
                                        ft.Text(
                                            f"{len(app.ue_ctrl.lister_ues())} UE",
                                            size=15,
                                            weight=ft.FontWeight.W_600,
                                            color=TEXT_PRIMARY,
                                        ),
                                    ],
                                ),
                            ],
                        ),
                    ],
                ),
            )
        )

    rows_layout: list[ft.Control] = []
    for i in range(0, len(cards), 2):
        chunk = cards[i : i + 2]
        if len(chunk) == 1:
            chunk.append(ft.Container(expand=True))
        rows_layout.append(ft.Row(spacing=18, controls=chunk))

    return ft.Column(
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        spacing=20,
        controls=[
            page_header(
                "Filières",
                "Parcours d'enseignement Bachelor 3 partageant les quatre unités d'enseignement",
                actions=[
                    primary_button(
                        "Nouvelle filière",
                        lambda _e: open_filiere_form(),
                        icon=ft.Icons.ADD_ROUNDED,
                    )
                ],
            ),
            *rows_layout,
        ],
    )

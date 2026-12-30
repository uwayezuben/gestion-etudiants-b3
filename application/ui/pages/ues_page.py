"""Page Unités d'enseignement — gestion des 4 UE communes aux filières IABD et GL."""

import flet as ft

from application.ui.components import (
    badge,
    clean_table,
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


def build_ues_page(app) -> ft.Control:
    """Construit la page des unités d'enseignement communes."""

    def open_ue_form(ue=None):
        is_edit = ue is not None
        tf_code = text_field("Code *", value=ue.code if is_edit else "", hint_text="Ex. PROG")
        tf_intitule = text_field("Intitulé *", value=ue.intitule if is_edit else "", hint_text="Ex. Programmation")
        tf_coeff = text_field(
            "Coefficient *",
            value=f"{ue.coefficient:g}" if is_edit else "",
            hint_text="Ex. 4",
            helper_text="La modification recalcule instantanément les moyennes générales.",
            keyboard_type=ft.KeyboardType.NUMBER,
        )
        tf_desc = text_field("Description", value=ue.description if is_edit else "")
        err_lbl = ft.Text("", size=12, color=ERR_FG, visible=False)

        def save(_dlg):
            try:
                if is_edit:
                    updated = app.ue_ctrl.modifier_ue(
                        ue.id_ue,
                        tf_code.value or "",
                        tf_intitule.value or "",
                        tf_coeff.value or "",
                        tf_desc.value or "",
                    )
                    msg = f"UE « {updated.intitule} » mise à jour (coeff. {updated.coefficient:g})."
                else:
                    created = app.ue_ctrl.ajouter_ue(
                        tf_code.value or "",
                        tf_intitule.value or "",
                        tf_coeff.value or "",
                        tf_desc.value or "",
                    )
                    msg = f"UE « {created.intitule} » ajoutée."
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
            title="Modifier l'UE" if is_edit else "Nouvelle unité d'enseignement",
            content=ft.Column(
                tight=True,
                spacing=14,
                controls=[tf_code, tf_intitule, tf_coeff, tf_desc, err_lbl],
            ),
            on_save=save,
        )

    def ask_delete(ue):
        def do_delete():
            try:
                app.ue_ctrl.supprimer_ue(ue.id_ue)
                show_snackbar(app.page, f"UE « {ue.intitule} » supprimée.", "ok")
                app.refresh_page()
            except ValueError as exc:
                show_snackbar(app.page, str(exc), "err")

        confirm_dialog(
            app.page,
            title="Supprimer l'UE ?",
            message=f"Confirmez-vous la suppression de « {ue.intitule} » ?",
            on_confirm=do_delete,
        )

    ues = app.ue_ctrl.lister_ues()
    total_coeff = sum(u.coefficient for u in ues)
    rows = []
    for u in ues:
        st = app.resultat_ctrl.statistiques_par_ue(u.id_ue)
        rows.append(
            [
                badge(u.code, fg=SAGE, bg=SAGE_SOFT),
                ft.Column(
                    spacing=2,
                    controls=[
                        ft.Text(u.intitule, size=13, weight=ft.FontWeight.W_600, color=TEXT_PRIMARY),
                        ft.Text(u.description or "—", size=11, color=TEXT_MUTED),
                    ],
                ),
                badge(f"Coeff. {u.coefficient:g}", fg=BEIGE_DARK, bg=BEIGE),
                ft.Text(
                    f"{format_note(st['moyenne_classe'])} / 20" if st["moyenne_classe"] is not None else "—",
                    size=13,
                    weight=ft.FontWeight.W_600,
                    color=TEXT_PRIMARY,
                ),
                ft.Text(f"{st['taux_reussite']:.0f} %", size=13, color=TEXT_SECONDARY),
                ft.Row(
                    spacing=2,
                    tight=True,
                    controls=[
                        icon_action(
                            ft.Icons.EDIT_OUTLINED,
                            "Modifier",
                            lambda _e, item=u: open_ue_form(item),
                            color=SAGE,
                        ),
                        icon_action(
                            ft.Icons.DELETE_OUTLINE_ROUNDED,
                            "Supprimer",
                            lambda _e, item=u: ask_delete(item),
                            color=ERR_FG,
                        ),
                    ],
                ),
            ]
        )

    return ft.Column(
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        spacing=20,
        controls=[
            page_header(
                "Unités d'enseignement",
                "UE communes aux filières IABD et GL — Coefficients modifiables dynamiquement",
                actions=[
                    primary_button(
                        "Ajouter une UE",
                        lambda _e: open_ue_form(),
                        icon=ft.Icons.ADD_ROUNDED,
                    )
                ],
            ),
            surface_card(
                padding=20,
                content=ft.Column(
                    spacing=14,
                    controls=[
                        ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Text(
                                    "Programme commun Bachelor 3",
                                    size=15,
                                    weight=ft.FontWeight.W_600,
                                    color=TEXT_PRIMARY,
                                ),
                                badge(f"Total coefficients : {total_coeff:g}", fg=BEIGE_DARK, bg=BEIGE),
                            ],
                        ),
                        clean_table(
                            columns=[
                                ("Code", False),
                                ("Intitulé et description", False),
                                ("Coefficient", False),
                                ("Moyenne classe", True),
                                ("Réussite", True),
                                ("Actions", False),
                            ],
                            rows=rows,
                            empty_message="Aucune unité d'enseignement enregistrée.",
                        ),
                    ],
                ),
            ),
        ],
    )

"""Page Étudiants — tableau moderne, recherche, filtrage et validation matricule [1..100]."""

import flet as ft

from application.config import MATRICULE_MAX, MATRICULE_MIN, SEXES_AUTORISES
from application.models.etudiant import valider_matricule
from application.ui.components import (
    badge,
    clean_table,
    confirm_dialog,
    dropdown_field,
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
)


def build_etudiants_page(app) -> ft.Control:
    """Construit la page de gestion des étudiants."""
    filieres = app.filiere_ctrl.lister_filieres()
    search_state = {"query": "", "filiere_id": "ALL"}

    table_holder = ft.Container()
    lbl_count = ft.Text("", size=12, color=TEXT_MUTED)

    def open_student_form(etudiant=None):
        is_edit = etudiant is not None
        if not filieres:
            show_snackbar(app.page, "Créez d'abord une filière avant d'ajouter un étudiant.", "warn")
            return

        tf_mat = text_field(
            label=f"Matricule ({MATRICULE_MIN} à {MATRICULE_MAX}) *",
            value=str(etudiant.matricule) if is_edit else "",
            hint_text="Ex. 15",
            helper_text=f"Entier unique compris entre {MATRICULE_MIN} et {MATRICULE_MAX} inclus",
            keyboard_type=ft.KeyboardType.NUMBER,
            prefix_icon=ft.Icons.TAG_ROUNDED,
        )
        tf_nom = text_field(
            label="Nom complet *",
            value=etudiant.nom if is_edit else "",
            hint_text="Ex. Amina Diallo",
            prefix_icon=ft.Icons.PERSON_OUTLINE_ROUNDED,
        )
        dd_sexe = dropdown_field(
            label="Sexe *",
            options=[(s, s) for s in SEXES_AUTORISES],
            value=etudiant.sexe if is_edit else SEXES_AUTORISES[0],
        )
        dd_filiere = dropdown_field(
            label="Filière *",
            options=[(str(f.id_filiere), f"{f.code} — {f.libelle}") for f in filieres],
            value=str(etudiant.id_filiere) if is_edit else str(filieres[0].id_filiere),
        )
        err_text = ft.Text("", size=12, color=ERR_FG, visible=False)

        def validate_live(_e=None):
            raw = (tf_mat.value or "").strip()
            if not raw:
                tf_mat.error = None
            else:
                try:
                    valider_matricule(raw)
                    tf_mat.error = None
                except ValueError as exc:
                    tf_mat.error = str(exc)
            tf_mat.update()

        tf_mat.on_change = validate_live

        def save(dlg):
            err_text.visible = False
            tf_mat.error = None
            tf_nom.error = None
            try:
                mat_val = valider_matricule(tf_mat.value or "")
            except ValueError as exc:
                tf_mat.error = str(exc)
                tf_mat.update()
                return

            nom_val = (tf_nom.value or "").strip()
            if len(nom_val) < 2:
                tf_nom.error = "Veuillez saisir le nom complet (au moins 2 caractères)."
                tf_nom.update()
                return

            if not dd_filiere.value:
                err_text.value = "Veuillez sélectionner une filière."
                err_text.visible = True
                err_text.update()
                return

            try:
                if is_edit:
                    app.etudiant_ctrl.modifier_etudiant(
                        etudiant.id_etudiant,
                        mat_val,
                        nom_val,
                        dd_sexe.value or SEXES_AUTORISES[0],
                        int(dd_filiere.value),
                    )
                    msg = f"Étudiant « {nom_val} » (matricule {mat_val}) mis à jour."
                else:
                    app.etudiant_ctrl.ajouter_etudiant(
                        mat_val,
                        nom_val,
                        dd_sexe.value or SEXES_AUTORISES[0],
                        int(dd_filiere.value),
                    )
                    msg = f"Étudiant « {nom_val} » (matricule {mat_val}) enregistré."
            except ValueError as exc:
                if "matricule" in str(exc).lower():
                    tf_mat.error = str(exc)
                    tf_mat.update()
                else:
                    err_text.value = str(exc)
                    err_text.visible = True
                    err_text.update()
                return

            app.page.pop_dialog()
            show_snackbar(app.page, msg, "ok")
            refresh_table()

        body = ft.Column(
            tight=True,
            spacing=14,
            controls=[tf_mat, tf_nom, dd_sexe, dd_filiere, err_text],
        )
        form_dialog(
            app.page,
            title="Modifier l'étudiant" if is_edit else "Ajouter un étudiant",
            content=body,
            on_save=save,
            save_label="Mettre à jour" if is_edit else "Enregistrer",
        )

    def ask_delete(etudiant):
        def do_delete():
            try:
                app.etudiant_ctrl.supprimer_etudiant(etudiant.id_etudiant)
                show_snackbar(app.page, f"Étudiant « {etudiant.nom} » supprimé.", "ok")
                refresh_table()
            except ValueError as exc:
                show_snackbar(app.page, str(exc), "err")

        confirm_dialog(
            app.page,
            title="Supprimer l'étudiant ?",
            message=(
                f"Confirmez-vous la suppression de {etudiant.nom} (matricule {etudiant.matricule}) ?\n"
                "Toutes ses notes associées seront également supprimées."
            ),
            on_confirm=do_delete,
        )

    def refresh_table(update_ui: bool = True):
        fil_val = search_state["filiere_id"]
        id_fil = None if fil_val == "ALL" else int(fil_val)
        etudiants = app.etudiant_ctrl.lister_etudiants(
            recherche=search_state["query"],
            id_filiere=id_fil,
        )
        lbl_count.value = f"{len(etudiants)} étudiant(s)"

        rows = []
        for e in etudiants:
            is_iabd = e.code_filiere == "IABD"
            rows.append(
                [
                    ft.Container(
                        bgcolor=BEIGE,
                        border_radius=8,
                        padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                        content=ft.Text(
                            str(e.matricule),
                            size=12,
                            weight=ft.FontWeight.W_600,
                            color=BEIGE_DARK,
                        ),
                    ),
                    ft.Text(e.nom, size=13, weight=ft.FontWeight.W_500, color=TEXT_PRIMARY),
                    ft.Text(e.sexe, size=13, color=TEXT_SECONDARY),
                    badge(
                        e.code_filiere,
                        fg=SAGE if is_iabd else BEIGE_DARK,
                        bg=SAGE_SOFT if is_iabd else BEIGE,
                    ),
                    ft.Row(
                        spacing=2,
                        tight=True,
                        controls=[
                            icon_action(
                                ft.Icons.DESCRIPTION_OUTLINED,
                                "Voir le bulletin",
                                lambda _e, eid=e.id_etudiant: app.open_bulletin_for(eid),
                                color=TEXT_SECONDARY,
                            ),
                            icon_action(
                                ft.Icons.EDIT_OUTLINED,
                                "Modifier",
                                lambda _e, etu=e: open_student_form(etu),
                                color=SAGE,
                            ),
                            icon_action(
                                ft.Icons.DELETE_OUTLINE_ROUNDED,
                                "Supprimer",
                                lambda _e, etu=e: ask_delete(etu),
                                color=ERR_FG,
                            ),
                        ],
                    ),
                ]
            )

        table_holder.content = clean_table(
            columns=[
                ("Matricule", False),
                ("Nom complet", False),
                ("Sexe", False),
                ("Filière", False),
                ("Actions", False),
            ],
            rows=rows,
            empty_message="Aucun étudiant ne correspond à votre recherche.",
        )
        if update_ui:
            table_holder.update()
            lbl_count.update()

    def on_search_change(e):
        search_state["query"] = e.control.value or ""
        refresh_table()

    def on_filter_change(e):
        search_state["filiere_id"] = e.control.value or "ALL"
        refresh_table()

    search_field = text_field(
        label="Rechercher par nom ou matricule",
        hint_text="Ex. Diallo ou 14",
        prefix_icon=ft.Icons.SEARCH_ROUNDED,
        expand=True,
        on_change=on_search_change,
        dense=True,
    )
    filter_dd = dropdown_field(
        label="Filtrer par filière",
        options=[("ALL", "Toutes les filières")] + [(str(f.id_filiere), f.code) for f in filieres],
        value="ALL",
        width=210,
        on_select=on_filter_change,
        dense=True,
    )

    refresh_table(update_ui=False)

    return ft.Column(
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        spacing=20,
        controls=[
            page_header(
                "Étudiants",
                f"Gestion des inscriptions — Matricules entiers uniques de {MATRICULE_MIN} à {MATRICULE_MAX}",
                actions=[
                    primary_button(
                        "Ajouter un étudiant",
                        lambda _e: open_student_form(),
                        icon=ft.Icons.PERSON_ADD_ALT_1_ROUNDED,
                    ),
                ],
            ),
            surface_card(
                padding=20,
                content=ft.Column(
                    spacing=16,
                    controls=[
                        ft.Row(
                            spacing=14,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[search_field, filter_dd, lbl_count],
                        ),
                        table_holder,
                    ],
                ),
            ),
        ],
    )

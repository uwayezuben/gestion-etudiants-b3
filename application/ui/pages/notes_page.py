"""Page Notes — saisie par étudiant, saisie par UE, classement général et bulletins."""

from pathlib import Path
import flet as ft

from application.ui.components import (
    badge,
    clean_table,
    confirm_dialog,
    dropdown_field,
    form_dialog,
    icon_action,
    page_header,
    primary_button,
    secondary_button,
    segmented_tabs,
    show_snackbar,
    surface_card,
    text_field,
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


def _status_badge(status: str) -> ft.Container:
    if status in ("Validée", "Admis(e)"):
        return badge(status, fg=OK_FG, bg=OK_BG)
    if status in ("Non validée", "Ajourné(e)"):
        return badge(status, fg=ERR_FG, bg=ERR_BG)
    return badge(status, fg=WARN_FG, bg=WARN_BG)


def build_notes_page(app) -> ft.Control:
    """Construit la page Notes & Résultats (3 onglets épurés)."""
    etudiants = app.etudiant_ctrl.lister_etudiants()
    ues = app.ue_ctrl.lister_ues()
    filieres = app.filiere_ctrl.lister_filieres()

    state = app.notes_state
    if etudiants and (state["student_id"] is None or not any(e.id_etudiant == state["student_id"] for e in etudiants)):
        state["student_id"] = etudiants[0].id_etudiant
    if ues and (state["ue_id"] is None or not any(u.id_ue == state["ue_id"] for u in ues)):
        state["ue_id"] = ues[0].id_ue

    tab_holder = ft.Container()
    tabs_bar_holder = ft.Container()

    def open_note_dialog(id_etudiant: int, id_ue: int, titre: str, current_cc, current_exam):
        tf_cc = text_field(
            "Contrôle continu /20 (50 %)",
            value="" if current_cc is None else f"{current_cc:g}",
            hint_text="Ex. 14.5",
            keyboard_type=ft.KeyboardType.NUMBER,
        )
        tf_exam = text_field(
            "Examen final /20 (50 %)",
            value="" if current_exam is None else f"{current_exam:g}",
            hint_text="Ex. 16",
            keyboard_type=ft.KeyboardType.NUMBER,
        )
        err_lbl = ft.Text("", size=12, color=ERR_FG, visible=False)

        def save(_dlg):
            try:
                app.note_ctrl.enregistrer_note(
                    id_etudiant, id_ue, tf_cc.value or "", tf_exam.value or ""
                )
            except ValueError as exc:
                err_lbl.value = str(exc)
                err_lbl.visible = True
                err_lbl.update()
                return
            app.page.pop_dialog()
            show_snackbar(app.page, "Notes enregistrées et moyennes recalculées.", "ok")
            render_tab()

        form_dialog(
            app.page,
            title=titre,
            content=ft.Column(
                tight=True,
                spacing=14,
                controls=[
                    ft.Text(
                        "Barème sur 20 • Moyenne = 50 % CC + 50 % Examen • Validation ≥ 10/20",
                        size=12,
                        color=TEXT_MUTED,
                    ),
                    tf_cc,
                    tf_exam,
                    err_lbl,
                ],
            ),
            on_save=save,
        )

    def ask_delete_note(id_etudiant: int, id_ue: int, label: str):
        def do_delete():
            try:
                app.note_ctrl.supprimer_note(id_etudiant, id_ue)
                show_snackbar(app.page, f"Notes supprimées ({label}).", "ok")
                render_tab()
            except ValueError as exc:
                show_snackbar(app.page, str(exc), "err")

        confirm_dialog(
            app.page,
            title="Supprimer les notes ?",
            message=f"Voulez-vous effacer les notes enregistrées pour {label} ?",
            on_confirm=do_delete,
        )

    async def export_classement_csv(_e):
        fil_val = state["filter_filiere_id"]
        id_fil = None if fil_val == "ALL" else int(fil_val)
        suffix = "toutes" if id_fil is None else next(
            (f.code.lower() for f in filieres if f.id_filiere == id_fil), "filiere"
        )
        dest = await app.file_picker.save_file(
            dialog_title="Exporter le classement général (CSV)",
            file_name=f"classement_{suffix}.csv",
            allowed_extensions=["csv"],
        )
        if not dest:
            return
        if not dest.lower().endswith(".csv"):
            dest += ".csv"
        app.resultat_ctrl.exporter_classement_csv(dest, id_filiere=id_fil)
        show_snackbar(app.page, f"Classement exporté : {Path(dest).name}", "ok")

    async def export_bulletin_txt(_e):
        if not state["student_id"]:
            return
        b = app.resultat_ctrl.bulletin_etudiant(state["student_id"])
        dest = await app.file_picker.save_file(
            dialog_title="Exporter le bulletin individuel (.txt)",
            file_name=f"bulletin_{b['matricule']}.txt",
            allowed_extensions=["txt"],
        )
        if not dest:
            return
        if not dest.lower().endswith(".txt"):
            dest += ".txt"
        lignes = [
            "============================================================",
            "             RELEVÉ DE NOTES — BACHELOR 3",
            "============================================================",
            f"Matricule : {b['matricule']}",
            f"Nom       : {b['nom']}",
            f"Sexe      : {b['sexe']}",
            f"Filière   : {b['code_filiere']} — {b['libelle_filiere']}",
            "------------------------------------------------------------",
            f"{'Code':<6} {'Unité d\'enseignement':<24} {'Coeff':>5} {'CC':>6} {'Exam':>6} {'Moy':>6} {'Statut'}",
            "------------------------------------------------------------",
        ]
        for u in b["ues"]:
            lignes.append(
                f"{u['code_ue']:<6} {u['intitule_ue']:<24} {u['coefficient']:>5g} "
                f"{format_note(u['note_cc']):>6} {format_note(u['note_examen']):>6} "
                f"{format_note(u['moyenne']):>6} {u['statut']}"
            )
        lignes.extend(
            [
                "------------------------------------------------------------",
                f"Moyenne générale pondérée : {format_note(b['moyenne_generale'])} / 20",
                f"Mention                   : {b['mention']}",
                f"Décision                  : {b['decision']}",
                "============================================================",
            ]
        )
        Path(dest).write_text("\n".join(lignes), encoding="utf-8")
        show_snackbar(app.page, f"Bulletin exporté : {Path(dest).name}", "ok")

    def build_tab_etudiant() -> ft.Control:
        if not etudiants:
            return surface_card(
                ft.Text("Aucun étudiant enregistré pour le moment.", color=TEXT_SECONDARY)
            )
        b = app.resultat_ctrl.bulletin_etudiant(state["student_id"])

        def on_stu_change(e):
            state["student_id"] = int(e.control.value)
            render_tab()

        dd_etu = dropdown_field(
            "Étudiant sélectionné",
            options=[(str(e.id_etudiant), f"#{e.matricule} — {e.nom} ({e.code_filiere})") for e in etudiants],
            value=str(state["student_id"]),
            width=420,
            on_select=on_stu_change,
            dense=True,
        )

        rows = []
        for u in b["ues"]:
            rows.append(
                [
                    badge(u["code_ue"], fg=SAGE, bg=SAGE_SOFT),
                    ft.Text(u["intitule_ue"], size=13, weight=ft.FontWeight.W_500, color=TEXT_PRIMARY),
                    ft.Text(f"{u['coefficient']:g}", size=13, color=TEXT_SECONDARY),
                    ft.Text(format_note(u["note_cc"]), size=13, color=TEXT_PRIMARY),
                    ft.Text(format_note(u["note_examen"]), size=13, color=TEXT_PRIMARY),
                    ft.Text(
                        format_note(u["moyenne"]),
                        size=13,
                        weight=ft.FontWeight.W_600,
                        color=TEXT_PRIMARY,
                    ),
                    _status_badge(u["statut"]),
                    ft.Row(
                        spacing=2,
                        tight=True,
                        controls=[
                            icon_action(
                                ft.Icons.EDIT_OUTLINED,
                                "Saisir / Modifier",
                                lambda _e, item=u: open_note_dialog(
                                    b["id_etudiant"],
                                    item["id_ue"],
                                    f"{b['nom']} — {item['intitule_ue']}",
                                    item["note_cc"],
                                    item["note_examen"],
                                ),
                                color=SAGE,
                            ),
                            icon_action(
                                ft.Icons.DELETE_OUTLINE_ROUNDED,
                                "Effacer la note",
                                lambda _e, item=u: ask_delete_note(
                                    b["id_etudiant"],
                                    item["id_ue"],
                                    f"{b['nom']} / {item['code_ue']}",
                                ),
                                color=ERR_FG,
                            ),
                        ],
                    ),
                ]
            )

        return surface_card(
            padding=20,
            content=ft.Column(
                spacing=18,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            dd_etu,
                            ft.Row(
                                spacing=12,
                                controls=[
                                    ft.Container(
                                        bgcolor=SAGE_SOFT,
                                        border_radius=10,
                                        padding=ft.Padding.symmetric(horizontal=14, vertical=8),
                                        content=ft.Text(
                                            f"Moyenne : {format_note(b['moyenne_generale'])} / 20",
                                            size=13,
                                            weight=ft.FontWeight.W_600,
                                            color=OK_FG,
                                        ),
                                    ),
                                    _status_badge(b["decision"]),
                                    secondary_button(
                                        "Relevé .txt",
                                        export_bulletin_txt,
                                        icon=ft.Icons.DOWNLOAD_ROUNDED,
                                        height=38,
                                    ),
                                ],
                            ),
                        ],
                    ),
                    clean_table(
                        columns=[
                            ("Code", False),
                            ("Unité d'enseignement", False),
                            ("Coeff.", True),
                            ("CC /20", True),
                            ("Examen /20", True),
                            ("Moyenne UE", True),
                            ("Statut", False),
                            ("Actions", False),
                        ],
                        rows=rows,
                    ),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(
                                f"Filière : {b['code_filiere']} ({b['libelle_filiere']})  •  "
                                f"UE évaluées : {b['nb_ue_completes']}/{b['nb_ue_total']}",
                                size=12,
                                color=TEXT_MUTED,
                            ),
                            ft.Text(f"Mention : {b['mention']}", size=12, weight=ft.FontWeight.W_600, color=TEXT_SECONDARY),
                        ],
                    ),
                ],
            ),
        )

    def build_tab_ue() -> ft.Control:
        if not ues:
            return surface_card(ft.Text("Aucune UE enregistrée.", color=TEXT_SECONDARY))
        id_ue = state["ue_id"]
        id_fil = None if state["filter_filiere_id"] == "ALL" else int(state["filter_filiere_id"])
        lignes = app.note_ctrl.lister_notes_par_ue(id_ue, id_filiere=id_fil)
        st = app.resultat_ctrl.statistiques_par_ue(id_ue, id_filiere=id_fil)
        ue_obj = next((u for u in ues if u.id_ue == id_ue), ues[0])

        def on_ue_change(e):
            state["ue_id"] = int(e.control.value)
            render_tab()

        def on_fil_change(e):
            state["filter_filiere_id"] = e.control.value or "ALL"
            render_tab()

        rows = []
        for l in lignes:
            rows.append(
                [
                    ft.Text(str(l["matricule"]), size=13, color=TEXT_SECONDARY),
                    ft.Text(l["nom"], size=13, weight=ft.FontWeight.W_500, color=TEXT_PRIMARY),
                    badge(
                        l["code_filiere"],
                        fg=SAGE if l["code_filiere"] == "IABD" else BEIGE_DARK,
                        bg=SAGE_SOFT if l["code_filiere"] == "IABD" else BEIGE,
                    ),
                    ft.Text(format_note(l["note_cc"]), size=13, color=TEXT_PRIMARY),
                    ft.Text(format_note(l["note_examen"]), size=13, color=TEXT_PRIMARY),
                    ft.Text(format_note(l["moyenne"]), size=13, weight=ft.FontWeight.W_600, color=TEXT_PRIMARY),
                    _status_badge(l["statut"]),
                    icon_action(
                        ft.Icons.EDIT_OUTLINED,
                        "Saisir / Modifier",
                        lambda _e, item=l: open_note_dialog(
                            item["id_etudiant"],
                            id_ue,
                            f"{item['nom']} — {ue_obj.intitule}",
                            item["note_cc"],
                            item["note_examen"],
                        ),
                        color=SAGE,
                    ),
                ]
            )

        return surface_card(
            padding=20,
            content=ft.Column(
                spacing=18,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Row(
                                spacing=12,
                                controls=[
                                    dropdown_field(
                                        "Unité d'enseignement",
                                        options=[(str(u.id_ue), f"{u.code} — {u.intitule} (c.{u.coefficient:g})") for u in ues],
                                        value=str(id_ue),
                                        width=320,
                                        on_select=on_ue_change,
                                        dense=True,
                                    ),
                                    dropdown_field(
                                        "Filière",
                                        options=[("ALL", "Toutes")] + [(str(f.id_filiere), f.code) for f in filieres],
                                        value=state["filter_filiere_id"],
                                        width=150,
                                        on_select=on_fil_change,
                                        dense=True,
                                    ),
                                ],
                            ),
                            badge(
                                f"Moy. {format_note(st['moyenne_classe'])}  •  Min {format_note(st['note_min'])}  •  Max {format_note(st['note_max'])}  •  Réussite {st['taux_reussite']:.0f}%",
                                fg=BEIGE_DARK,
                                bg=BEIGE,
                            ),
                        ],
                    ),
                    clean_table(
                        columns=[
                            ("Matricule", False),
                            ("Étudiant", False),
                            ("Filière", False),
                            ("CC /20", True),
                            ("Examen /20", True),
                            ("Moyenne UE", True),
                            ("Statut", False),
                            ("Éditer", False),
                        ],
                        rows=rows,
                        empty_message="Aucun étudiant trouvé pour ce filtre.",
                    ),
                ],
            ),
        )

    def build_tab_classement() -> ft.Control:
        id_fil = None if state["filter_filiere_id"] == "ALL" else int(state["filter_filiere_id"])
        classement = app.resultat_ctrl.classement_general(id_filiere=id_fil)

        def on_fil_change(e):
            state["filter_filiere_id"] = e.control.value or "ALL"
            render_tab()

        rows = []
        for b in classement:
            rows.append(
                [
                    ft.Text(
                        f"#{b['rang']}" if b["rang"] is not None else "—",
                        size=13,
                        weight=ft.FontWeight.W_600,
                        color=TEXT_SECONDARY,
                    ),
                    ft.Text(str(b["matricule"]), size=13, color=TEXT_PRIMARY),
                    ft.Text(b["nom"], size=13, weight=ft.FontWeight.W_500, color=TEXT_PRIMARY),
                    badge(
                        b["code_filiere"],
                        fg=SAGE if b["code_filiere"] == "IABD" else BEIGE_DARK,
                        bg=SAGE_SOFT if b["code_filiere"] == "IABD" else BEIGE,
                    ),
                    ft.Text(f"{b['nb_ue_completes']}/{b['nb_ue_total']}", size=13, color=TEXT_SECONDARY),
                    ft.Text(
                        f"{format_note(b['moyenne_generale'])} / 20" if b["moyenne_generale"] is not None else "—",
                        size=13,
                        weight=ft.FontWeight.W_600,
                        color=TEXT_PRIMARY,
                    ),
                    ft.Text(b["mention"], size=12, color=TEXT_SECONDARY),
                    _status_badge(b["decision"]),
                    icon_action(
                        ft.Icons.DESCRIPTION_OUTLINED,
                        "Ouvrir le bulletin",
                        lambda _e, eid=b["id_etudiant"]: app.open_bulletin_for(eid),
                        color=SAGE,
                    ),
                ]
            )

        return surface_card(
            padding=20,
            content=ft.Column(
                spacing=18,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            dropdown_field(
                                "Filtrer par filière",
                                options=[("ALL", "Toutes les filières")] + [(str(f.id_filiere), f.code) for f in filieres],
                                value=state["filter_filiere_id"],
                                width=220,
                                on_select=on_fil_change,
                                dense=True,
                            ),
                            primary_button(
                                "Exporter CSV (Excel)",
                                export_classement_csv,
                                icon=ft.Icons.DOWNLOAD_ROUNDED,
                                height=38,
                            ),
                        ],
                    ),
                    clean_table(
                        columns=[
                            ("Rang", False),
                            ("Matricule", True),
                            ("Étudiant", False),
                            ("Filière", False),
                            ("UE éval.", False),
                            ("Moyenne", True),
                            ("Mention", False),
                            ("Décision", False),
                            ("Bulletin", False),
                        ],
                        rows=rows,
                        empty_message="Aucun résultat disponible.",
                    ),
                ],
            ),
        )

    def switch_tab(key: str):
        state["tab"] = key
        render_tab()

    def render_tab(update_ui: bool = True):
        tabs_bar_holder.content = segmented_tabs(
            [
                ("etudiant", "Par étudiant & Bulletin"),
                ("ue", "Par UE"),
                ("classement", "Classement général"),
            ],
            active_key=state["tab"],
            on_select=switch_tab,
        )
        if state["tab"] == "ue":
            tab_holder.content = build_tab_ue()
        elif state["tab"] == "classement":
            tab_holder.content = build_tab_classement()
        else:
            tab_holder.content = build_tab_etudiant()
        if update_ui:
            tabs_bar_holder.update()
            tab_holder.update()

    render_tab(update_ui=False)

    return ft.Column(
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        spacing=20,
        controls=[
            page_header(
                "Notes & Résultats",
                "Évaluations sur 20 (50 % Contrôle continu + 50 % Examen final) — Moyennes automatiques",
            ),
            tabs_bar_holder,
            tab_holder,
        ],
    )

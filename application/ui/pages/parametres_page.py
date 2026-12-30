"""Page Paramètres — sauvegardes SQLite, restauration et rappel des règles métier."""

from datetime import datetime
from pathlib import Path
import flet as ft

from application.config import (
    APP_NAME,
    APP_VERSION,
    MATRICULE_MAX,
    MATRICULE_MIN,
    NOTE_MAX,
    NOTE_MIN,
    POIDS_CC,
    POIDS_EXAMEN,
    SEUIL_VALIDATION,
)
from application.ui.components import (
    badge,
    clean_table,
    confirm_dialog,
    page_header,
    primary_button,
    secondary_button,
    show_snackbar,
    soft_danger_button,
    surface_card,
)
from application.ui.theme import (
    BEIGE,
    BEIGE_DARK,
    SAGE,
    SAGE_SOFT,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)


def build_parametres_page(app) -> ft.Control:
    """Construit la page Paramètres (sauvegarde/restauration SQLite + règles)."""
    history_holder = ft.Container()

    def refresh_history(update_ui: bool = True):
        backups = app.backup_ctrl.lister_sauvegardes()
        rows = []
        for p in backups:
            st = p.stat()
            dt = datetime.fromtimestamp(st.st_mtime).strftime("%d/%m/%Y %H:%M:%S")
            size_kb = f"{st.st_size / 1024:.1f} Ko"
            rows.append(
                [
                    ft.Text(p.name, size=13, weight=ft.FontWeight.W_500, color=TEXT_PRIMARY),
                    ft.Text(dt, size=12, color=TEXT_SECONDARY),
                    badge(size_kb, fg=BEIGE_DARK, bg=BEIGE),
                ]
            )
        history_holder.content = clean_table(
            columns=[("Fichier de sauvegarde", False), ("Date", False), ("Taille", False)],
            rows=rows,
            empty_message="Aucune sauvegarde locale créée pour le moment.",
        )
        if update_ui:
            history_holder.update()

    def quick_backup(_e):
        try:
            dest = app.backup_ctrl.creer_sauvegarde()
            show_snackbar(app.page, f"Sauvegarde créée : {dest.name}", "ok")
            refresh_history(update_ui=True)
        except Exception as exc:
            show_snackbar(app.page, str(exc), "err")

    async def backup_as(_e):
        horo = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest = await app.file_picker.save_file(
            dialog_title="Enregistrer une copie de la base SQLite",
            file_name=f"sauvegarde_etudiants_{horo}.db",
            allowed_extensions=["db"],
        )
        if not dest:
            return
        if not dest.lower().endswith(".db"):
            dest += ".db"
        try:
            app.backup_ctrl.creer_sauvegarde(dest)
            show_snackbar(app.page, f"Sauvegarde enregistrée : {Path(dest).name}", "ok")
            refresh_history(update_ui=True)
        except Exception as exc:
            show_snackbar(app.page, str(exc), "err")

    async def restore_backup(_e):
        files = await app.file_picker.pick_files(
            dialog_title="Choisir un fichier de sauvegarde (.db)",
            allowed_extensions=["db"],
            allow_multiple=False,
        )
        if not files:
            return
        src = files[0].path
        if not src:
            show_snackbar(app.page, "Chemin de fichier inaccessible.", "err")
            return

        def do_restore():
            try:
                app.backup_ctrl.restaurer_sauvegarde(src)
                show_snackbar(app.page, "Base de données restaurée avec succès.", "ok")
                app.refresh_page()
            except Exception as exc:
                show_snackbar(app.page, str(exc), "err")

        confirm_dialog(
            app.page,
            title="Confirmer la restauration ?",
            message=(
                f"La base active sera remplacée par :\n{Path(src).name}\n\n"
                "Une copie de sécurité (.before_restore) sera créée automatiquement."
            ),
            on_confirm=do_restore,
            confirm_label="Restaurer",
        )

    def rule_row(title: str, value: str) -> ft.Row:
        return ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Text(title, size=13, color=TEXT_SECONDARY),
                badge(value, fg=SAGE, bg=SAGE_SOFT),
            ],
        )

    refresh_history(update_ui=False)

    return ft.Column(
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        spacing=20,
        controls=[
            page_header(
                "Paramètres",
                "Sauvegarde sécurisée de la base SQLite et récapitulatif des règles de gestion",
            ),
            surface_card(
                padding=22,
                content=ft.Column(
                    spacing=16,
                    controls=[
                        ft.Text(
                            "Sauvegarde et restauration des données",
                            size=16,
                            weight=ft.FontWeight.W_600,
                            color=TEXT_PRIMARY,
                        ),
                        ft.Text(
                            f"Base active : {app.db.db_path}",
                            size=12,
                            color=TEXT_MUTED,
                        ),
                        ft.Row(
                            spacing=12,
                            controls=[
                                primary_button(
                                    "Sauvegarde rapide",
                                    quick_backup,
                                    icon=ft.Icons.BACKUP_OUTLINED,
                                ),
                                secondary_button(
                                    "Sauvegarder sous…",
                                    backup_as,
                                    icon=ft.Icons.SAVE_ALT_ROUNDED,
                                ),
                                soft_danger_button(
                                    "Restaurer un fichier…",
                                    restore_backup,
                                    icon=ft.Icons.RESTORE_ROUNDED,
                                ),
                            ],
                        ),
                        ft.Divider(height=1, color="#EAE7DF"),
                        ft.Text(
                            "Historique des sauvegardes locales",
                            size=14,
                            weight=ft.FontWeight.W_600,
                            color=TEXT_PRIMARY,
                        ),
                        history_holder,
                    ],
                ),
            ),
            surface_card(
                padding=22,
                content=ft.Column(
                    spacing=12,
                    controls=[
                        ft.Text(
                            "Règles de gestion actives",
                            size=16,
                            weight=ft.FontWeight.W_600,
                            color=TEXT_PRIMARY,
                        ),
                        rule_row("Plage des matricules", f"{MATRICULE_MIN} à {MATRICULE_MAX} (entier unique)"),
                        rule_row("Barème des notes", f"{NOTE_MIN:g} à {NOTE_MAX:g}"),
                        rule_row("Pondération par UE", f"{POIDS_CC*100:.0f} % CC / {POIDS_EXAMEN*100:.0f} % Examen"),
                        rule_row("Seuil de validation", f"≥ {SEUIL_VALIDATION:g} / 20"),
                        rule_row("Application", f"{APP_NAME} v{APP_VERSION} (Flet Desktop)"),
                    ],
                ),
            ),
        ],
    )

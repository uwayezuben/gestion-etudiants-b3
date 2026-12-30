"""Vue Tableau de bord — indicateurs clés et synthèses visuelles."""

import tkinter as tk
from tkinter import ttk

from application.views.theme import (
    BORDER_COLOR,
    CARD_BG,
    DANGER,
    FONT_BODY,
    FONT_BODY_BOLD,
    FONT_KPI,
    FONT_SECTION,
    FONT_SMALL,
    PAGE_BG,
    PRIMARY,
    SUCCESS,
    TEXT_MUTED,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    WARNING,
    create_card,
    format_note,
    make_page_header,
)


class DashboardView(tk.Frame):
    """Affiche les indicateurs généraux de la promotion (effectifs, moyennes, UE)."""

    def __init__(self, parent: tk.Widget, app) -> None:
        super().__init__(parent, bg=PAGE_BG)
        self.app = app
        self._build_ui()

    def _build_ui(self) -> None:
        header = make_page_header(
            self,
            "Tableau de bord",
            "Vue synthétique de la promotion Bachelor 3 (Filières IABD & GL — Barème /20, 50% CC / 50% Examen)",
        )
        header.pack(fill="x", padx=20, pady=(18, 12))

        # Barre d'actions rapides
        actions = tk.Frame(header, bg=PAGE_BG)
        actions.pack(anchor="e", pady=(6, 0))
        ttk.Button(
            actions,
            text="+ Nouvel étudiant",
            style="Primary.TButton",
            command=lambda: self.app.show_view("etudiants"),
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            actions,
            text="Saisir des notes",
            style="Success.TButton",
            command=lambda: self.app.show_view("notes"),
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            actions,
            text="Sauvegarder la BD",
            style="Secondary.TButton",
            command=self.app.quick_backup,
        ).pack(side="left")

        # Ligne des 4 cartes KPI
        kpi_row = tk.Frame(self, bg=PAGE_BG)
        kpi_row.pack(fill="x", padx=20, pady=(0, 12))
        for i in range(4):
            kpi_row.columnconfigure(i, weight=1, uniform="kpi")

        self.kpi_labels: dict[str, tuple[tk.Label, tk.Label]] = {}
        kpi_defs = [
            ("etudiants", "Étudiants inscrits", "0", "Total IABD & GL", PRIMARY),
            ("moyenne", "Moyenne générale", "—", "Promotion évaluée", SUCCESS),
            ("reussite", "Taux de réussite", "0,0 %", "Seuil ≥ 10/20", WARNING),
            ("ues", "UE & Filières", "4 UE", "2 filières actives", "#6D28D9"),
        ]
        for col, (key, title, val, sub, color) in enumerate(kpi_defs):
            card = create_card(kpi_row, padding=14)
            card.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 6, 0 if col == 3 else 6))
            accent = tk.Frame(card.inner, bg=color, height=3)
            accent.pack(fill="x", pady=(0, 8))
            tk.Label(card.inner, text=title, font=FONT_BODY_BOLD, bg=CARD_BG, fg=TEXT_SECONDARY).pack(anchor="w")
            lbl_val = tk.Label(card.inner, text=val, font=FONT_KPI, bg=CARD_BG, fg=color)
            lbl_val.pack(anchor="w", pady=(2, 0))
            lbl_sub = tk.Label(card.inner, text=sub, font=FONT_SMALL, bg=CARD_BG, fg=TEXT_MUTED)
            lbl_sub.pack(anchor="w")
            self.kpi_labels[key] = (lbl_val, lbl_sub)

        # Zone centrale (graphiques Canvas + Top étudiants)
        mid = tk.Frame(self, bg=PAGE_BG)
        mid.pack(fill="both", expand=True, padx=20, pady=(0, 12))
        mid.columnconfigure(0, weight=3)
        mid.columnconfigure(1, weight=2)
        mid.rowconfigure(0, weight=1)

        # Graphique moyennes par UE
        card_ue = create_card(mid, padding=12)
        card_ue.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 8))
        tk.Label(
            card_ue.inner,
            text="Moyennes et validation par UE (/20)",
            font=FONT_SECTION,
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
        ).pack(anchor="w", pady=(0, 4))
        self.canvas_ue = tk.Canvas(card_ue.inner, bg=CARD_BG, height=175, highlightthickness=0)
        self.canvas_ue.pack(fill="both", expand=True)

        # Répartition par filière & sexe
        card_rep = create_card(mid, padding=12)
        card_rep.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=(0, 8))
        tk.Label(
            card_rep.inner,
            text="Répartition par filière et par sexe",
            font=FONT_SECTION,
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
        ).pack(anchor="w", pady=(0, 4))
        self.canvas_rep = tk.Canvas(card_rep.inner, bg=CARD_BG, height=175, highlightthickness=0)
        self.canvas_rep.pack(fill="both", expand=True)

        # Ligne inférieure : Meilleurs étudiants
        card_top = create_card(self, padding=12)
        card_top.pack(fill="x", padx=20, pady=(0, 14))
        tk.Label(
            card_top.inner,
            text="Meilleurs résultats actuels (Top 5)",
            font=FONT_SECTION,
            bg=CARD_BG,
            fg=TEXT_PRIMARY,
        ).pack(anchor="w", pady=(0, 6))

        cols = ("rang", "matricule", "nom", "filiere", "moyenne", "mention", "decision")
        self.tree_top = ttk.Treeview(card_top.inner, columns=cols, show="headings", height=5)
        headings = {
            "rang": ("Rang", 60),
            "matricule": ("Matricule", 95),
            "nom": ("Nom de l'étudiant", 220),
            "filiere": ("Filière", 90),
            "moyenne": ("Moyenne /20", 110),
            "mention": ("Mention", 120),
            "decision": ("Décision", 110),
        }
        for col_id, (label, width) in headings.items():
            self.tree_top.heading(col_id, text=label)
            self.tree_top.column(col_id, width=width, anchor="w" if col_id == "nom" else "center")
        self.tree_top.pack(fill="x")

        self.canvas_ue.bind("<Configure>", lambda _e: self._draw_charts())
        self.canvas_rep.bind("<Configure>", lambda _e: self._draw_charts())
        self._last_stats: dict | None = None

    def refresh(self) -> None:
        stats = self.app.resultat_ctrl.statistiques_globales()
        self._last_stats = stats

        nb_etu = stats["nb_etudiants"]
        self.kpi_labels["etudiants"][0].config(text=str(nb_etu))
        rep_txt = " | ".join(f"{f['code']}: {f['effectif']}" for f in stats["repartition_filieres"])
        self.kpi_labels["etudiants"][1].config(text=rep_txt or "Aucune filière")

        moy = stats["moyenne_generale"]
        self.kpi_labels["moyenne"][0].config(text=f"{format_note(moy)} /20" if moy is not None else "—")
        self.kpi_labels["moyenne"][1].config(text=f"{stats['nb_complets']} dossier(s) complet(s)")

        self.kpi_labels["reussite"][0].config(text=f"{stats['taux_reussite']:.1f} %".replace(".", ","))
        self.kpi_labels["reussite"][1].config(
            text=f"{stats['nb_admis']} admis sur {stats['nb_complets']} évalué(s)"
        )

        self.kpi_labels["ues"][0].config(text=f"{stats['nb_ues']} UE")
        self.kpi_labels["ues"][1].config(text=f"{stats['nb_filieres']} filière(s) active(s)")

        for item in self.tree_top.get_children():
            self.tree_top.delete(item)
        for b in stats["top_etudiants"]:
            self.tree_top.insert(
                "",
                "end",
                values=(
                    b["rang"],
                    b["matricule"],
                    b["nom"],
                    b["code_filiere"],
                    format_note(b["moyenne_generale"]),
                    b["mention"],
                    b["decision"],
                ),
            )

        self._draw_charts()

    def _draw_charts(self) -> None:
        if not self._last_stats:
            return
        self._draw_ue_chart(self._last_stats["stats_ues"])
        self._draw_rep_chart(
            self._last_stats["repartition_filieres"],
            self._last_stats["repartition_sexe"],
        )

    def _draw_ue_chart(self, stats_ues: list[dict]) -> None:
        c = self.canvas_ue
        c.delete("all")
        w = max(c.winfo_width(), 320)
        h = max(c.winfo_height(), 200)
        pad_left, pad_right, pad_top, pad_bottom = 42, 20, 24, 48
        plot_w = w - pad_left - pad_right
        plot_h = h - pad_top - pad_bottom

        # Lignes horizontales 0, 5, 10, 15, 20
        for val in (0, 5, 10, 15, 20):
            y = pad_top + plot_h * (1 - val / 20)
            color = DANGER if val == 10 else "#E2E8F0"
            dash = (4, 3) if val == 10 else ()
            c.create_line(pad_left, y, w - pad_right, y, fill=color, dash=dash)
            c.create_text(pad_left - 8, y, text=str(val), anchor="e", fill=TEXT_MUTED, font=FONT_SMALL)

        if not stats_ues:
            c.create_text(w / 2, h / 2, text="Aucune UE enregistrée", fill=TEXT_MUTED, font=FONT_BODY)
            return

        n = len(stats_ues)
        slot = plot_w / n
        bar_w = min(56, slot * 0.52)

        for idx, ue in enumerate(stats_ues):
            cx = pad_left + slot * idx + slot / 2
            moy = ue["moyenne_classe"] or 0.0
            bar_h = plot_h * (moy / 20)
            x0, x1 = cx - bar_w / 2, cx + bar_w / 2
            y1 = pad_top + plot_h
            y0 = y1 - bar_h
            bar_color = SUCCESS if (ue["moyenne_classe"] is not None and moy >= 10) else (
                DANGER if ue["moyenne_classe"] is not None else "#CBD5E1"
            )
            c.create_rectangle(x0, y0, x1, y1, fill=bar_color, outline="")
            label_val = format_note(ue["moyenne_classe"]) if ue["moyenne_classe"] is not None else "—"
            c.create_text(cx, y0 - 10, text=label_val, fill=TEXT_PRIMARY, font=FONT_BODY_BOLD)
            c.create_text(cx, y1 + 14, text=f"{ue['code']} (c.{ue['coefficient']:g})", fill=TEXT_PRIMARY, font=FONT_BODY_BOLD)
            c.create_text(
                cx,
                y1 + 29,
                text=f"Réussite: {ue['taux_reussite']:.0f}%",
                fill=TEXT_MUTED,
                font=FONT_SMALL,
            )

    def _draw_rep_chart(self, filieres: list[dict], sexe_map: dict[str, int]) -> None:
        c = self.canvas_rep
        c.delete("all")
        w = max(c.winfo_width(), 240)
        pad_x = 12
        y = 18

        c.create_text(pad_x, y, text="Effectif par filière", anchor="w", fill=TEXT_SECONDARY, font=FONT_BODY_BOLD)
        y += 20
        total_f = max(sum(f["effectif"] for f in filieres), 1)
        colors = [PRIMARY, "#0EA5E9", "#6366F1", "#14B8A6"]
        bar_max_w = max(w - 130, 80)
        for i, f in enumerate(filieres):
            eff = f["effectif"]
            ratio = eff / total_f
            c.create_text(pad_x, y + 9, text=f["code"], anchor="w", fill=TEXT_PRIMARY, font=FONT_BODY_BOLD)
            c.create_rectangle(70, y, 70 + bar_max_w, y + 18, fill="#EEF2F8", outline=BORDER_COLOR)
            if eff > 0:
                c.create_rectangle(70, y, 70 + bar_max_w * ratio, y + 18, fill=colors[i % len(colors)], outline="")
            c.create_text(
                70 + bar_max_w + 8,
                y + 9,
                text=f"{eff} ({ratio*100:.0f}%)",
                anchor="w",
                fill=TEXT_PRIMARY,
                font=FONT_SMALL,
            )
            y += 28

        y += 16
        c.create_text(pad_x, y, text="Effectif par sexe", anchor="w", fill=TEXT_SECONDARY, font=FONT_BODY_BOLD)
        y += 20
        total_s = max(sum(sexe_map.values()), 1)
        for label, color in (("Masculin", "#2563EB"), ("Féminin", "#EC4899")):
            eff = sexe_map.get(label, 0)
            ratio = eff / total_s
            c.create_text(pad_x, y + 9, text=label, anchor="w", fill=TEXT_PRIMARY, font=FONT_BODY_BOLD)
            c.create_rectangle(70, y, 70 + bar_max_w, y + 18, fill="#EEF2F8", outline=BORDER_COLOR)
            if eff > 0:
                c.create_rectangle(70, y, 70 + bar_max_w * ratio, y + 18, fill=color, outline="")
            c.create_text(
                70 + bar_max_w + 8,
                y + 9,
                text=f"{eff} ({ratio*100:.0f}%)",
                anchor="w",
                fill=TEXT_PRIMARY,
                font=FONT_SMALL,
            )
            y += 28

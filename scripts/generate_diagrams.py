"""Génère les diagrammes UML, Merise (MCD/MLD), maquettes et schéma méthodologique en PNG haute résolution."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

ROOT = Path(__file__).resolve().parent.parent
DIAG = ROOT / "diagrammes"

# Palette académique sobre et cohérente avec l'application
NAVY = "#1B2A4A"
BLUE = "#2563EB"
LIGHT_BLUE = "#DBEAFE"
TEAL = "#0F766E"
LIGHT_TEAL = "#CCFBF1"
SLATE = "#475569"
LIGHT_BG = "#F8FAFC"
BORDER = "#94A3B8"
AMBER = "#B45309"
LIGHT_AMBER = "#FEF3C7"
ROSE = "#BE123C"
LIGHT_ROSE = "#FFE4E6"


def save_fig(fig: plt.Figure, rel_path: str) -> Path:
    out = DIAG / rel_path
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("OK:", out)
    return out


def draw_actor(ax, x, y, label):
    # Stick figure UML
    head = Ellipse((x, y + 0.55), 0.36, 0.36, facecolor="#EFF6FF", edgecolor=NAVY, lw=1.8)
    ax.add_patch(head)
    ax.plot([x, x], [y + 0.37, y - 0.15], color=NAVY, lw=1.8)
    ax.plot([x - 0.28, x + 0.28], [y + 0.18, y + 0.18], color=NAVY, lw=1.8)
    ax.plot([x, x - 0.22], [y - 0.15, y - 0.55], color=NAVY, lw=1.8)
    ax.plot([x, x + 0.22], [y - 0.15, y - 0.55], color=NAVY, lw=1.8)
    ax.text(x, y - 0.85, label, ha="center", va="top", fontsize=9, fontweight="bold", color=NAVY)


def draw_use_case(ax, x, y, w, h, text, fc="#EFF6FF", ec=BLUE):
    el = Ellipse((x, y), w, h, facecolor=fc, edgecolor=ec, lw=1.5)
    ax.add_patch(el)
    ax.text(x, y, text, ha="center", va="center", fontsize=8.3, color=NAVY, fontweight="medium")


def draw_box(ax, x, y, w, h, header, lines, hc=NAVY, fc="white", ec=NAVY, header_h=0.45, fs=7.8):
    rect = Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, lw=1.4, zorder=2)
    ax.add_patch(rect)
    hrect = Rectangle((x, y + h - header_h), w, header_h, facecolor=hc, edgecolor=ec, lw=1.4, zorder=3)
    ax.add_patch(hrect)
    ax.text(x + w / 2, y + h - header_h / 2, header, ha="center", va="center",
            color="white", fontsize=8.7, fontweight="bold", zorder=4)
    if lines:
        step = (h - header_h - 0.16) / max(len(lines), 1)
        for i, line in enumerate(lines):
            ly = y + h - header_h - 0.14 - i * step - step * 0.35
            ax.text(x + 0.12, ly, line, ha="left", va="center", color="#0F172A", fontsize=fs, zorder=4)


def arrow(ax, p1, p2, label="", style="-|>", ls="-", color=SLATE, lw=1.3, label_offset=(0, 0.12)):
    arr = FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=12, linestyle=ls, color=color, lw=lw, zorder=1)
    ax.add_patch(arr)
    if label:
        mx = (p1[0] + p2[0]) / 2 + label_offset[0]
        my = (p1[1] + p2[1]) / 2 + label_offset[1]
        ax.text(mx, my, label, ha="center", va="center", fontsize=7.6, color=color,
                bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.9))


def gen_use_case():
    fig, ax = plt.subplots(figsize=(11.5, 7.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 8.2)
    ax.axis("off")

    ax.text(6, 7.85, "Diagramme de cas d'utilisation UML — GestÉtudiants B3",
            ha="center", va="center", fontsize=12.5, fontweight="bold", color=NAVY)

    # System boundary
    boundary = FancyBboxPatch((2.3, 0.4), 9.2, 7.0, boxstyle="round,pad=0.1",
                              facecolor="#F8FAFC", edgecolor=NAVY, lw=1.8)
    ax.add_patch(boundary)
    ax.text(6.9, 7.12, "Système : GestÉtudiants B3 (HTML/CSS/JS + Python/SQLite)",
            ha="center", va="center", fontsize=9.5, fontweight="bold", color=NAVY)

    draw_actor(ax, 1.05, 4.1, "Gestionnaire\nscolarité /\nAdministrateur")

    ucs = [
        (4.55, 6.25, 3.0, 0.72, "Consulter le tableau de bord"),
        (4.55, 5.25, 3.0, 0.72, "Gérer les étudiants\n(Ajouter / Modifier / Supprimer)"),
        (4.55, 4.20, 3.0, 0.72, "Rechercher / Filtrer\nles étudiants"),
        (4.55, 3.15, 3.0, 0.72, "Gérer les filières\n(IABD, GL)"),
        (4.55, 2.15, 3.0, 0.72, "Gérer les UE et coefficients\n(GP, Maths, Réseaux, Prog)"),
        (4.55, 1.10, 3.0, 0.72, "Sauvegarder / Restaurer\nla base SQLite"),
        (8.85, 5.25, 3.2, 0.78, "Valider les données\n(matricule, champs, doublon)"),
        (8.85, 3.85, 3.2, 0.78, "Gérer les notes\n(CC 50% + Examen 50% /20)"),
        (8.85, 2.45, 3.2, 0.78, "Calculer les moyennes\net décisions automatiquement"),
        (8.85, 1.15, 3.2, 0.78, "Consulter & exporter\nles résultats / bulletins"),
    ]
    for cx, cy, cw, ch, txt in ucs:
        fc = LIGHT_TEAL if "Calculer" in txt or "Valider" in txt else "#EFF6FF"
        ec = TEAL if fc == LIGHT_TEAL else BLUE
        draw_use_case(ax, cx, cy, cw, ch, txt, fc=fc, ec=ec)

    # Actor associations
    for cy in (6.25, 5.25, 4.20, 3.15, 2.15, 1.10):
        ax.plot([1.42, 3.05], [4.1, cy], color=NAVY, lw=1.25)
    # Direct links to right column UCs
    ax.plot([1.42, 7.25], [4.1, 3.85], color=NAVY, lw=1.0, ls=":")
    ax.plot([1.42, 7.25], [4.1, 1.15], color=NAVY, lw=1.0, ls=":")

    # <<include>> / <<extend>>
    arrow(ax, (6.05, 5.25), (7.25, 5.25), "«include»", ls="--", color=TEAL, label_offset=(0, 0.22))
    arrow(ax, (8.85, 4.24), (8.85, 4.86), "«include»", ls="--", color=TEAL, label_offset=(0.68, 0))
    arrow(ax, (8.85, 3.46), (8.85, 2.84), "«include»", ls="--", color=TEAL, label_offset=(0.68, 0))
    arrow(ax, (8.85, 1.54), (8.85, 2.06), "«include»", ls="--", color=TEAL, label_offset=(0.68, 0))
    arrow(ax, (4.55, 4.56), (4.55, 4.89), "«extend»", ls="--", color=AMBER, label_offset=(0.65, 0))

    save_fig(fig, "cas_utilisation/use_case_global.png")


def gen_mcd():
    fig, ax = plt.subplots(figsize=(11.5, 5.8))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.4)
    ax.axis("off")

    ax.text(6, 6.0, "Modèle Conceptuel de Données (MCD — Méthode Merise)",
            ha="center", va="center", fontsize=12.5, fontweight="bold", color=NAVY)
    ax.text(6, 5.62, "Complément hors support de cours • 4 entités métier alignées sur les règles validées",
            ha="center", va="center", fontsize=8.5, color=SLATE, style="italic")

    # Entities
    draw_box(ax, 0.35, 2.1, 2.3, 2.0, "FILIÈRE", [
        "id_filiere  (PK)",
        "code  (IABD / GL)",
        "libelle",
        "description",
    ], hc=NAVY)

    draw_box(ax, 4.55, 1.9, 2.5, 2.4, "ÉTUDIANT", [
        "id_etudiant  (PK)",
        "matricule  (UNIQUE, 1..100)",
        "nom",
        "sexe  (Masculin/Féminin)",
        "date_creation",
    ], hc=BLUE)

    draw_box(ax, 9.25, 2.1, 2.4, 2.0, "UE", [
        "id_ue  (PK)",
        "code  (GP/MATH/RES/PROG)",
        "intitule",
        "coefficient  (>0)",
        "description",
    ], hc=TEAL)

    # Association APPARTENIR (FILIERE - ETUDIANT)
    el1 = Ellipse((3.6, 3.1), 1.32, 0.72, facecolor=LIGHT_AMBER, edgecolor=AMBER, lw=1.5, zorder=3)
    ax.add_patch(el1)
    ax.text(3.6, 3.1, "APPARTENIR", ha="center", va="center", fontsize=7.6, fontweight="bold", color=NAVY, zorder=4)
    ax.plot([2.65, 2.94], [3.1, 3.1], color=NAVY, lw=1.5)
    ax.plot([4.26, 4.55], [3.1, 3.1], color=NAVY, lw=1.5)
    ax.text(2.79, 3.36, "0,n", fontsize=8.0, fontweight="bold", color=AMBER, ha="center")
    ax.text(4.41, 3.36, "1,1", fontsize=8.0, fontweight="bold", color=AMBER, ha="center")

    # Association EVALUER / NOTE (ETUDIANT - UE)
    el2 = FancyBboxPatch((7.45, 2.15), 1.38, 1.85, boxstyle="round,pad=0.06,rounding_size=0.35",
                         facecolor=LIGHT_TEAL, edgecolor=TEAL, lw=1.5, zorder=3)
    ax.add_patch(el2)
    ax.text(8.14, 3.68, "ÉVALUER", ha="center", va="center", fontsize=8.0, fontweight="bold", color=NAVY, zorder=4)
    ax.plot([7.48, 8.80], [3.44, 3.44], color=TEAL, lw=1.0, zorder=4)
    for i, attr in enumerate(["(entité NOTE)", "note_cc /20", "note_examen /20", "date_modif."]):
        ax.text(8.14, 3.20 - i * 0.28, attr, ha="center", va="center", fontsize=7.0, color=NAVY, zorder=4)

    ax.plot([7.05, 7.39], [3.1, 3.1], color=NAVY, lw=1.5)
    ax.plot([8.89, 9.25], [3.1, 3.1], color=NAVY, lw=1.5)
    ax.text(7.22, 3.36, "0,n", fontsize=8.0, fontweight="bold", color=TEAL, ha="center")
    ax.text(9.07, 3.36, "0,n", fontsize=8.0, fontweight="bold", color=TEAL, ha="center")

    # Legend note
    note = FancyBboxPatch((0.5, 0.45), 11.0, 0.95, boxstyle="round,pad=0.08",
                          facecolor="#F1F5F9", edgecolor=BORDER, lw=1.0)
    ax.add_patch(note)
    ax.text(6.0, 0.92,
            "Règles clés :  • Un étudiant appartient à une seule filière (1,1).  • Une filière regroupe 0 à N étudiants (0,n).\n"
            "• Un étudiant peut être évalué dans 0 à N UE (0,n), avec au plus une fiche NOTE (CC 50% + Examen 50%) par couple (Étudiant, UE).",
            ha="center", va="center", fontsize=8.3, color=NAVY)

    save_fig(fig, "mcd/mcd_merise.png")


def gen_mld():
    fig, ax = plt.subplots(figsize=(11.8, 5.8))
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    ax.text(6.1, 5.85, "Modèle Logique de Données (MLD) et Schéma Relationnel SQLite",
            ha="center", va="center", fontsize=12.5, fontweight="bold", color=NAVY)

    draw_box(ax, 0.4, 2.0, 2.55, 2.5, "filieres", [
        "PK  id_filiere : INTEGER",
        "UQ  code : TEXT NOT NULL",
        "    libelle : TEXT NOT NULL",
        "    description : TEXT",
    ], hc=NAVY)

    draw_box(ax, 3.55, 1.75, 2.95, 2.95, "etudiants", [
        "PK  id_etudiant : INTEGER",
        "UQ  matricule : INTEGER [1..100]",
        "    nom : TEXT NOT NULL",
        "    sexe : TEXT ('Masculin'/'Féminin')",
        "FK  id_filiere : INTEGER",
        "    date_creation : TEXT",
    ], hc=BLUE)

    draw_box(ax, 7.1, 1.75, 2.7, 2.95, "notes", [
        "PK  id_note : INTEGER",
        "FK  id_etudiant : INTEGER",
        "FK  id_ue : INTEGER",
        "    note_cc : REAL [0..20]",
        "    note_examen : REAL [0..20]",
        "    date_modification : TEXT",
        "UQ  (id_etudiant, id_ue)",
    ], hc=AMBER)

    draw_box(ax, 10.2, 2.0, 1.85, 2.5, "ues", [
        "PK  id_ue : INTEGER",
        "UQ  code : TEXT",
        "UQ  intitule : TEXT",
        "    coefficient : REAL",
        "    description : TEXT",
    ], hc=TEAL)

    # FK arrows
    arrow(ax, (3.55, 3.0), (2.95, 3.0), "1..n : 1", color=BLUE, label_offset=(0, 0.25))
    arrow(ax, (7.1, 3.6), (6.5, 3.6), "ON DELETE CASCADE", color=ROSE, label_offset=(0, 0.28))
    arrow(ax, (9.8, 3.0), (10.2, 3.0), "RESTRICT", color=TEAL, label_offset=(0, 0.28))

    info = FancyBboxPatch((0.4, 0.35), 11.65, 0.9, boxstyle="round,pad=0.08",
                          facecolor="#F8FAFC", edgecolor=BORDER, lw=1.0)
    ax.add_patch(info)
    ax.text(6.22, 0.80,
            "Contraintes d'intégrité actives :  PRAGMA foreign_keys = ON  •  ON DELETE RESTRICT (filières & UE référencées)  "
            "•  ON DELETE CASCADE (notes d'un étudiant supprimé)\n"
            "Index créés : idx_etudiants_filiere, idx_etudiants_nom, idx_notes_etudiant, idx_notes_ue.",
            ha="center", va="center", fontsize=8.0, color=NAVY)

    save_fig(fig, "mld/mld_relationnel.png")


def gen_classes():
    fig, ax = plt.subplots(figsize=(12.2, 7.6))
    ax.set_xlim(0, 12.6)
    ax.set_ylim(0, 8.2)
    ax.axis("off")

    ax.text(6.3, 7.85, "Diagramme de classes UML — Architecture en couches",
            ha="center", va="center", fontsize=12.5, fontweight="bold", color=NAVY)

    # Layer labels
    for y, lbl, col in ((6.9, "COUCHE PRÉSENTATION (application/web/ : HTML, CSS, JS)", "#EFF6FF"),
                        (4.95, "COUCHE API & LOGIQUE MÉTIER (web_server.py + controllers/)", "#F0FDF4"),
                        (2.45, "COUCHE MODÈLES (models/) & PERSISTANCE (database/)", "#FFFBEB")):
        band = FancyBboxPatch((0.25, y - 1.15), 12.1, 1.95 if y != 2.45 else 2.2,
                              boxstyle="round,pad=0.06", facecolor=col, edgecolor="#CBD5E1", lw=1.0, zorder=0)
        ax.add_patch(band)
        ax.text(0.45, y + (0.62 if y != 2.45 else 0.85), lbl, fontsize=7.5, fontweight="bold", color=SLATE)

    # Views
    draw_box(ax, 0.6, 5.95, 3.2, 1.25, "Interface Web (index.html + styles.css)", [
        "Palette minimaliste blanc cassé / vert sauge",
        "Navigation latérale 6 rubriques",
        "Modales, tableaux épurés, badges, toasts",
    ], hc=BLUE, fs=7.0)
    draw_box(ax, 4.1, 5.95, 7.8, 1.25, "Application JS (app.js) ↔ Serveur HTTP stdlib (web_server.py)", [
        "renderDashboard() | renderEtudiants() | renderFilieres() | renderUEs()",
        "renderNotes() (3 onglets) | renderParametres() | validateMatriculeClient()",
        "API REST JSON : /api/dashboard, /api/etudiants, /api/filieres, /api/ues, /api/notes, /api/backups",
    ], hc=BLUE, fs=7.0)

    # Controllers
    draw_box(ax, 0.5, 3.98, 2.15, 1.35, "EtudiantController", [
        "+ lister_etudiants()",
        "+ ajouter_etudiant()",
        "+ modifier_etudiant()",
        "+ supprimer_etudiant()",
    ], hc=TEAL, fs=7.1)
    draw_box(ax, 2.85, 3.98, 2.05, 1.35, "FiliereController", [
        "+ lister_filieres()",
        "+ ajouter_filiere()",
        "+ modifier_filiere()",
        "+ supprimer_filiere()",
    ], hc=TEAL, fs=7.1)
    draw_box(ax, 5.1, 3.98, 1.95, 1.35, "UEController", [
        "+ lister_ues()",
        "+ ajouter_ue()",
        "+ modifier_ue()",
        "+ supprimer_ue()",
    ], hc=TEAL, fs=7.1)
    draw_box(ax, 7.25, 3.98, 2.05, 1.35, "NoteController", [
        "+ enregistrer_note()",
        "+ supprimer_note()",
        "+ lister_notes_etudiant()",
        "+ lister_notes_par_ue()",
    ], hc=TEAL, fs=7.1)
    draw_box(ax, 9.5, 3.98, 2.6, 1.35, "ResultatController / Backup", [
        "+ bulletin_etudiant()",
        "+ classement_general()",
        "+ statistiques_globales()",
        "+ exporter_classement_csv()",
    ], hc=TEAL, fs=7.1)

    # Models + DB
    draw_box(ax, 0.5, 1.5, 2.1, 1.55, "Etudiant", [
        "id_etudiant : int",
        "matricule : int [1..100]",
        "nom, sexe : str",
        "id_filiere : int",
        "+ valider()",
    ], hc=NAVY, fs=7.1)
    draw_box(ax, 2.85, 1.5, 1.9, 1.55, "Filiere", [
        "id_filiere : int",
        "code, libelle : str",
        "description : str",
        "+ valider()",
    ], hc=NAVY, fs=7.1)
    draw_box(ax, 5.0, 1.5, 1.95, 1.55, "UE", [
        "id_ue : int",
        "code, intitule : str",
        "coefficient : float",
        "+ valider()",
    ], hc=NAVY, fs=7.1)
    draw_box(ax, 7.2, 1.5, 2.15, 1.55, "Note", [
        "id_etudiant, id_ue",
        "note_cc, note_examen",
        "+ valider()",
        "+ moyenne / statut",
    ], hc=NAVY, fs=7.1)
    draw_box(ax, 9.6, 1.5, 2.5, 1.55, "DatabaseManager", [
        "db_path : Path",
        "+ connect()",
        "+ backup_to(dest)",
        "+ restore_from(src)",
    ], hc=AMBER, fs=7.1)

    # Arrows
    arrow(ax, (3.3, 6.55), (3.8, 6.55), color=BLUE)
    for cx in (1.55, 3.85, 6.05, 8.25, 10.8):
        arrow(ax, (cx, 5.95), (cx, 5.33), color=SLATE, ls="--")
        arrow(ax, (cx, 3.98), (cx, 3.05), color=SLATE, ls=":")

    ax.text(6.3, 0.72, "Séparation stricte : les vues ne contiennent aucune requête SQL ; "
            "les contrôleurs orchestrent validation des modèles et accès SQLite via DatabaseManager.",
            ha="center", va="center", fontsize=8.5, color=NAVY,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#EEF2F8", edgecolor=BORDER))

    save_fig(fig, "classes/diagramme_classes.png")


def _draw_seq_base(ax, title, participants):
    ax.set_xlim(0, len(participants) * 2.5 + 0.5)
    ax.set_ylim(0, 7.4)
    ax.axis("off")
    ax.text((len(participants) * 2.5 + 0.5) / 2, 7.05, title,
            ha="center", va="center", fontsize=12, fontweight="bold", color=NAVY)
    xs = []
    for i, name in enumerate(participants):
        x = 1.5 + i * 2.4
        xs.append(x)
        box = FancyBboxPatch((x - 0.9, 6.1), 1.8, 0.58, boxstyle="round,pad=0.05",
                             facecolor=NAVY, edgecolor=NAVY, lw=1.2)
        ax.add_patch(box)
        ax.text(x, 6.39, name, ha="center", va="center", color="white", fontsize=8.3, fontweight="bold")
        ax.plot([x, x], [0.55, 6.1], color=BORDER, ls="--", lw=1.2)
    return xs


def gen_seq_ajouter_etudiant():
    fig, ax = plt.subplots(figsize=(10.5, 6.4))
    xs = _draw_seq_base(ax, "Diagramme de séquence — Ajout d'un étudiant (matricule 1–100 unique)",
                        ["Utilisateur", "Interface HTML/JS", "API / EtudiantCtrl", "Base SQLite"])
    msgs = [
        (5.55, 0, 1, "1. Saisit matricule (1–100), nom, sexe, filière"),
        (4.95, 1, 2, "2. POST /api/etudiants -> ajouter_etudiant(...)"),
        (4.35, 2, 2, "3. Etudiant.valider() (entier 1..100, champs requis)"),
        (3.75, 2, 3, "4. INSERT INTO etudiants (...)"),
        (3.15, 3, 2, "5a. OK (id_etudiant) / 5b. IntegrityError (doublon/CHECK)"),
        (2.45, 2, 1, "6a. HTTP 201 JSON / 6b. HTTP 400 erreur explicite"),
        (1.75, 1, 0, "7a. Rafraîchit tableau + toast OK / 7b. Affiche erreur"),
    ]
    for y, s, d, txt in msgs:
        if s == d:
            ax.plot([xs[s], xs[s] + 0.55, xs[s] + 0.55, xs[s]], [y, y, y - 0.25, y - 0.25], color=TEAL, lw=1.3)
            ax.text(xs[s] + 0.62, y - 0.12, txt, ha="left", va="center", fontsize=7.8, color=TEAL)
        else:
            ls = "--" if d < s else "-"
            col = BLUE if d > s else TEAL
            arrow(ax, (xs[s], y), (xs[d], y), txt, ls=ls, color=col, label_offset=(0, 0.2))
    save_fig(fig, "sequences/seq_ajouter_etudiant.png")


def gen_seq_enregistrer_note():
    fig, ax = plt.subplots(figsize=(10.5, 6.4))
    xs = _draw_seq_base(ax, "Diagramme de séquence — Enregistrement d'une note et calcul automatique",
                        ["Utilisateur", "Interface HTML/JS", "API / NoteCtrl", "Base SQLite"])
    msgs = [
        (5.55, 0, 1, "1. Sélectionne étudiant & UE, saisit CC et Examen"),
        (4.95, 1, 2, "2. POST /api/notes -> enregistrer_note(...)"),
        (4.35, 2, 2, "3. parse_note() : vérifie bornes [0..20]"),
        (3.75, 2, 3, "4. INSERT ... ON CONFLICT DO UPDATE"),
        (3.15, 3, 2, "5. Confirmation persistance (id_note)"),
        (2.45, 2, 1, "6. Calcul moyenne UE (0,5×CC + 0,5×Exam) & statut"),
        (1.75, 1, 0, "7. Met à jour tableau + moyenne générale pondérée"),
    ]
    for y, s, d, txt in msgs:
        if s == d:
            ax.plot([xs[s], xs[s] + 0.55, xs[s] + 0.55, xs[s]], [y, y, y - 0.25, y - 0.25], color=TEAL, lw=1.3)
            ax.text(xs[s] + 0.62, y - 0.12, txt, ha="left", va="center", fontsize=7.8, color=TEAL)
        else:
            ls = "--" if d < s else "-"
            col = BLUE if d > s else TEAL
            arrow(ax, (xs[s], y), (xs[d], y), txt, ls=ls, color=col, label_offset=(0, 0.2))
    save_fig(fig, "sequences/seq_enregistrer_note.png")


def gen_activites():
    fig, ax = plt.subplots(figsize=(9.5, 7.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8.2)
    ax.axis("off")

    ax.text(5, 7.85, "Diagramme d'activités UML — Calcul de la moyenne et décision",
            ha="center", va="center", fontsize=12, fontweight="bold", color=NAVY)

    def node(x, y, w, h, txt, fc="#EFF6FF", ec=BLUE):
        p = FancyBboxPatch((x - w/2, y - h/2), w, h, boxstyle="round,pad=0.06,rounding_size=0.22",
                           facecolor=fc, edgecolor=ec, lw=1.5)
        ax.add_patch(p)
        ax.text(x, y, txt, ha="center", va="center", fontsize=8.3, color=NAVY, fontweight="medium")

    def diamond(x, y, txt):
        poly = Polygon([(x, y + 0.45), (x + 1.15, y), (x, y - 0.45), (x - 1.15, y)],
                       facecolor=LIGHT_AMBER, edgecolor=AMBER, lw=1.5)
        ax.add_patch(poly)
        ax.text(x, y, txt, ha="center", va="center", fontsize=7.6, color=NAVY, fontweight="bold")

    # Start
    ax.add_patch(Ellipse((5, 7.25), 0.34, 0.34, facecolor=NAVY, edgecolor=NAVY))
    arrow(ax, (5, 7.08), (5, 6.62))
    node(5, 6.3, 4.4, 0.6, "Lire les notes CC et Examen pour chaque UE")
    arrow(ax, (5, 6.0), (5, 5.55))
    diamond(5, 5.1, "CC et Examen\nsont saisis ?")

    # Branch Non
    arrow(ax, (3.85, 5.1), (2.2, 5.1), "Non", color=AMBER, label_offset=(0, 0.2))
    node(2.2, 4.35, 2.7, 0.65, "Moyenne UE = None\nStatut = « En attente »", fc=LIGHT_AMBER, ec=AMBER)
    arrow(ax, (2.2, 4.02), (2.2, 3.05))
    arrow(ax, (2.2, 3.05), (3.3, 3.05))

    # Branch Oui
    arrow(ax, (6.15, 5.1), (7.6, 5.1), "Oui", color=TEAL, label_offset=(0, 0.2))
    node(7.6, 4.35, 3.1, 0.65, "moy_ue = 0,5×CC + 0,5×Exam\nValidée si ≥ 10/20", fc=LIGHT_TEAL, ec=TEAL)
    arrow(ax, (7.6, 4.02), (7.6, 3.05))
    arrow(ax, (7.6, 3.05), (6.7, 3.05))

    node(5, 3.05, 3.6, 0.65, "Calculer moyenne générale pondérée\n∑(moy_ue × coeff) / ∑(coeff)")
    arrow(ax, (5, 2.72), (5, 2.25))
    diamond(5, 1.8, "4/4 UE évaluées ?")

    arrow(ax, (3.85, 1.8), (1.9, 1.8), "Non", color=AMBER, label_offset=(0, 0.2))
    node(1.9, 1.0, 2.6, 0.58, "Décision = « Partiel »\n(ou Non évalué si 0/4)", fc=LIGHT_AMBER, ec=AMBER)

    arrow(ax, (6.15, 1.8), (8.05, 1.8), "Oui", color=TEAL, label_offset=(0, 0.2))
    node(8.05, 1.0, 2.9, 0.58, "Admis(e) si ≥ 10/20 + Mention\nAjourné(e) si < 10/20", fc=LIGHT_TEAL, ec=TEAL)

    # End
    ax.add_patch(Ellipse((5, 0.35), 0.42, 0.42, facecolor="white", edgecolor=NAVY, lw=1.6))
    ax.add_patch(Ellipse((5, 0.35), 0.24, 0.24, facecolor=NAVY, edgecolor=NAVY))
    arrow(ax, (3.2, 0.72), (4.79, 0.35))
    arrow(ax, (6.6, 0.72), (5.21, 0.35))

    save_fig(fig, "activites/act_calcul_moyenne.png")


def gen_maquettes():
    fig, axes = plt.subplots(2, 3, figsize=(12.6, 7.2))
    fig.suptitle("Maquettes fonctionnelles (Wireframes) des 6 pages principales",
                 fontsize=13, fontweight="bold", color=NAVY, y=0.98)
    pages = [
        ("1. Tableau de bord", ["4 KPI: Total, IABD, GL, UE", "Performance par UE (barres)", "Récapitulatif promo & sexe", "Meilleurs résultats actuels"]),
        ("2. Étudiants", ["Recherche par nom ou matricule", "Filtre par filière (IABD / GL)", "Modale ajout/modif (1 à 100)", "Suppression avec confirmation"]),
        ("3. Filières", ["Cartes minimalistes IABD & GL", "Effectif et moyenne calculés", "UE communes affichées", "Protection si étudiants liés"]),
        ("4. Unités d'enseignement", ["GP(2), Maths(3), Réseaux(3), Prog(4)", "Moyenne classe & taux réussite", "Coefficients modifiables", "Recalcul automatique global"]),
        ("5. Notes & Résultats", ["Onglet 1: Par étudiant & bulletin", "Onglet 2: Par UE (+ filtre)", "Onglet 3: Classement & CSV", "Barème /20 (50% CC / 50% Exam)"]),
        ("6. Paramètres", ["Sauvegarde rapide SQLite", "Téléchargement / restauration", "Contrôle PRAGMA integrity_check", "Rappel des règles actives"]),
    ]
    for ax, (title, bullets) in zip(axes.flat, pages):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 6.5)
        ax.axis("off")
        # Window frame
        ax.add_patch(FancyBboxPatch((0.2, 0.2), 9.6, 6.0, boxstyle="round,pad=0.05",
                                    facecolor="#F4F6FA", edgecolor=NAVY, lw=1.4))
        # Sidebar
        ax.add_patch(Rectangle((0.2, 0.2), 1.9, 6.0, facecolor=NAVY, edgecolor=NAVY))
        for j in range(6):
            ax.add_patch(Rectangle((0.4, 5.15 - j * 0.6), 1.5, 0.34,
                                   facecolor=BLUE if title.startswith(str(j + 1)) else "#2A3E68", edgecolor="none"))
        # Header
        ax.text(2.45, 5.6, title, fontsize=9.2, fontweight="bold", color=NAVY)
        # Main card
        ax.add_patch(FancyBboxPatch((2.4, 0.65), 7.05, 4.5, boxstyle="round,pad=0.04",
                                    facecolor="white", edgecolor=BORDER, lw=1.0))
        for i, b in enumerate(bullets):
            y = 4.4 - i * 0.98
            ax.add_patch(FancyBboxPatch((2.7, y - 0.3), 6.45, 0.62, boxstyle="round,pad=0.03",
                                        facecolor="#EFF6FF" if i % 2 == 0 else "#F8FAFC", edgecolor="#CBD5E1", lw=0.8))
            ax.text(2.95, y, f"• {b}", fontsize=7.6, color=NAVY, va="center")
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    save_fig(fig, "maquettes/maquettes_interfaces.png")


def gen_cycle_scrum():
    fig, ax = plt.subplots(figsize=(11.8, 4.5))
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 4.7)
    ax.axis("off")

    ax.text(6.1, 4.3, "Articulation des 6 activités du cours et du cadre agile Scrum (Gestion_de_projetsv1.pdf)",
            ha="center", va="center", fontsize=11.5, fontweight="bold", color=NAVY)

    steps = [
        ("1. Étude\npréliminaire", "Vision & Faisabilité", NAVY),
        ("2. Analyse\nfonctionnelle", "QUOI ? Backlog\n& Use Cases", BLUE),
        ("3. Conception", "COMMENT ?\nUML & BD", "#0284C7"),
        ("4. Réalisation\ntechnique", "Code Python,\nSQLite & Tests", TEAL),
        ("5. Mise en place\n& exploitation", "Guide, Exe &\nSauvegarde", AMBER),
        ("6. Évaluation\npost-implantation", "Processus &\nFonctionnement", ROSE),
    ]
    for i, (t, sub, col) in enumerate(steps):
        x = 0.35 + i * 1.95
        card = FancyBboxPatch((x, 2.05), 1.65, 1.55, boxstyle="round,pad=0.06,rounding_size=0.14",
                              facecolor=col, edgecolor=col, lw=1.2)
        ax.add_patch(card)
        ax.text(x + 0.825, 3.02, t, ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
        ax.text(x + 0.825, 2.38, sub, ha="center", va="center", color="#F1F5F9", fontsize=7.2)
        if i < 5:
            arrow(ax, (x + 1.7, 2.82), (x + 1.92, 2.82), color=NAVY, lw=1.6)

    # Scrum sprints bar underneath
    sprints = [
        (0.35, 3.6, "Sprint 0 (Cadrage & Architecture)", "#E2E8F0", NAVY),
        (4.25, 1.95, "Sprint 1 : CRUD\nÉtud./Fil./UE", LIGHT_BLUE, BLUE),
        (6.40, 1.95, "Sprint 2 : Notes\n& Moyennes", LIGHT_TEAL, TEAL),
        (8.55, 1.95, "Sprint 3 : Résultats\n& Sauvegarde", LIGHT_AMBER, AMBER),
        (10.70, 1.15, "Release\nv1.0", LIGHT_ROSE, ROSE),
    ]
    for sx, sw, slbl, fc, ec in sprints:
        p = FancyBboxPatch((sx, 0.55), sw, 0.9, boxstyle="round,pad=0.04,rounding_size=0.1",
                           facecolor=fc, edgecolor=ec, lw=1.3)
        ax.add_patch(p)
        ax.text(sx + sw / 2, 1.0, slbl, ha="center", va="center", fontsize=7.4, fontweight="bold", color=NAVY)
    ax.text(6.1, 1.66, "Itérations Scrum (release académique de démonstration — backlog priorisé MoSCoW)",
            ha="center", va="center", fontsize=8.1, color=SLATE, style="italic")

    save_fig(fig, "autres/cycle_6_activites_scrum.png")


if __name__ == "__main__":
    gen_use_case()
    gen_mcd()
    gen_mld()
    gen_classes()
    gen_seq_ajouter_etudiant()
    gen_seq_enregistrer_note()
    gen_activites()
    gen_maquettes()
    gen_cycle_scrum()
    print("Tous les diagrammes ont été générés.")

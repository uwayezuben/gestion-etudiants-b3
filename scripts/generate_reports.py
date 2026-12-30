"""Génère guide_utilisateur.docx et rapport_projet.docx (niveau Bachelor 3, complet et rigoureux).

Strictement aligné sur :
1. Le support obligatoire Gestion_de_projetsv1.pdf (Saliha Yacoub, Collège Lionel-Groulx, 420-KBE-LG, Hiver 2020)
2. L'application réellement livrée : HTML/CSS/JS minimaliste + serveur Python stdlib + SQLite 3
   (avec matricules entiers uniques de 1 à 100 inclus).
"""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
DOC_DIR = ROOT / "documentation"
DIAG_DIR = ROOT / "diagrammes"
DOC_DIR.mkdir(parents=True, exist_ok=True)

SAGE = RGBColor(0x54, 0x74, 0x5A)
DARK = RGBColor(0x2F, 0x34, 0x37)
NAVY = RGBColor(0x1B, 0x2A, 0x4A)
SLATE = RGBColor(0x64, 0x69, 0x6C)

HEADER_HEX = "54745A"
LIGHT_BG_HEX = "F1F5F1"
BEIGE_HEX = "F3EDE3"
ALT_ROW_HEX = "F8F7F3"


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=75, bottom=75, left=110, right=110) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def add_page_number_field(paragraph) -> None:
    run = paragraph.add_run()
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.extend([fldChar1, instrText, fldChar2, fldChar3])


def add_toc_field(doc: Document) -> None:
    p = doc.add_paragraph()
    run = p.add_run()
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> TOC \o "1-3" \h \z \u </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    placeholder = doc.add_paragraph(
        "(Dans Microsoft Word : clic droit > Mettre à jour les champs > Mettre à jour toute la table.)"
    )
    placeholder.runs[0].italic = True
    placeholder.runs[0].font.color.rgb = SLATE
    placeholder.runs[0].font.size = Pt(9)
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.extend([fldChar1, instrText, fldChar2])
    placeholder._p.append(fldChar3)


def configure_doc(doc: Document, header_text: str) -> None:
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.1)
    section.right_margin = Cm(2.1)
    section.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.2)
    normal.font.color.rgb = DARK
    normal.paragraph_format.space_after = Pt(4.5)
    normal.paragraph_format.line_spacing = 1.15

    for level, size, color in (("Heading 1", 14.5, NAVY), ("Heading 2", 12, SAGE), ("Heading 3", 10.6, DARK)):
        st = doc.styles[level]
        st.font.name = "Calibri"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = color
        st.paragraph_format.space_before = Pt(12 if level == "Heading 1" else 8)
        st.paragraph_format.space_after = Pt(4)

    hp = section.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = hp.add_run(header_text)
    hr.font.size = Pt(8.5)
    hr.font.color.rgb = SLATE
    hr.italic = True

    fp = section.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr = fp.add_run("Rapport de projet Bachelor 3 IABD — Page ")
    fr.font.size = Pt(8.5)
    fr.font.color.rgb = SLATE
    add_page_number_field(fp)


def add_callout(doc: Document, title: str, text: str, fill_hex: str = LIGHT_BG_HEX) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, fill_hex)
    set_cell_margins(cell, top=100, bottom=100, left=150, right=150)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    rt = p.add_run(title + "\n")
    rt.bold = True
    rt.font.color.rgb = NAVY
    rt.font.size = Pt(9.5)
    rb = p.add_run(text)
    rb.font.size = Pt(8.9)
    rb.font.color.rgb = DARK
    doc.add_paragraph()


def add_styled_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float] | None = None,
    font_size: float = 8.6,
) -> None:
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.style = "Table Grid"
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        set_cell_shading(cell, HEADER_HEX)
        set_cell_margins(cell, top=75, bottom=75, left=95, right=95)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        r.font.size = Pt(font_size + 0.2)
    for i, row in enumerate(rows):
        bg = ALT_ROW_HEX if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            cell = tbl.cell(i + 1, j)
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=60, bottom=60, left=95, right=95)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.size = Pt(font_size)
    if col_widths:
        for row_obj in tbl.rows:
            for j, w in enumerate(col_widths):
                row_obj.cells[j].width = Cm(w)
    doc.add_paragraph()


def add_figure(doc: Document, rel_path: str, caption: str, width_cm: float = 15.8) -> None:
    img_path = DIAG_DIR / rel_path
    if not img_path.exists():
        p = doc.add_paragraph(f"[Image absente : {rel_path}]")
        p.runs[0].italic = True
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(img_path), width=Cm(width_cm))
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_after = Pt(7)
    r = cp.add_run(caption)
    r.italic = True
    r.font.size = Pt(8.6)
    r.font.color.rgb = SLATE


def add_bullets(doc: Document, items: list[str]) -> None:
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(2)
        p.add_run(item)


def load_test_summary() -> str:
    log_path = DOC_DIR / "test_results.txt"
    if log_path.exists():
        return log_path.read_text(encoding="utf-8", errors="replace").strip()
    return "(Résultats des tests non disponibles.)"


def generate_guide_utilisateur() -> Path:
    doc = Document()
    configure_doc(doc, "Guide utilisateur — GestÉtudiants B3")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(80)
    r = p.add_run("GUIDE UTILISATEUR\n")
    r.bold = True
    r.font.size = Pt(26)
    r.font.color.rgb = NAVY
    r2 = p.add_run("Application GestÉtudiants B3\nGestion des Étudiants et des Notes (Filières IABD & GL)")
    r2.font.size = Pt(14)
    r2.font.color.rgb = SAGE

    p_info = doc.add_paragraph()
    p_info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_info.paragraph_format.space_before = Pt(55)
    p_info.add_run(
        "Interface moderne HTML / CSS / JavaScript • Backend Python & SQLite 3\n"
        "Établissement : [À compléter]\n"
        "Auteure : [Nom et prénom de l'étudiante — À compléter]\n"
        "Formation : Bachelor 3 — Spécialité IABD\n"
        "Année académique : [À compléter]"
    ).font.size = Pt(10.8)
    doc.add_page_break()

    doc.add_heading("1. Installation et lancement (zéro dépendance)", level=1)
    add_bullets(doc, [
        "Ouvrir PowerShell dans le dossier projet_gestion_etudiants.",
        "Exécuter la commande : python application\\main.py",
        "Le navigateur par défaut s'ouvre automatiquement sur http://127.0.0.1:8765 en moins d'une seconde.",
        "Aucune installation de paquet tiers (pip) n'est nécessaire pour utiliser l'application.",
        "Pour arrêter le serveur, appuyer sur Ctrl+C dans le terminal.",
    ])

    doc.add_heading("2. Présentation des 6 rubriques", level=1)
    doc.add_heading("2.1 Tableau de bord", level=2)
    doc.add_paragraph("Affiche les quatre indicateurs clés (total étudiants, effectif IABD, effectif GL, nombre d'UE), les barres de performance par UE, le récapitulatif académique (moyenne promo, taux de réussite, répartition par sexe) et le classement des meilleurs résultats actuels.")
    add_figure(doc, "captures/01_tableau_de_bord.png", "Figure 1 : Interface réelle — Tableau de bord", 15.6)

    doc.add_heading("2.2 Étudiants", level=2)
    add_bullets(doc, [
        "Rechercher un étudiant par son nom ou son numéro de matricule en temps réel.",
        "Filtrer la liste par filière (Toutes, IABD ou GL).",
        "Ajouter / Modifier : saisir un matricule entier unique compris entre 1 et 100 inclus (toute valeur <= 0, > 100, décimale ou déjà utilisée est bloquée avec un message clair), le nom complet, le sexe et la filière.",
        "Supprimer : cliquer sur l'icône corbeille puis confirmer dans la boîte de dialogue (les notes associées sont également supprimées).",
        "Consulter le bulletin : cliquer sur l'icône document de la ligne de l'étudiant.",
    ])
    add_figure(doc, "captures/02_gestion_etudiants.png", "Figure 2 : Interface réelle — Gestion des étudiants", 15.6)

    doc.add_heading("2.3 Filières", level=2)
    doc.add_paragraph("Présente les filières IABD et GL sous forme de cartes minimalistes indiquant l'effectif inscrit, la moyenne de la filière et le nombre d'UE communes. Les boutons d'action permettent d'ajouter, modifier ou supprimer (si aucun étudiant n'est rattaché).")
    add_figure(doc, "captures/03_gestion_filieres.png", "Figure 3 : Interface réelle — Filières", 15.2)

    doc.add_heading("2.4 Unités d'enseignement", level=2)
    doc.add_paragraph("Liste les quatre UE communes (Gestion de projet coeff. 2, Mathématiques coeff. 3, Réseaux coeff. 3, Programmation coeff. 4) avec leur moyenne de classe et leur taux de réussite. Modifier un coefficient recalcule automatiquement toutes les moyennes générales.")
    add_figure(doc, "captures/04_gestion_ues.png", "Figure 4 : Interface réelle — Unités d'enseignement", 15.2)

    doc.add_heading("2.5 Notes & Résultats (3 onglets)", level=2)
    add_bullets(doc, [
        "Onglet « Par étudiant & Bulletin » : sélectionner un étudiant pour saisir/modifier ses notes CC et Examen (/20), consulter sa moyenne pondérée, sa mention et sa décision, ou télécharger son relevé au format .txt.",
        "Onglet « Par UE » : saisir ou mettre à jour les notes de toute une UE (filtrable par filière) et consulter la moyenne, le minimum, le maximum et le taux de réussite.",
        "Onglet « Classement général » : consulter le rang global pondéré et exporter le tableau au format CSV compatible Excel.",
    ])
    add_figure(doc, "captures/05_gestion_notes_etudiant.png", "Figure 5 : Notes — Onglet Par étudiant & Bulletin", 15.4)
    add_figure(doc, "captures/05b_gestion_notes_ue.png", "Figure 6 : Notes — Onglet Par UE", 15.4)
    add_figure(doc, "captures/06_resultats_classement.png", "Figure 7 : Notes — Onglet Classement général", 15.4)

    doc.add_heading("2.6 Paramètres et sauvegardes", level=2)
    doc.add_paragraph("Permet de créer une sauvegarde rapide horodatée de la base SQLite (database/backups/), de télécharger une copie .db vers un support externe, de restaurer une sauvegarde existante (avec contrôle d'intégrité PRAGMA integrity_check et copie de sécurité .before_restore) et de consulter les règles de gestion actives.")
    add_figure(doc, "captures/07_parametres_sauvegardes.png", "Figure 8 : Paramètres et sauvegardes", 15.4)

    out = DOC_DIR / "guide_utilisateur.docx"
    doc.save(out)
    print("OK:", out)
    return out


def generate_rapport_projet() -> Path:
    doc = Document()
    configure_doc(doc, "Rapport de projet B3 IABD — GestÉtudiants B3")

    # ===================== PAGE DE GARDE =====================
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_top.paragraph_format.space_before = Pt(12)
    ri = p_top.add_run("[NOM DE L'ÉTABLISSEMENT — À COMPLÉTER]\n")
    ri.bold = True
    ri.font.size = Pt(13)
    ri.font.color.rgb = NAVY
    p_top.add_run("[DÉPARTEMENT / FACULTÉ — À COMPLÉTER]\nBachelor 3 — Spécialité Intelligence Artificielle et Big Data (IABD)").font.size = Pt(10.5)

    p_k = doc.add_paragraph()
    p_k.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_k.paragraph_format.space_before = Pt(28)
    rk = p_k.add_run("RAPPORT DE PROJET — GESTION DE PROJETS INFORMATIQUES\n")
    rk.bold = True
    rk.font.size = Pt(11.5)
    rk.font.color.rgb = SAGE

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(16)
    p_title.paragraph_format.space_after = Pt(14)
    rt = p_title.add_run("CONCEPTION ET DÉVELOPPEMENT D'UNE APPLICATION\nDE GESTION DES ÉTUDIANTS ET DES NOTES")
    rt.bold = True
    rt.font.size = Pt(19.5)
    rt.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rs = p_sub.add_run(
        "Projet « GestÉtudiants B3 » — Filières IABD et GL\n"
        "Interface minimaliste HTML/CSS/JavaScript • Backend Python & SQLite 3\n"
        "Méthodologie conforme au support obligatoire Gestion_de_projetsv1.pdf"
    )
    rs.italic = True
    rs.font.size = Pt(10.2)
    rs.font.color.rgb = SLATE

    add_styled_table(
        doc,
        ["Rubrique", "Information"],
        [
            ["Établissement", "[À compléter]"],
            ["Étudiante (auteure)", "[Nom et prénom — À compléter]"],
            ["Filière / Niveau", "Bachelor 3 — Spécialité IABD"],
            ["Encadreur / Enseignant", "[Nom de l'encadreur — À compléter]"],
            ["Année académique", "[20XX – 20XX — À compléter]"],
            ["Support de référence", "Gestion_de_projetsv1.pdf (Saliha Yacoub, CLG, Hiver 2020)"],
            ["Dépôt GitHub", "https://github.com/uwayezuben/gestion-etudiants-b3"],
        ],
        col_widths=[5.6, 11.2],
        font_size=9.2,
    )

    p_date = doc.add_paragraph()
    p_date.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_date.paragraph_format.space_before = Pt(22)
    p_date.add_run("Décembre 2026").font.color.rgb = SLATE
    doc.add_page_break()

    # ===================== PAGES PRÉLIMINAIRES =====================
    doc.add_heading("Dédicace", level=1)
    doc.add_paragraph("[Espace facultatif réservé à la dédicace personnelle — À compléter.]").runs[0].italic = True

    doc.add_heading("Remerciements", level=1)
    doc.add_paragraph("[Espace facultatif réservé aux remerciements envers l'encadreur, l'établissement et les proches — À compléter.]").runs[0].italic = True

    doc.add_heading("Résumé", level=1)
    doc.add_paragraph(
        "Ce rapport expose la démarche complète de gestion, d'analyse, de conception, de réalisation, "
        "de déploiement et d'évaluation de l'application « GestÉtudiants B3 », dédiée à la gestion des "
        "étudiants et de leurs notes pour les filières Bachelor 3 IABD et GL. La méthodologie respecte "
        "scrupuleusement le support de cours obligatoire « Gestion_de_projetsv1.pdf » (Saliha Yacoub, "
        "Collège Lionel-Groulx, cours 420-KBE-LG, Hiver 2020) : les six activités de développement logiciel, "
        "les techniques de recueil des besoins, la norme IEEE830-1998, la modélisation des cas d'utilisation UML, "
        "les User Stories (critères INVEST et tests d'acceptation), ainsi que la démarche agile Scrum "
        "(Sprint zéro, Product Backlog priorisé avec MoSCoW, estimation Planning Poker / Fibonacci et plan "
        "de release). L'application livrée combine une interface moderne et minimaliste en HTML/CSS/JavaScript "
        "avec un serveur local Python (bibliothèque standard, sans dépendance externe) et une base de données "
        "SQLite 3 persistante. Elle applique strictement les règles de gestion validées : matricules entiers "
        "uniques compris entre 1 et 100 inclus, deux filières (IABD et GL), quatre UE communes (Gestion de "
        "projet coeff. 2, Mathématiques coeff. 3, Réseaux coeff. 3, Programmation coeff. 4), barème sur 20 "
        "avec deux évaluations (50 % Contrôle continu et 50 % Examen final), calcul automatique des moyennes "
        "pondérées, exports CSV/TXT et sauvegarde vérifiée. Les 20 tests automatisés et les tests d'API en "
        "direct confirment le bon fonctionnement du système livré."
    )

    doc.add_heading("Abstract", level=1)
    doc.add_paragraph(
        "This report documents the end-to-end engineering of GestÉtudiants B3, a local student and grade "
        "management application for Bachelor 3 IABD and GL tracks. The methodology strictly adheres to the "
        "mandatory course reference Gestion_de_projetsv1.pdf (Saliha Yacoub, Collège Lionel-Groulx, Winter 2020), "
        "covering the six software development activities, requirements elicitation, IEEE830-1998 quality criteria, "
        "UML use cases, INVEST user stories with acceptance tests, and agile Scrum artifacts (Sprint 0, MoSCoW "
        "product backlog, Fibonacci Planning Poker estimates, and release plan). The delivered system features a "
        "minimalist HTML/CSS/JavaScript interface powered by a zero-dependency Python standard-library HTTP API "
        "and a persistent SQLite 3 database. It enforces all validated rules: unique integer student IDs from "
        "1 to 100 inclusive, two tracks (IABD, GL), four shared courses with configurable coefficients, a 0–20 "
        "grading scale combining 50% continuous assessment and 50% final exam, automated weighted averages, "
        "CSV/TXT exports, and verified hot backups. All 20 automated tests and live API checks pass."
    )
    doc.add_page_break()

    doc.add_heading("Table des matières", level=1)
    add_toc_field(doc)
    doc.add_page_break()

    doc.add_heading("Liste des figures", level=1)
    add_bullets(doc, [
        "Figure 1 : Articulation des 6 activités du cours et des itérations Scrum",
        "Figure 2 : Diagramme de cas d'utilisation UML global",
        "Figure 3 : Modèle Conceptuel de Données (MCD — méthode Merise, hors support)",
        "Figure 4 : Modèle Logique de Données (MLD) et schéma relationnel SQLite",
        "Figure 5 : Diagramme de classes UML et architecture en couches",
        "Figure 6 : Diagramme de séquence — Ajout d'un étudiant (matricule 1–100 unique)",
        "Figure 7 : Diagramme de séquence — Enregistrement d'une note et calcul automatique",
        "Figure 8 : Diagramme d'activités — Calcul de moyenne et décision académique",
        "Figure 9 : Maquettes fonctionnelles (wireframes) des 6 rubriques",
        "Figure 10 : Capture réelle — Tableau de bord",
        "Figure 11 : Capture réelle — Gestion des étudiants",
        "Figure 12 : Capture réelle — Filières",
        "Figure 13 : Capture réelle — Unités d'enseignement",
        "Figure 14 : Capture réelle — Notes (onglet Par étudiant & Bulletin)",
        "Figure 15 : Capture réelle — Notes (onglet Par UE)",
        "Figure 16 : Capture réelle — Notes (onglet Classement général)",
        "Figure 17 : Capture réelle — Paramètres et sauvegardes SQLite",
    ])

    doc.add_heading("Liste des tableaux", level=1)
    add_bullets(doc, [
        "Tableau 1 : Vision du projet (modèle Problème / Impact du cours)",
        "Tableau 2 : Positionnement produit (Elevator Pitch de Geoffrey Moore)",
        "Tableau 3 : Étude de faisabilité, périmètre et limites",
        "Tableau 4 : Besoins fonctionnels (critères IEEE830-1998)",
        "Tableau 5 : Besoins non fonctionnels",
        "Tableau 6 : Règles de gestion validées",
        "Tableau 7 : Comparaison User Stories vs Cas d'utilisation (d'après le cours)",
        "Tableau 8 : Product Backlog priorisé (MoSCoW) et estimé (Planning Poker / Fibonacci)",
        "Tableau 9 : Plan de release et Sprint zéro",
        "Tableau 10 : Dictionnaire des données SQLite",
        "Tableau 11 : Choix technologiques et justifications",
        "Tableau 12 : Endpoints de l'API REST locale",
        "Tableau 13 : Suites de tests automatisés exécutées",
        "Tableau 14 : Bilan d'évaluation post-implantation (objectifs vs réalisé)",
    ])

    doc.add_heading("Liste des sigles et abréviations", level=1)
    add_styled_table(
        doc,
        ["Sigle", "Signification"],
        [
            ["API / REST", "Application Programming Interface / Representational State Transfer"],
            ["BD / SGBD", "Base de données / Système de gestion de base de données"],
            ["CC", "Contrôle continu (devoir / évaluation intermédiaire)"],
            ["CRUD", "Create, Read, Update, Delete (Créer, Lire, Modifier, Supprimer)"],
            ["CSV", "Comma-Separated Values (export tabulaire compatible Excel)"],
            ["GL", "Génie Logiciel"],
            ["HTML / CSS / JS", "HyperText Markup Language / Cascading Style Sheets / JavaScript"],
            ["IABD", "Intelligence Artificielle et Big Data"],
            ["IEEE", "Institute of Electrical and Electronics Engineers (norme IEEE830-1998)"],
            ["INVEST", "Independent, Negotiable, Valuable, Estimable, Small, Testable"],
            ["MCD / MLD", "Modèle Conceptuel / Logique de Données (méthode Merise)"],
            ["MoSCoW", "Must have, Should have, Could have, Won't have"],
            ["PK / FK / UQ", "Primary Key / Foreign Key / Unique constraint"],
            ["PO / SM", "Product Owner / Scrum Master"],
            ["SEL", "Spécification des exigences logicielles"],
            ["UE", "Unité d'enseignement"],
            ["UML", "Unified Modeling Language"],
        ],
        col_widths=[3.8, 13.0],
    )
    doc.add_page_break()

    # ===================== INTRODUCTION GÉNÉRALE =====================
    doc.add_heading("Introduction générale", level=1)
    doc.add_paragraph(
        "La gestion des inscriptions étudiantes, des filières, des unités d'enseignement et des notes "
        "constitue une activité essentielle au sein d'une formation de Bachelor 3. Lorsque ces données "
        "sont gérées sur papier ou dans des tableurs isolés, les risques d'erreurs humaines — doublons "
        "de matricules, notes hors barème, formules de moyenne corrompues ou pertes de fichiers — "
        "ralentissent fortement le suivi pédagogique."
    )
    doc.add_paragraph(
        "Ce projet vise à concevoir, développer et évaluer « GestÉtudiants B3 », une application locale "
        "simple, moderne et fiable permettant de gérer les étudiants des filières IABD et GL ainsi que "
        "leurs notes dans quatre unités d'enseignement communes. L'ensemble de la démarche respecte "
        "les définitions (processus de développement, artéfact, système logiciel, projet vs produit) et "
        "les six activités présentées dans le support obligatoire « Gestion_de_projetsv1.pdf » "
        "(Saliha Yacoub, Collège Lionel-Groulx, cours 420-KBE-LG, Hiver 2020)."
    )
    add_callout(
        doc,
        "Distinction explicite : notions du support de cours vs compléments extérieurs",
        "• Notions provenant directement de Gestion_de_projetsv1.pdf : les 6 activités de développement logiciel "
        "(p. 5–8), la comparaison Cascade / Processus Unifié / Agile (p. 8–10), le Manifeste Agile (p. 28–29), "
        "la vision produit et l'exercice de l'ascenseur de Geoffrey Moore (p. 12, 37–38), les techniques de "
        "recueil des besoins (p. 13–14), la norme IEEE830-1998 (p. 15–16), les cas d'utilisation UML et leurs "
        "fiches descriptives (p. 16–21), les User Stories, propriétés INVEST et tests d'acceptation (p. 21–27), "
        "Scrum (PO, SM, Product Backlog, Sprint, Release, MoSCoW, Planning Poker / Fibonacci, Sprint zéro — p. 32–47).\n"
        "• Compléments extérieurs au support (explicitement signalés) : modélisation Merise (MCD/MLD), "
        "diagrammes UML de classes/séquences/activités détaillés, stack technique HTML/CSS/JS + Python stdlib "
        "+ SQLite 3, et barème académique des mentions.",
        fill_hex=BEIGE_HEX,
    )
    add_figure(doc, "autres/cycle_6_activites_scrum.png", "Figure 1 : Articulation des 6 activités du cours et des itérations Scrum", 16.0)

    # ===================== ÉTAPE 1 =====================
    doc.add_heading("1. Étude préliminaire ou étude des besoins (Activité 1)", level=1)
    doc.add_paragraph(
        "Conformément au cours (p. 5), l'étude préliminaire clarifie la demande du client, évalue la "
        "faisabilité du projet et éclaire la prise de décision avant d'engager la réalisation. Elle suit "
        "quatre tâches : planification, clarification de la demande, évaluation de la faisabilité et "
        "présentation du rapport préliminaire."
    )

    doc.add_heading("1.1 Contexte, situation actuelle et difficultés rencontrées", level=2)
    doc.add_paragraph(
        "Dans le cadre d'une promotion de Bachelor 3 composée des filières IABD (Intelligence Artificielle "
        "et Big Data) et GL (Génie Logiciel), quatre unités d'enseignement communes sont enseignées et "
        "évaluées : Gestion de projet, Mathématiques, Réseaux et Programmation. La gestion traditionnelle "
        "par fiches papier ou classeurs dispersés entraîne plusieurs difficultés majeures :"
    )
    add_bullets(doc, [
        "Absence de contrôle automatique sur les matricules (risques de doublons ou de numéros invalides).",
        "Erreurs de saisie sur les notes (valeurs négatives, supérieures à 20 ou oubli de pondération).",
        "Calculs manuels répétitifs lors de l'application des coefficients des UE et de la pondération CC/Examen.",
        "Recherche et filtrage lents lorsqu'il faut retrouver un étudiant ou isoler une filière.",
        "Absence de sauvegarde structurée et vérifiée des données.",
    ])

    doc.add_heading("1.2 Problématique, objectifs et intérêt du projet", level=2)
    doc.add_paragraph(
        "Problématique : comment concevoir une application simple, fiable, hors ligne et ergonomique "
        "permettant de gérer de façon centralisée les étudiants des filières IABD et GL ainsi que leurs "
        "notes dans les quatre UE communes, tout en garantissant l'unicité des matricules (1 à 100) et "
        "l'exactitude automatique des calculs ?"
    )
    doc.add_paragraph(
        "Objectif général : livrer un système logiciel complet, persistant et facile à prendre en main, "
        "couvrant la gestion des étudiants, filières, UE, notes, moyennes et sauvegardes."
    )
    add_bullets(doc, [
        "Objectif spécifique 1 : enregistrer, modifier, rechercher, filtrer et supprimer les étudiants (matricules entiers uniques de 1 à 100 inclus).",
        "Objectif spécifique 2 : gérer les deux filières (IABD, GL) et les quatre UE communes avec coefficients modifiables.",
        "Objectif spécifique 3 : saisir et modifier les notes CC (50 %) et Examen (50 %) sur 20, avec validation stricte.",
        "Objectif spécifique 4 : calculer automatiquement les moyennes par UE, moyennes générales pondérées, mentions et décisions.",
        "Objectif spécifique 5 : offrir un tableau de bord clair, des exports (CSV/TXT) et un mécanisme de sauvegarde/restauration vérifié.",
    ])
    doc.add_paragraph(
        "Intérêt : sur le plan académique, le projet permet d'appliquer concrètement le processus complet "
        "de génie logiciel enseigné en Bachelor 3. Sur le plan opérationnel, il fournit un outil léger, "
        "gratuit et immédiatement exploitable sans serveur externe."
    )

    doc.add_heading("1.3 Vision du produit (modèle du support de cours)", level=2)
    doc.add_paragraph("Le chapitre 5 du support (p. 37–38) recommande de formaliser la vision avant de constituer le backlog :")
    add_styled_table(
        doc,
        ["Élément", "Application à GestÉtudiants B3"],
        [
            ["Le problème de", "La gestion manuelle et dispersée des étudiants (IABD, GL) et de leurs notes CC/Examen"],
            ["Affecte", "Le gestionnaire de scolarité / responsable pédagogique et indirectement les étudiants"],
            ["Il en résulte", "Des doublons de matricules, des erreurs de calcul pondéré et des pertes de temps"],
            ["Une solution réussie permettrait de", "Centraliser les dossiers, garantir l'intégrité SQLite et automatiser moyennes et sauvegardes"],
        ],
        col_widths=[5.2, 11.6],
    )
    add_styled_table(
        doc,
        ["Rubrique (Geoffrey Moore)", "Formulation"],
        [
            ["Pour", "Le gestionnaire de scolarité / administrateur pédagogique B3 (IABD & GL)"],
            ["Qui", "Est confronté aux erreurs, doublons et lourdeurs des tableurs classiques"],
            ["Nom du produit", "GestÉtudiants B3 est une application locale à interface HTML/CSS moderne"],
            ["Qui permet", "De gérer étudiants, filières, UE, notes (50 % CC / 50 % Examen) et résultats"],
            ["À la différence de", "La gestion papier ou des fichiers Excel sans contraintes d'intégrité"],
            ["Notre produit", "Impose les matricules uniques 1–100, recalcule instantanément les moyennes et sauvegarde la BD SQLite."],
        ],
        col_widths=[5.2, 11.6],
    )

    doc.add_heading("1.4 Utilisateurs concernés, solution envisagée et faisabilité", level=2)
    doc.add_paragraph(
        "Un unique acteur opérationnel utilise directement le système : le gestionnaire de scolarité "
        "(ou administrateur pédagogique). Aucun rôle secondaire superflu n'a été inventé. La solution "
        "retenue repose sur un serveur local Python (bibliothèque standard) couplé à une base SQLite 3 "
        "et à une interface minimaliste HTML/CSS/JavaScript accessible localement sans Internet."
    )
    add_styled_table(
        doc,
        ["Axe", "Analyse", "Verdict"],
        [
            ["Faisabilité technique", "Python stdlib + SQLite + HTML/CSS/JS : technologies matures, sans dépendance externe, démarrage en moins d'une seconde.", "Faisable"],
            ["Faisabilité organisationnelle", "Six rubriques claires (Tableau de bord, Étudiants, Filières, UE, Notes, Paramètres) ; prise en main immédiate.", "Faisable"],
            ["Faisabilité économique", "Coût de licence nul (100 % open source / natif). Fonctionne sur tout ordinateur standard.", "Rentable"],
            ["Périmètre inclus", "CRUD étudiants (matricule 1–100), filières IABD/GL, 4 UE communes, notes CC/Examen (/20), moyennes, classement, bulletins, exports CSV/TXT, sauvegarde/restauration.", "Inclus v1.0"],
            ["Limites / Hors périmètre", "Authentification multi-utilisateurs, accès réseau multi-postes, gestion des absences/emplois du temps, portail étudiant distant.", "Exclu v1.0"],
        ],
        col_widths=[3.6, 10.6, 2.6],
    )

    # ===================== ÉTAPE 2 =====================
    doc.add_heading("2. Analyse fonctionnelle ou modèle d'analyse (Activité 2)", level=1)
    doc.add_paragraph(
        "Selon Gestion_de_projetsv1.pdf (p. 5), l'analyse répond à la question « QUOI ? » (ce que le "
        "système doit faire), indépendamment des détails d'implémentation technique."
    )

    doc.add_heading("2.1 Acteur et techniques de recueil des besoins", level=2)
    doc.add_paragraph(
        "Acteur : Gestionnaire de scolarité / Administrateur pédagogique (fréquence : quotidienne en période "
        "d'inscriptions et d'évaluations ; niveau informatique : utilisateur standard). Techniques de recueil "
        "du support (p. 13–14) mobilisées :"
    )
    add_bullets(doc, [
        "Interview structurée (avec l'étudiante porteuse du projet) : a permis d'arrêter formellement la plage des matricules (1 à 100 inclus), le barème /20, les deux évaluations (50 % CC / 50 % Examen), les coefficients initiaux et les choix esthétiques minimalistes.",
        "Analyse de l'existant : examen des limites des feuilles et tableurs manuels (doublons, erreurs hors barème, formules cassées).",
        "Brainstorming : identification et regroupement des fonctionnalités essentielles en 6 rubriques cohérentes.",
    ])
    doc.add_paragraph(
        "Les techniques du questionnaire et de l'observation in situ n'ont pas été retenues car le "
        "projet cible un seul opérateur pédagogique dans un cadre académique monoposte."
    )

    doc.add_heading("2.2 Besoins fonctionnels (norme IEEE830-1998) et non fonctionnels", level=2)
    add_styled_table(
        doc,
        ["ID", "Domaine", "Exigence (claire, non ambiguë, vérifiable, identifiable — IEEE830-1998)"],
        [
            ["BF01", "Étudiants", "Le système permet d'ajouter un étudiant avec matricule entier unique (1 à 100), nom, sexe et filière."],
            ["BF02", "Étudiants", "Le système permet de modifier un étudiant existant tout en garantissant l'unicité et la plage 1–100."],
            ["BF03", "Étudiants", "Le système permet de supprimer un étudiant après confirmation explicite (cascade sur ses notes)."],
            ["BF04", "Étudiants", "Le système permet de rechercher un étudiant (matricule ou nom) et de filtrer par filière (IABD/GL)."],
            ["BF05", "Filières", "Le système gère les deux filières IABD et GL (consultation, ajout, modification, suppression protégée)."],
            ["BF06", "UE", "Le système gère les 4 UE communes (GP, Mathématiques, Réseaux, Programmation) et leurs coefficients."],
            ["BF07", "Notes", "Le système permet d'enregistrer et modifier les notes CC et Examen (/20) par étudiant et par UE."],
            ["BF08", "Calculs", "Le système calcule automatiquement la moyenne UE (50 % CC + 50 % Examen) et la moyenne générale pondérée."],
            ["BF09", "Résultats", "Le système affiche le classement général filtrable, le bulletin individuel et permet l'export CSV / TXT."],
            ["BF10", "Pilotage", "Le système affiche un tableau de bord synthétique (total, IABD, GL, UE, moyennes, réussite, Top 5)."],
            ["BF11", "Sécurité", "Le système assure la sauvegarde à chaud, le téléchargement et la restauration vérifiée de SQLite."],
        ],
        col_widths=[1.4, 2.4, 13.0],
    )
    add_styled_table(
        doc,
        ["Catégorie", "Exigence non fonctionnelle"],
        [
            ["Facilité d'utilisation", "Design minimaliste, espaces généreux, palette douce, messages d'erreur clairs en français."],
            ["Sécurité / Intégrité", "Contraintes SQLite (UNIQUE, CHECK 1–100, CHECK 0–20, FOREIGN KEY), requêtes SQL paramétrées."],
            ["Fiabilité", "Triple validation (interface JS, modèle Python, contraintes SQLite) ; zéro donnée uniquement en mémoire."],
            ["Rapidité", "Démarrage local instantané (< 1 s), index SQLite sur les colonnes de recherche et de jointure."],
            ["Maintenabilité", "Architecture modulaire séparant données, modèles, contrôleurs, API HTTP et interface HTML/CSS/JS."],
            ["Sauvegarde", "Cliché transactionnel via sqlite3.backup() et vérification PRAGMA integrity_check avant restauration."],
        ],
        col_widths=[3.8, 13.0],
    )

    doc.add_heading("2.3 Règles de gestion validées", level=2)
    add_styled_table(
        doc,
        ["Code", "Règle métier"],
        [
            ["RG01", "Deux filières initiales : IABD et GL. Les unités d'enseignement sont communes aux deux filières."],
            ["RG02", "Le matricule est exclusivement un nombre entier compris entre 1 et 100 inclus (aucun 0, négatif, décimal ou > 100)."],
            ["RG03", "Chaque matricule est unique : deux étudiants ne peuvent jamais partager le même matricule."],
            ["RG04", "Les champs matricule, nom, sexe et filière sont obligatoires."],
            ["RG05", "Le sexe accepte uniquement les valeurs « Masculin » ou « Féminin »."],
            ["RG06", "Un couple (étudiant, UE) possède au plus une fiche de notes (CC et Examen)."],
            ["RG07", "Chaque note est un nombre réel compris entre 0 et 20 inclus."],
            ["RG08", "Moyenne UE = 0,50 × note_cc + 0,50 × note_examen lorsque les deux notes sont renseignées (sinon « En attente »)."],
            ["RG09", "Une UE est « Validée » si moyenne UE >= 10/20, « Non validée » si < 10/20."],
            ["RG10", "Coefficients initiaux (modifiables) : Gestion de projet (2), Mathématiques (3), Réseaux (3), Programmation (4) — total 12."],
            ["RG11", "Moyenne générale pondérée = ∑(moyenne_ue × coeff_ue) / ∑(coeff_ue) sur les UE complètes."],
            ["RG12", "Décision : « Admis(e) » (4/4 évaluées et moy >= 10), « Ajourné(e) » (< 10), « Partiel » sinon. Mentions : TB >=16, B >=14, AB >=12, Passable >=10, Insuffisant <10 (complément hors support)."],
        ],
        col_widths=[1.6, 15.2],
    )

    doc.add_heading("2.4 Modélisation par cas d'utilisation UML", level=2)
    add_figure(doc, "cas_utilisation/use_case_global.png", "Figure 2 : Diagramme de cas d'utilisation UML global", 15.8)

    doc.add_heading("Fiches descriptives des principaux cas d'utilisation (format du cours, p. 20–21)", level=3)
    add_styled_table(
        doc,
        ["Cas / Sommaire", "Préconditions", "Scénario nominal (Acteur ↔ Système)", "Alternatifs / Erreurs & Postconditions"],
        [
            ["CU01 : Ajouter un étudiant\nActeur : Gestionnaire\nv1.0 — 30/12/2026", "Application lancée, base SQLite disponible, filières IABD/GL présentes.", "1. A ouvre Étudiants > Ajouter.\n2. A saisit matricule (1–100), nom, sexe, filière.\n3. S valide en JS puis en Python (Etudiant.valider()).\n4. S insère en SQLite.\n5. S rafraîchit le tableau.", "A1 : matricule = 0, négatif, décimal ou > 100 → message explicite.\nA2 : doublon → HTTP 400.\nPost : étudiant persisté en BD."],
            ["CU02 : Modifier / Supprimer un étudiant\nActeur : Gestionnaire", "Étudiant existant sélectionné.", "Modif. : modale pré-remplie → validation → UPDATE.\nSuppr. : clic corbeille → confirmation modale → DELETE (cascade notes).", "A1 : annulation dans la confirmation → aucune suppression.\nPost : intégrité SQLite préservée."],
            ["CU03 : Enregistrer une note\nActeur : Gestionnaire", "Étudiant et UE existants.", "1. A choisit l'onglet Par étudiant ou Par UE.\n2. A saisit CC et/ou Examen.\n3. S contrôle [0 ; 20] puis UPSERT.\n4. S recalcule moyenne UE, statut et moyenne générale.", "A1 : note hors [0 ; 20] ou non numérique → refus explicite.\nPost : moyennes instantanément à jour."],
            ["CU04 : Consulter résultats & exporter\nActeur : Gestionnaire", "Au moins un étudiant inscrit.", "1. A ouvre Notes > Classement ou Bulletin.\n2. S calcule rang, moyenne pondérée, mention et décision.\n3. A exporte en CSV (Excel) ou .txt.", "A1 : UE incomplètes → statut « Partiel ».\nPost : fichier téléchargé sans erreur."],
            ["CU05 : Sauvegarder / Restaurer la BD\nActeur : Gestionnaire", "Base gestion_etudiants.db active.", "Sauvegarde : sqlite3.backup() horodaté dans backups/.\nRestauration : contrôle PRAGMA integrity_check, copie .before_restore, remplacement.", "A1 : sauvegarde corrompue ou incompatible → restauration bloquée.\nPost : base saine."],
        ],
        col_widths=[3.4, 2.7, 5.8, 4.9],
        font_size=8.1,
    )

    doc.add_heading("2.5 User Stories (INVEST), comparaison Use Case / User Story et Product Backlog (Scrum)", level=2)
    doc.add_paragraph(
        "Conformément au cours (p. 21–27), les besoins sont formulés en User Stories respectant les "
        "propriétés INVEST (Indépendante, Négociable, Valuable, Estimée, Suffisamment petite, Testable) "
        "et complétées par des critères d'acceptation (Étant donné / Quand / Alors)."
    )
    add_styled_table(
        doc,
        ["Critère (cours p. 27)", "User Story", "Cas d'utilisation (Use Case)"],
        [
            ["Nature", "Brève description orientée valeur utilisateur", "Séquence d'actions entre acteurs et système"],
            ["Format", "Court, collaboratif, orienté discussion", "Écrit riche (pré/postconditions, scénarios)"],
            ["Usage principal", "Backlog, estimation et planification Scrum", "Spécification globale et vue d'ensemble UML"],
            ["Tests", "Inclut directement les tests d'acceptation", "Ne contient pas intrinsèquement les cas de test"],
        ],
        col_widths=[3.8, 6.5, 6.5],
    )
    add_styled_table(
        doc,
        ["ID", "User Story (En tant que / Je veux / Afin de)", "Test d'acceptation (Étant donné / Quand / Alors)", "MoSCoW", "Pts", "Sprint"],
        [
            ["US01", "En tant que gestionnaire, je veux ajouter un étudiant afin de constituer la liste.", "Étant donné le matricule libre 15, quand j'ajoute Alice (IABD), alors elle est persistée en BD.", "M", "3", "S1"],
            ["US02", "En tant que gestionnaire, je veux bloquer tout matricule hors 1–100 ou doublon.", "Quand je saisis 0, -5, 12.5, 101 ou un matricule existant, alors l'API retourne HTTP 400.", "M", "2", "S1"],
            ["US03", "En tant que gestionnaire, je veux modifier ou supprimer un étudiant avec confirmation.", "Si je clique Annuler, l'étudiant reste ; si je confirme, il est supprimé avec ses notes.", "M", "3", "S1"],
            ["US04", "En tant que gestionnaire, je veux rechercher (nom/matricule) et filtrer par filière.", "Quand je filtre sur GL, seuls les étudiants GL s'affichent.", "M", "2", "S1"],
            ["US05", "En tant que gestionnaire, je veux gérer les filières IABD/GL et les 4 UE communes.", "Quand je passe le coeff. de PROG à 10, alors la moyenne générale d'Amina augmente.", "M", "3", "S1"],
            ["US06", "En tant que gestionnaire, je veux saisir/modifier CC et Examen (/20).", "Pour CC=14 et Exam=16, la moyenne UE calculée est 15,00 (Validée).", "M", "5", "S2"],
            ["US07", "En tant que gestionnaire, je veux consulter classement et bulletin individuel.", "Pour GP(15×2), MATH(12×3), RES(14×3), PROG(17×4), la moyenne est 14,67 (Bien).", "M", "5", "S2"],
            ["US08", "En tant que gestionnaire, je veux un tableau de bord récapitulatif.", "À l'ouverture, les 4 KPI (Total, IABD, GL, UE) et performances par UE s'affichent.", "S", "3", "S3"],
            ["US09", "En tant que gestionnaire, je veux sauvegarder et restaurer la base SQLite.", "Un fichier .db est créé et restaurable ; un fichier invalide est refusé.", "M", "3", "S3"],
            ["US10", "En tant que gestionnaire, je veux exporter classement (CSV) et bulletin (TXT).", "Le téléchargement retourne HTTP 200 avec UTF-8 BOM lisible dans Excel.", "C", "2", "S3"],
            ["US11", "En tant qu'admin, je veux des comptes utilisateurs multi-postes en réseau.", "Hors périmètre v1.0 (backlog d'évolution future).", "W", "13", "—"],
        ],
        col_widths=[1.0, 4.7, 6.9, 1.5, 0.9, 1.1],
        font_size=8.0,
    )

    doc.add_heading("Plan de release et Sprint zéro (cours, p. 44–47)", level=3)
    add_styled_table(
        doc,
        ["Phase", "Contenu principal", "Charge estimée (points)"],
        [
            ["Sprint 0", "Vision produit, choix d'architecture, schéma BD, maquettes minimalistes, backlog priorisé.", "Cadrage"],
            ["Sprint 1", "US01 à US05 — Référentiels, étudiants, recherche/filtre, règle matricule 1–100.", "13 pts"],
            ["Sprint 2", "US06 et US07 — Saisie des notes CC/Examen, moyennes pondérées, bulletins & classement.", "10 pts"],
            ["Sprint 3", "US08 à US10 — Tableau de bord, sauvegardes SQLite, exports CSV/TXT et tests finaux.", "8 pts"],
            ["Release v1.0", "Livraison complète (31 pts réalisés), documentation, guide utilisateur et dépôt GitHub.", "Total : 31 pts"],
        ],
        col_widths=[2.6, 11.2, 3.0],
    )

    # ===================== ÉTAPE 3 =====================
    doc.add_heading("3. Conception ou modèle de conception (Activité 3)", level=1)
    doc.add_paragraph(
        "D'après Gestion_de_projetsv1.pdf (p. 5–7), la conception répond au « COMMENT ? » sur deux "
        "niveaux : conception générale (architecture, base de données, choix technologiques) et "
        "conception détaillée (classes, interactions, maquettes d'écrans)."
    )

    doc.add_heading("3.1 Conception de la base de données (complément Merise hors support)", level=2)
    add_figure(doc, "mcd/mcd_merise.png", "Figure 3 : Modèle Conceptuel de Données (MCD — Merise, hors support)", 15.8)
    add_figure(doc, "mld/mld_relationnel.png", "Figure 4 : Modèle Logique de Données (MLD) et schéma relationnel SQLite", 15.8)

    doc.add_heading("Dictionnaire des données", level=3)
    add_styled_table(
        doc,
        ["Table", "Colonne", "Type SQLite", "Contraintes", "Description"],
        [
            ["filieres", "id_filiere", "INTEGER", "PK AUTOINCREMENT", "Identifiant interne"],
            ["filieres", "code", "TEXT", "NOT NULL UNIQUE", "Code court (IABD, GL)"],
            ["filieres", "libelle", "TEXT", "NOT NULL", "Libellé complet"],
            ["filieres", "description", "TEXT", "DEFAULT ''", "Présentation optionnelle"],
            ["etudiants", "id_etudiant", "INTEGER", "PK AUTOINCREMENT", "Identifiant interne (stabilité FK)"],
            ["etudiants", "matricule", "INTEGER", "UNIQUE CHECK (1..100)", "Matricule métier unique de 1 à 100"],
            ["etudiants", "nom", "TEXT", "NOT NULL", "Nom complet de l'étudiant"],
            ["etudiants", "sexe", "TEXT", "CHECK ('Masculin'/'Féminin')", "Sexe"],
            ["etudiants", "id_filiere", "INTEGER", "FK filieres (RESTRICT)", "Filière d'inscription"],
            ["etudiants", "date_creation", "TEXT", "DEFAULT datetime", "Horodatage d'inscription"],
            ["ues", "id_ue", "INTEGER", "PK AUTOINCREMENT", "Identifiant interne"],
            ["ues", "code", "TEXT", "NOT NULL UNIQUE", "GP, MATH, RES, PROG"],
            ["ues", "intitule", "TEXT", "NOT NULL UNIQUE", "Intitulé officiel de l'UE"],
            ["ues", "coefficient", "REAL", "NOT NULL CHECK (>0)", "Coefficient pondérateur"],
            ["notes", "id_note", "INTEGER", "PK AUTOINCREMENT", "Identifiant de la fiche note"],
            ["notes", "id_etudiant", "INTEGER", "FK etudiants (CASCADE)", "Étudiant évalué"],
            ["notes", "id_ue", "INTEGER", "FK ues (RESTRICT)", "UE évaluée"],
            ["notes", "note_cc", "REAL", "NULL ou [0..20]", "Contrôle continu (50 %)"],
            ["notes", "note_examen", "REAL", "NULL ou [0..20]", "Examen final (50 %)"],
            ["notes", "date_modification", "TEXT", "DEFAULT datetime", "Dernière mise à jour"],
        ],
        col_widths=[2.1, 2.8, 2.1, 4.4, 5.4],
        font_size=8.1,
    )

    doc.add_heading("3.2 Diagrammes UML détaillés (compléments hors support)", level=2)
    add_figure(doc, "classes/diagramme_classes.png", "Figure 5 : Diagramme de classes UML et architecture en couches", 15.8)
    add_figure(doc, "sequences/seq_ajouter_etudiant.png", "Figure 6 : Diagramme de séquence — Ajout d'un étudiant (matricule 1–100 unique)", 15.2)
    add_figure(doc, "sequences/seq_enregistrer_note.png", "Figure 7 : Diagramme de séquence — Enregistrement d'une note et calcul automatique", 15.2)
    add_figure(doc, "activites/act_calcul_moyenne.png", "Figure 8 : Diagramme d'activités — Calcul de moyenne et décision académique", 13.6)

    doc.add_heading("3.3 Conception des interfaces et charte graphique", level=2)
    doc.add_paragraph(
        "La direction artistique adopte un style minimaliste et universitaire : fond blanc cassé (#F7F6F2), "
        "surfaces secondaires gris très clair (#EFEFE9), accent vert sauge (#6B8E71), éléments secondaires "
        "beige doux (#EAE1D3) et textes gris foncé (#2F3437), avec coins légèrement arrondis, espacements "
        "généreux et tableaux épurés sans bordures verticales épaisses."
    )
    add_figure(doc, "maquettes/maquettes_interfaces.png", "Figure 9 : Maquettes fonctionnelles (wireframes) des 6 rubriques", 15.8)

    # ===================== ÉTAPE 4 =====================
    doc.add_heading("4. Réalisation technique (Activité 4)", level=1)
    doc.add_paragraph(
        "Conformément au support (p. 7), la réalisation technique regroupe la conception physique, "
        "la programmation, les tests unitaires et d'intégration, ainsi que la préparation de la documentation."
    )

    doc.add_heading("4.1 Choix technologiques (complément hors support)", level=2)
    add_styled_table(
        doc,
        ["Couche", "Technologie retenue", "Justification"],
        [
            ["Interface utilisateur", "HTML5 / CSS3 / JavaScript natif", "Rendu minimaliste moderne, palette douce maîtrisée au pixel près, zéro dépendance lourde à télécharger."],
            ["Serveur local / API", "Python 3.12 (http.server, json, csv)", "Bibliothèque standard uniquement : démarrage instantané (< 1 s), API REST JSON propre et maintenable."],
            ["Base de données", "SQLite 3", "Base relationnelle embarquée, transactions ACID, contraintes CHECK/UNIQUE/FOREIGN KEY et API backup intégrée."],
            ["Tests", "unittest + tests HTTP en direct", "Validation unitaire, CRUD, migration de schéma, calculs pondérés et contrôle API réel."],
        ],
        col_widths=[3.6, 5.2, 8.0],
    )

    doc.add_heading("4.2 Endpoints de l'API locale (application/web_server.py)", level=2)
    add_styled_table(
        doc,
        ["Méthode", "Route", "Fonction"],
        [
            ["GET", "/api/meta, /api/dashboard", "Règles de gestion actives et statistiques globales du tableau de bord."],
            ["GET / POST / PUT / DELETE", "/api/etudiants, /api/etudiants/<id>", "CRUD complet, recherche nom/matricule et filtre par filière."],
            ["GET / POST / PUT / DELETE", "/api/filieres, /api/filieres/<id>", "Gestion des filières IABD et GL (suppression protégée)."],
            ["GET / POST / PUT / DELETE", "/api/ues, /api/ues/<id>", "Gestion des 4 UE communes et recalcul dynamique des moyennes."],
            ["GET / POST / DELETE", "/api/notes, /api/notes/ue/<id>, /api/bulletin/<id>", "Saisie UPSERT CC/Examen, grille UE et relevé individuel."],
            ["GET", "/api/classement, /api/export/*", "Classement général, export CSV (Excel) et relevé .txt."],
            ["GET / POST", "/api/backups, /api/backups/restore", "Sauvegarde à chaud, téléchargement et restauration vérifiée."],
        ],
        col_widths=[4.4, 5.4, 7.0],
        font_size=8.2,
    )

    doc.add_heading("4.3 Captures d'écran de l'application réelle", level=2)
    add_figure(doc, "captures/01_tableau_de_bord.png", "Figure 10 : Capture réelle — Tableau de bord", 15.6)
    add_figure(doc, "captures/02_gestion_etudiants.png", "Figure 11 : Capture réelle — Gestion des étudiants", 15.6)
    add_figure(doc, "captures/03_gestion_filieres.png", "Figure 12 : Capture réelle — Filières (IABD & GL)", 15.2)
    add_figure(doc, "captures/04_gestion_ues.png", "Figure 13 : Capture réelle — Unités d'enseignement", 15.2)
    add_figure(doc, "captures/05_gestion_notes_etudiant.png", "Figure 14 : Capture réelle — Notes (Par étudiant & Bulletin)", 15.4)
    add_figure(doc, "captures/05b_gestion_notes_ue.png", "Figure 15 : Capture réelle — Notes (Par UE)", 15.4)
    add_figure(doc, "captures/06_resultats_classement.png", "Figure 16 : Capture réelle — Notes (Classement général)", 15.4)
    add_figure(doc, "captures/07_parametres_sauvegardes.png", "Figure 17 : Capture réelle — Paramètres et sauvegardes SQLite", 15.4)

    doc.add_heading("4.4 Tests réalisés et résultats vérifiés", level=2)
    add_styled_table(
        doc,
        ["Fichier / Vérification", "Tests couverts", "Type"],
        [
            ["tests/test_models_validation.py", "Matricules 1..100 valides ; rejet de 0, -5, 101, 150, 1001, décimaux, texte ; bornes notes [0 ; 20] ; coefficients > 0.", "Unitaire / Validation"],
            ["tests/test_calcul_moyennes.py", "Moyenne UE 50/50, seuil 10/20, moyenne pondérée (coeff. 2/3/3/4), UE partielles, mentions.", "Unitaire / Calcul"],
            ["tests/test_crud_operations.py", "CRUD complet, rejet doublon et hors bornes 1–100, recherche/filtre, cascade notes, protection filière/UE.", "CRUD / Intégrité"],
            ["tests/test_integration.py", "Jeu démo persistant, migration sécurisée matricules > 100, recalcul dynamique, export CSV, sauvegarde/restauration.", "Intégration"],
            ["Test HTTP live (web_server.py)", "Vérification HTTP 200 de tous les assets/routes/exports et HTTP 400 pour 0, -5, 101, 12.5 et doublon 1.", "API / Bout-en-bout"],
        ],
        col_widths=[5.0, 8.6, 3.2],
        font_size=8.2,
    )
    add_callout(doc, "Trace réelle d'exécution des 20 tests automatisés", load_test_summary(), fill_hex="F4F5F7")

    # ===================== ÉTAPE 5 =====================
    doc.add_heading("5. Mise en place et exploitation (Activité 5)", level=1)
    doc.add_paragraph(
        "L'activité de mise en place assure le passage vers l'exploitation (p. 7 du cours). "
        "Grâce au choix d'un serveur local Python stdlib + HTML/CSS/JS, le déploiement est immédiat :"
    )
    add_bullets(doc, [
        "Prérequis : Python 3.10+ et un navigateur moderne (Chrome, Edge, Firefox) — zéro paquet pip requis pour exécuter l'application.",
        "Initialisation & migration automatique : au lancement, database/gestion_etudiants.db est créée ou migrée automatiquement (une sauvegarde horodatée préalable est placée dans database/backups/ avant toute reconstruction de schéma).",
        "Lancement : exécuter python application\\main.py depuis le dossier projet_gestion_etudiants (ouverture automatique sur http://127.0.0.1:8765).",
        "Sauvegarde et restauration : depuis l'onglet « Paramètres », création de clichés SQLite cohérents à chaud, téléchargement externe et restauration contrôlée par PRAGMA integrity_check avec copie .before_restore.",
        "Livrables associés : guide_utilisateur.docx, documentation_technique.md, README.md.",
    ])

    # ===================== ÉTAPE 6 =====================
    doc.add_heading("6. Évaluation post-implantation (Activité 6)", level=1)
    doc.add_paragraph(
        "Conformément à Gestion_de_projetsv1.pdf (p. 7–8), l'évaluation post-implantation analyse "
        "le projet selon deux axes : le processus et le fonctionnement."
    )
    add_styled_table(
        doc,
        ["Objectif initial", "Statut réel", "Preuve / Observation"],
        [
            ["Suivre les 6 activités du cours et Scrum", "Atteint", "Rapport complet aligné sur Gestion_de_projetsv1.pdf + Backlog MoSCoW + User Stories INVEST."],
            ["Gérer les étudiants (matricules uniques 1 à 100)", "Atteint", "Triple validation JS/Python/SQLite + migration des 5 matricules > 100 sans perte de notes."],
            ["Gérer IABD, GL et les 4 UE communes", "Atteint", "CRUD complet, coefficients modifiables, recalcul automatique testé."],
            ["Gérer les notes CC (50 %) & Examen (50 %) /20", "Atteint", "Saisie par étudiant et par UE + bornes [0 ; 20] contrôlées."],
            ["Calculer moyennes, classements, bulletins et exports", "Atteint", "Exports CSV UTF-8 BOM et TXT vérifiés (HTTP 200)."],
            ["Interface minimaliste moderne (blanc cassé / vert sauge)", "Atteint", "HTML/CSS/JS épuré illustré par 8 captures réelles."],
            ["Sauvegarde et restauration SQLite", "Atteint", "API backup à chaud + PRAGMA integrity_check testés."],
        ],
        col_widths=[5.8, 2.5, 8.5],
        font_size=8.3,
    )
    doc.add_heading("Évaluation du processus et du fonctionnement", level=2)
    add_bullets(doc, [
        "Processus : la démarche itérative a permis d'intégrer proprement le changement d'exigence sur les matricules (passage vers 1–100) ainsi que la refonte graphique sans jamais réécrire ni casser la logique métier.",
        "Difficultés rencontrées : un premier prototype Tkinter/ttk jugé trop classique a été remplacé ; une tentative intermédiaire avec Flet Desktop a été ralentie par le téléchargement lourd du client Flutter v1.2.2 (~archive GitHub). Le passage à HTML/CSS/JS + serveur Python stdlib a résolu instantanément ce blocage tout en offrant un rendu visuel supérieur.",
        "Transparence sur l'exécutable : le fichier dist/GestEtudiantsB3.exe présent dans le dépôt correspond à une ancienne archive Tkinter ; la version active et recommandée est lancée par python application\\main.py.",
        "Limites et améliorations futures : ajout d'une authentification multi-rôles, gestion multi-semestres et multi-années, génération directe de bulletins PDF officiels avec logo de l'établissement, et migration éventuelle vers PostgreSQL pour un usage multi-postes en réseau.",
    ])

    # ===================== CONCLUSION, BIBLIOGRAPHIE & ANNEXES =====================
    doc.add_heading("Conclusion générale et perspectives", level=1)
    doc.add_paragraph(
        "Le projet « GestÉtudiants B3 » démontre comment l'application rigoureuse des six activités "
        "de développement logiciel et des pratiques Agile/Scrum du support Gestion_de_projetsv1.pdf "
        "aboutit à une application concrète, fiable et agréable à utiliser. La séparation nette entre "
        "la persistance SQLite, la logique métier Python et la couche présentation HTML/CSS/JS a "
        "garanti une grande adaptabilité face aux évolutions fonctionnelles (matricules 1–100) et "
        "ergonomiques (design minimaliste). Les perspectives identifiées constituent une feuille de "
        "route réaliste pour une future version 2.0."
    )

    doc.add_heading("Bibliographie et sources", level=1)
    add_bullets(doc, [
        "Yacoub, S. (Hiver 2020). Projet dirigé : Scrum, pour la gestion de projet (Gestion_de_projetsv1.pdf). Département d'informatique, Collège Lionel-Groulx, cours 420-KBE-LG. [Document de référence obligatoire]",
        "Messager Rota, V. (2011). Gestion de projet agile (3e éd.). Eyrolles. [Cité dans le support de cours]",
        "Aubrey, C. (2011). Scrum : le guide pratique de la méthode agile la plus populaire. Dunod. [Cité dans le support de cours]",
        "Roques, P. UML 2 par la pratique : Étude de cas et exercices corrigés. Eyrolles. [Cité dans le support de cours]",
        "Documentation Python 3.12 (http.server, sqlite3, unittest) : https://docs.python.org/3.12/",
        "Documentation SQLite : https://www.sqlite.org/docs.html",
    ])

    doc.add_heading("Annexes", level=1)
    doc.add_heading("Annexe A — Journal de migration des matricules existants (préservation intégrale des 40 notes)", level=2)
    add_styled_table(
        doc,
        ["Ancien matricule", "Nouveau matricule [1..100]", "Étudiant", "Filière", "Notes conservées"],
        [
            ["101", "3", "Kévin Ndjock", "GL", "4 / 4 UE préservées"],
            ["102", "4", "Nadia Ouedraogo", "IABD", "4 / 4 UE préservées"],
            ["150", "5", "Thomas Leroy", "GL", "4 / 4 UE préservées"],
            ["204", "6", "Fatou Ndiaye", "IABD", "4 / 4 UE préservées"],
            ["1001", "7", "David Uwimana", "GL", "4 / 4 UE préservées"],
        ],
        col_widths=[3.2, 4.0, 3.8, 2.2, 3.6],
    )

    doc.add_heading("Annexe B — Extraits de code clés (validation matricule 1–100 & calcul pondéré)", level=2)
    add_callout(
        doc,
        "application/models/etudiant.py — valider_matricule()",
        "def valider_matricule(valeur):\n"
        "    if isinstance(valeur, (bool, float)):\n"
        "        raise ValueError('Le matricule doit être un entier entre 1 et 100.')\n"
        "    texte = str(valeur).strip()\n"
        "    if not texte or texte.startswith('-') or '.' in texte or ',' in texte or not texte.isdigit():\n"
        "        raise ValueError('Le matricule doit être un entier entre 1 et 100.')\n"
        "    num = int(texte)\n"
        "    if num < 1 or num > 100:\n"
        "        raise ValueError(f'Le matricule doit être compris entre 1 et 100 inclus (saisi : {num}).')\n"
        "    return num",
        fill_hex="F8F7F3",
    )
    add_callout(
        doc,
        "application/models/note.py — calculer_moyenne_ue() & calculer_moyenne_generale()",
        "def calculer_moyenne_ue(note_cc, note_examen, poids_cc=0.50, poids_examen=0.50):\n"
        "    if note_cc is None or note_examen is None:\n"
        "        return None\n"
        "    return round(note_cc * poids_cc + note_examen * poids_examen, 2)\n\n"
        "def calculer_moyenne_generale(paires_moyenne_coeff):\n"
        "    sp = sum(m * c for m, c in paires_moyenne_coeff if m is not None and c > 0)\n"
        "    sc = sum(c for m, c in paires_moyenne_coeff if m is not None and c > 0)\n"
        "    return round(sp / sc, 2) if sc else None",
        fill_hex="F8F7F3",
    )

    doc.add_heading("Annexe C — Arborescence du projet", level=2)
    add_callout(
        doc,
        "https://github.com/uwayezuben/gestion-etudiants-b3",
        "projet_gestion_etudiants/\n"
        "├── application/ (main.py, config.py, web_server.py, web/, database/, models/, controllers/)\n"
        "├── tests/ (validation 1–100, calculs, CRUD, migration, intégration)\n"
        "├── diagrammes/ (cas_utilisation/, classes/, sequences/, activites/, mcd/, mld/, maquettes/, captures/)\n"
        "├── documentation/ (rapport_projet.docx, rapport_projet.pdf, guide_utilisateur.docx, documentation_technique.md, test_results.txt)\n"
        "├── database/ (gestion_etudiants.db + backups/)\n"
        "├── scripts/ (generate_diagrams.py, capture_web_screenshots.py, generate_reports.py)\n"
        "├── README.md\n"
        "└── requirements.txt",
        fill_hex="F8F7F3",
    )

    out = DOC_DIR / "rapport_projet.docx"
    doc.save(out)
    print("OK:", out)
    return out


if __name__ == "__main__":
    generate_guide_utilisateur()
    generate_rapport_projet()

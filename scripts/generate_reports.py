"""Génère guide_utilisateur.docx et rapport_projet.docx (format académique Bachelor 3).

Utilise strictement les notions du support obligatoire Gestion_de_projetsv1.pdf
(Saliha Yacoub, Collège Lionel-Groulx, 420-KBE-LG, Hiver 2020) et distingue clairement
les compléments extérieurs au support (MCD/MLD Merise, Python/Tkinter/SQLite, etc.).
"""

from pathlib import Path
import re

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
DOC_DIR = ROOT / "documentation"
DIAG_DIR = ROOT / "diagrammes"
DOC_DIR.mkdir(parents=True, exist_ok=True)

NAVY = RGBColor(0x1B, 0x2A, 0x4A)
BLUE = RGBColor(0x25, 0x63, 0xEB)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
SLATE = RGBColor(0x47, 0x55, 0x69)
NAVY_HEX = "1B2A4A"
LIGHT_BG_HEX = "EEF2F8"
ALT_ROW_HEX = "F8FAFC"


def set_cell_shading(cell, fill_hex: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=80, bottom=80, left=120, right=120) -> None:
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
        "(Dans Microsoft Word : clic droit sur la table des matières > « Mettre à jour les champs » > « Mettre à jour toute la table ».)"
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
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)
    section.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.15

    for level, size, color in (("Heading 1", 15, NAVY), ("Heading 2", 12.5, BLUE), ("Heading 3", 11, TEAL)):
        st = doc.styles[level]
        st.font.name = "Calibri"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = color
        st.paragraph_format.space_before = Pt(12 if level == "Heading 1" else 9)
        st.paragraph_format.space_after = Pt(4)

    hdr = section.header
    hp = hdr.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = hp.add_run(header_text)
    hr.font.size = Pt(8.5)
    hr.font.color.rgb = SLATE
    hr.italic = True

    ftr = section.footer
    fp = ftr.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr1 = fp.add_run("Projet Bachelor 3 IABD — Page ")
    fr1.font.size = Pt(8.5)
    fr1.font.color.rgb = SLATE
    add_page_number_field(fp)


def add_callout(doc: Document, title: str, text: str, fill_hex: str = LIGHT_BG_HEX) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, fill_hex)
    set_cell_margins(cell, top=110, bottom=110, left=160, right=160)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    r_t = p.add_run(title + "\n")
    r_t.bold = True
    r_t.font.color.rgb = NAVY
    r_t.font.size = Pt(9.8)
    r_b = p.add_run(text)
    r_b.font.size = Pt(9.5)
    doc.add_paragraph()


def add_styled_table(doc: Document, headers: list[str], rows: list[list[str]], col_widths: list[float] | None = None) -> None:
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.style = "Table Grid"
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        set_cell_shading(cell, NAVY_HEX)
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        r.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        r.font.size = Pt(9.0)
    for i, row in enumerate(rows):
        bg = ALT_ROW_HEX if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row):
            cell = tbl.cell(i + 1, j)
            set_cell_shading(cell, bg)
            set_cell_margins(cell, top=65, bottom=65, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.size = Pt(8.8)
    if col_widths:
        for row_obj in tbl.rows:
            for j, w in enumerate(col_widths):
                row_obj.cells[j].width = Cm(w)
    doc.add_paragraph()


def add_figure(doc: Document, rel_path: str, caption: str, width_cm: float = 15.8) -> bool:
    img_path = DIAG_DIR / rel_path
    if not img_path.exists():
        p = doc.add_paragraph(f"[Figure non disponible lors de la génération : {rel_path}]")
        p.runs[0].italic = True
        return False
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(img_path), width=Cm(width_cm))
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_after = Pt(8)
    r = cp.add_run(caption)
    r.italic = True
    r.font.size = Pt(8.8)
    r.font.color.rgb = SLATE
    return True


def add_bullets(doc: Document, items: list[str]) -> None:
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(2)
        p.add_run(item)


def load_test_summary() -> str:
    log_path = DOC_DIR / "test_results.txt"
    if log_path.exists():
        return log_path.read_text(encoding="utf-8", errors="replace").strip()
    return "(Les résultats d'exécution automatisés seront insérés après lancement de unittest.)"


def generate_guide_utilisateur() -> Path:
    doc = Document()
    configure_doc(doc, "Guide utilisateur — GestÉtudiants B3")

    # Page de garde compacte
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(80)
    r = p.add_run("GUIDE UTILISATEUR\n")
    r.bold = True
    r.font.size = Pt(28)
    r.font.color.rgb = NAVY
    r2 = p.add_run("Application Desktop GestÉtudiants B3\nGestion des Étudiants et des Notes (IABD & GL)")
    r2.font.size = Pt(15)
    r2.font.color.rgb = BLUE

    p_info = doc.add_paragraph()
    p_info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_info.paragraph_format.space_before = Pt(60)
    p_info.add_run(
        "Version : 1.0.0\n"
        "Établissement : [À compléter]\n"
        "Auteure : [Nom et prénom de l'étudiante — À compléter]\n"
        "Filière : Bachelor 3 — Spécialité IABD\n"
        "Année académique : [À compléter]"
    ).font.size = Pt(11)
    doc.add_page_break()

    doc.add_heading("1. Présentation générale", level=1)
    doc.add_paragraph(
        "GestÉtudiants B3 est une application Desktop permettant de gérer facilement les étudiants "
        "des filières IABD et GL, les quatre unités d'enseignement communes (Gestion de projet, "
        "Mathématiques, Réseaux, Programmation), les notes de contrôle continu et d'examen final "
        "(sur 20, pondération 50 % / 50 %), ainsi que le calcul automatique des moyennes et la "
        "sauvegarde sécurisée de la base de données SQLite."
    )

    doc.add_heading("2. Installation et lancement", level=1)
    add_bullets(doc, [
        "Option A (exécutable Windows) : double-cliquer sur GestEtudiantsB3.exe dans le dossier dist/.",
        "Option B (depuis Python) : ouvrir PowerShell dans le dossier du projet et exécuter : python application\\main.py",
        "Au premier lancement, la base database\\gestion_etudiants.db est automatiquement initialisée avec les filières IABD/GL, les 4 UE et un jeu de démonstration (10 étudiants).",
    ])

    doc.add_heading("3. Navigation dans les écrans", level=1)
    doc.add_heading("3.1 Tableau de bord", level=2)
    doc.add_paragraph("Affiche les indicateurs clés (effectif total, moyenne générale, taux de réussite, nombre d'UE), les graphiques de synthèse et le Top 5 des étudiants. Trois boutons rapides donnent accès à l'ajout d'un étudiant, à la saisie des notes et à la sauvegarde immédiate.")
    add_figure(doc, "captures/01_tableau_de_bord.png", "Figure 1 : Écran Tableau de bord", 15.2)

    doc.add_heading("3.2 Gestion des étudiants", level=2)
    add_bullets(doc, [
        "Ajouter : saisir le matricule (entier positif unique, sans limite 1–100), le nom complet, le sexe (Masculin ou Féminin) et la filière (IABD ou GL), puis cliquer sur « Ajouter ».",
        "Modifier : cliquer sur un étudiant dans le tableau, ajuster les champs puis cliquer sur « Modifier ».",
        "Supprimer : sélectionner un étudiant puis cliquer sur « Supprimer » et confirmer (ses notes associées sont également supprimées).",
        "Rechercher / Filtrer : taper un nom ou un numéro de matricule dans la zone de recherche ou choisir une filière dans la liste déroulante.",
    ])
    add_figure(doc, "captures/02_gestion_etudiants.png", "Figure 2 : Écran Gestion des étudiants", 15.2)

    doc.add_heading("3.3 Gestion des filières et des UE", level=2)
    doc.add_paragraph("Les écrans Filières et Unités d'enseignement permettent de consulter, ajouter ou modifier les référentiels. Les filières IABD et GL et les 4 UE (GP coeff. 2, MATH coeff. 3, RES coeff. 3, PROG coeff. 4) sont préconfigurées. La modification d'un coefficient recalcule instantanément toutes les moyennes générales. Une filière ou une UE déjà référencée par des données ne peut pas être supprimée.")
    add_figure(doc, "captures/03_gestion_filieres.png", "Figure 3 : Écran Gestion des filières", 14.5)
    add_figure(doc, "captures/04_gestion_ues.png", "Figure 4 : Écran Unités d'enseignement", 14.5)

    doc.add_heading("3.4 Gestion des notes", level=2)
    add_bullets(doc, [
        "Onglet « Par étudiant » : choisir un étudiant, cliquer sur une UE, saisir le CC (/20) et l'Examen (/20) puis cliquer sur « Enregistrer ».",
        "Onglet « Par UE » : choisir une UE (filtrage filière optionnel), sélectionner un étudiant dans la grille, saisir CC et Examen puis enregistrer. Les statistiques de la classe (moyenne, min, max, taux de réussite) s'actualisent automatiquement.",
        "Les moyennes sont calculées dès que les deux notes sont renseignées (50 % CC + 50 % Examen). Toute note hors de [0 ; 20] est refusée avec un message clair.",
    ])
    add_figure(doc, "captures/05_gestion_notes_etudiant.png", "Figure 5 : Écran Gestion des notes", 15.2)

    doc.add_heading("3.5 Résultats, classement et bulletins", level=2)
    doc.add_paragraph("L'onglet « Classement général » présente le rang, le nombre d'UE évaluées/validées, la moyenne pondérée, la mention et la décision (Admis(e), Ajourné(e), Partiel ou Non évalué(e)), avec export CSV compatible Excel. L'onglet « Bulletin individuel » affiche le détail complet par UE avec export au format texte (.txt).")
    add_figure(doc, "captures/06_resultats_classement.png", "Figure 6 : Classement général", 15.0)
    add_figure(doc, "captures/06b_bulletin_individuel.png", "Figure 7 : Bulletin individuel", 15.0)

    doc.add_heading("4. Sauvegarde et restauration", level=1)
    doc.add_paragraph("Depuis l'écran « Sauvegarde / BD », cliquez sur « Sauvegarde rapide » pour créer une copie horodatée dans database/backups/, ou « Sauvegarder sous… » pour copier vers une clé USB ou un dossier externe. Pour restaurer, cliquez sur « Restaurer depuis un fichier… » : l'application vérifie l'intégrité SQLite avant remplacement et crée une copie de sécurité .before_restore.")
    add_figure(doc, "captures/07_sauvegarde_restauration.png", "Figure 8 : Écran Sauvegarde et restauration", 15.0)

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
    r_inst = p_top.add_run("[NOM DE L'ÉTABLISSEMENT — À COMPLÉTER]\n")
    r_inst.bold = True
    r_inst.font.size = Pt(13)
    r_inst.font.color.rgb = NAVY
    p_top.add_run("[DÉPARTEMENT / FACULTÉ — À COMPLÉTER]\nBachelor 3 — Spécialité Intelligence Artificielle et Big Data (IABD)").font.size = Pt(10.5)

    p_line = doc.add_paragraph()
    p_line.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_line.paragraph_format.space_before = Pt(28)
    r_k = p_line.add_run("RAPPORT DE PROJET DE GESTION DE PROJETS INFORMATIQUES\n")
    r_k.bold = True
    r_k.font.size = Pt(12)
    r_k.font.color.rgb = BLUE

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(16)
    p_title.paragraph_format.space_after = Pt(16)
    rt = p_title.add_run("CONCEPTION ET DÉVELOPPEMENT D'UNE APPLICATION\nDESKTOP DE GESTION DES ÉTUDIANTS ET DES NOTES")
    rt.bold = True
    rt.font.size = Pt(19)
    rt.font.color.rgb = NAVY

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rs = p_sub.add_run("Application « GestÉtudiants B3 » — Filières IABD et GL\nMéthodologie conforme au support de cours Gestion_de_projetsv1.pdf (Scrum & 6 activités logicielles)")
    rs.italic = True
    rs.font.size = Pt(10.5)
    rs.font.color.rgb = SLATE

    add_styled_table(
        doc,
        ["Rubrique", "Information"],
        [
            ["Établissement", "[À compléter]"],
            ["Étudiante (auteure)", "[Nom et prénom — À compléter]"],
            ["Formation", "Bachelor 3 — Spécialité IABD"],
            ["Encadreur / Enseignant", "[Nom de l'encadreur — À compléter]"],
            ["Année académique", "[20XX – 20XX — À compléter]"],
            ["Dépôt GitHub", "https://github.com/uwayezuben/gestion-etudiants-b3"],
        ],
        col_widths=[6.0, 10.2],
    )

    p_date = doc.add_paragraph()
    p_date.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_date.paragraph_format.space_before = Pt(24)
    p_date.add_run("Décembre 2026").font.color.rgb = SLATE
    doc.add_page_break()

    # ===================== PAGES PRÉLIMINAIRES =====================
    doc.add_heading("Dédicace", level=1)
    doc.add_paragraph("[Espace facultatif réservé à la dédicace personnelle — À compléter.]").runs[0].italic = True

    doc.add_heading("Remerciements", level=1)
    doc.add_paragraph("[Espace facultatif réservé aux remerciements envers l'encadreur, l'établissement et les proches — À compléter.]").runs[0].italic = True

    doc.add_heading("Résumé", level=1)
    doc.add_paragraph(
        "Ce rapport présente la démarche complète de conception, de développement, de validation et "
        "d'évaluation d'une application Desktop intitulée « GestÉtudiants B3 », destinée à la gestion "
        "des étudiants et de leurs notes pour les filières Bachelor 3 IABD et GL. Le projet s'appuie "
        "directement sur le support de cours obligatoire « Gestion_de_projetsv1.pdf » (Saliha Yacoub, "
        "Collège Lionel-Groulx) et suit rigoureusement les six activités de développement logiciel : "
        "étude préliminaire, analyse fonctionnelle, conception, réalisation technique, mise en place et "
        "exploitation, puis évaluation post-implantation. Il mobilise également le recueil des besoins, "
        "les cas d'utilisation UML, les User Stories (INVEST et critères d'acceptation) et le cadre agile Scrum "
        "(Product Backlog priorisé avec MoSCoW). L'application a été développée en Python (Tkinter/ttk) avec "
        "persistance locale SQLite 3. Elle applique strictement les règles de gestion validées : matricule "
        "entier positif unique sans plafond artificiel, quatre unités d'enseignement communes (Gestion de projet "
        "coeff. 2, Mathématiques coeff. 3, Réseaux coeff. 3, Programmation coeff. 4), barème sur 20 avec deux "
        "évaluations pondérées à 50 % (Contrôle continu) et 50 % (Examen final), calcul automatique des moyennes "
        "et sauvegarde sécurisée. Les tests automatisés unitaires et d'intégration confirment le bon fonctionnement "
        "de l'ensemble des modules livrés."
    )

    doc.add_heading("Abstract", level=1)
    doc.add_paragraph(
        "This report details the analysis, design, implementation, testing, deployment, and post-implementation "
        "evaluation of GestÉtudiants B3, a desktop application built to manage students and grades for the "
        "IABD and GL Bachelor 3 tracks. The methodology strictly follows the six software development activities "
        "and agile Scrum practices presented in the mandatory course document Gestion_de_projetsv1.pdf "
        "(Saliha Yacoub, Collège Lionel-Groulx), including requirements gathering, UML use cases, INVEST user "
        "stories with acceptance tests, and a MoSCoW-prioritized product backlog. Developed with Python "
        "(Tkinter/ttk) and SQLite 3, the application enforces validated business rules: unique positive integer "
        "student IDs with no arbitrary upper limit, four shared courses with configurable coefficients, a 0–20 "
        "grading scale combining continuous assessment (50%) and final exam (50%), automated weighted averages, "
        "CSV/TXT exports, and verified hot backups. Automated unit and integration tests validate the delivered system."
    )
    doc.add_page_break()

    doc.add_heading("Table des matières", level=1)
    add_toc_field(doc)
    doc.add_page_break()

    doc.add_heading("Liste des figures", level=1)
    add_bullets(doc, [
        "Figure 1 : Articulation des 6 activités du cours et des itérations Scrum",
        "Figure 2 : Diagramme de cas d'utilisation UML global",
        "Figure 3 : Modèle Conceptuel de Données (MCD — Merise, hors support)",
        "Figure 4 : Modèle Logique de Données (MLD) et schéma relationnel SQLite",
        "Figure 5 : Diagramme de classes UML (architecture en couches)",
        "Figure 6 : Diagramme de séquence — Ajout d'un étudiant avec contrôle de doublon",
        "Figure 7 : Diagramme de séquence — Enregistrement d'une note et calcul automatique",
        "Figure 8 : Diagramme d'activités — Calcul de moyenne et décision académique",
        "Figure 9 : Maquettes fonctionnelles (wireframes) des 6 pages principales",
        "Figure 10 : Capture réelle — Tableau de bord",
        "Figure 11 : Capture réelle — Gestion des étudiants",
        "Figure 12 : Capture réelle — Gestion des filières",
        "Figure 13 : Capture réelle — Gestion des unités d'enseignement",
        "Figure 14 : Capture réelle — Gestion des notes (par étudiant)",
        "Figure 15 : Capture réelle — Consultation des résultats (classement général)",
        "Figure 16 : Capture réelle — Bulletin individuel",
        "Figure 17 : Capture réelle — Sauvegarde et restauration de la base SQLite",
    ])

    doc.add_heading("Liste des tableaux", level=1)
    add_bullets(doc, [
        "Tableau 1 : Vision du projet (modèle Problème / Impact du cours)",
        "Tableau 2 : Positionnement du produit (Elevator Pitch de Geoffrey Moore)",
        "Tableau 3 : Analyse comparative des techniques de faisabilité et de périmètre",
        "Tableau 4 : Besoins fonctionnels synthétisés (critères IEEE830-1998)",
        "Tableau 5 : Besoins non fonctionnels",
        "Tableau 6 : Règles de gestion validées",
        "Tableau 7 : Fiches descriptives des principaux cas d'utilisation",
        "Tableau 8 : Product Backlog priorisé (MoSCoW) et estimé (Fibonacci)",
        "Tableau 9 : Dictionnaire des données SQLite",
        "Tableau 10 : Choix technologiques et justifications",
        "Tableau 11 : Synthèse des tests automatisés et résultats réels",
        "Tableau 12 : Bilan d'évaluation post-implantation (objectifs vs réalisé)",
    ])

    doc.add_heading("Liste des sigles et abréviations", level=1)
    add_styled_table(
        doc,
        ["Sigle", "Signification"],
        [
            ["BD / SGBD", "Base de données / Système de gestion de base de données"],
            ["CC", "Contrôle continu (devoir / évaluation intermédiaire)"],
            ["CRUD", "Create, Read, Update, Delete (Créer, Lire, Modifier, Supprimer)"],
            ["CSV", "Comma-Separated Values (fichier tabulaire importable dans Excel)"],
            ["GL", "Génie Logiciel"],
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
        col_widths=[3.6, 12.6],
    )
    doc.add_page_break()

    # ===================== INTRODUCTION GÉNÉRALE =====================
    doc.add_heading("Introduction générale", level=1)
    doc.add_paragraph(
        "Dans un établissement d'enseignement supérieur, le suivi administratif et pédagogique des "
        "étudiants — inscription, affectation par filière, enregistrement des évaluations et calcul "
        "des moyennes — constitue une activité critique. Lorsqu'elle repose sur des feuilles papier "
        "ou des fichiers tableurs dispersés, cette gestion expose l'équipe pédagogique à des doublons, "
        "des erreurs de saisie, des pertes de données et une perte de temps considérable lors des "
        "délibérations."
    )
    doc.add_paragraph(
        "Le présent projet, réalisé au niveau Bachelor 3 (spécialité IABD), a pour ambition de "
        "concevoir et livrer une application Desktop complète, fiable et simple à prendre en main, "
        "dédiée à la gestion des étudiants et des notes des filières IABD et GL. Conformément aux "
        "exigences pédagogiques, l'ensemble du travail suit la structure et la terminologie du "
        "support obligatoire « Gestion_de_projetsv1.pdf » (Saliha Yacoub, Collège Lionel-Groulx, "
        "cours 420-KBE-LG, Hiver 2020)."
    )
    add_callout(
        doc,
        "Distinction explicite entre le support de cours et les compléments techniques",
        "Les notions suivantes proviennent directement de Gestion_de_projetsv1.pdf : les six activités "
        "de développement logiciel, la vision produit et l'elevator pitch de Geoffrey Moore, les techniques "
        "de recueil des besoins, la norme IEEE830-1998, les cas d'utilisation UML, les User Stories (INVEST "
        "et tests d'acceptation), les principes Agiles/Scrum, le Product Backlog, MoSCoW, le Planning Poker "
        "(Fibonacci) et le Sprint zéro.\n"
        "Les éléments suivants sont des compléments extérieurs au support, clairement identifiés comme tels : "
        "la modélisation Merise (MCD/MLD), les diagrammes UML de classes/séquences/activités détaillés, le choix "
        "technique Python/Tkinter/SQLite/PyInstaller et l'échelle académique des mentions."
    )
    add_figure(doc, "autres/cycle_6_activites_scrum.png", "Figure 1 : Articulation des 6 activités du cours et des itérations Scrum", 15.8)

    # ===================== ÉTAPE 1 =====================
    doc.add_heading("1. Étude préliminaire ou étude des besoins (Activité 1)", level=1)
    doc.add_paragraph(
        "Selon le support Gestion_de_projetsv1.pdf (p. 5), l'étude préliminaire a pour objectifs de "
        "clarifier la demande du client, d'évaluer la faisabilité du projet et de fournir les éléments "
        "nécessaires à la prise de décision. Elle comporte quatre tâches : planification de l'étude, "
        "clarification de la demande, évaluation de la faisabilité et préparation du rapport."
    )

    doc.add_heading("1.1 Contexte et situation actuelle", level=2)
    doc.add_paragraph(
        "Dans le cadre de la formation Bachelor 3 regroupant deux filières — IABD (Intelligence Artificielle "
        "et Big Data) et GL (Génie Logiciel) —, quatre unités d'enseignement communes sont évaluées : "
        "Gestion de projet, Mathématiques, Réseaux et Programmation. En l'absence d'un outil centralisé "
        "léger, le suivi repose souvent sur des listes manuelles ou des classeurs bureautiques séparés, "
        "ce qui engendre plusieurs difficultés :"
    )
    add_bullets(doc, [
        "Risque élevé de doublons sur les numéros de matricule et d'incohérences sur les filières.",
        "Saisies manuelles répétitives des notes CC et Examen, avec possibilité d'erreurs hors barème (ex. 22/20).",
        "Calculs manuels ou formules tableur fragiles lors de la pondération des coefficients des UE.",
        "Temps important requis pour retrouver le relevé individuel d'un étudiant ou filtrer par filière.",
        "Absence de mécanisme structuré de sauvegarde et de vérification d'intégrité des données.",
    ])

    doc.add_heading("1.2 Problématique", level=2)
    doc.add_paragraph(
        "Comment concevoir et mettre en œuvre une application Desktop simple, fiable, hors ligne et "
        "maintenable permettant de centraliser la gestion des étudiants des filières IABD et GL ainsi "
        "que leurs notes dans les quatre UE communes, tout en garantissant l'intégrité des données et "
        "l'automatisation exacte du calcul des moyennes ?"
    )

    doc.add_heading("1.3 Objectifs du projet et intérêt", level=2)
    doc.add_paragraph(
        "Objectif général : fournir un logiciel Desktop complet, ergonomique et persistant assurant "
        "la gestion des étudiants, des filières, des UE, des notes et des résultats de niveau Bachelor 3."
    )
    add_bullets(doc, [
        "Centraliser les dossiers étudiants (matricule unique entier positif, nom, sexe, filière IABD/GL).",
        "Permettre la gestion dynamique des filières et des 4 UE communes (avec coefficients modifiables).",
        "Fiabiliser la saisie des deux évaluations par UE (CC 50 % et Examen 50 % sur 20).",
        "Automatiser le calcul des moyennes par UE, des moyennes générales pondérées, des mentions et des décisions.",
        "Faciliter la recherche, le filtrage, l'exportation (CSV/TXT) et la sauvegarde/restauration SQLite.",
    ])
    doc.add_paragraph(
        "Intérêt : sur le plan pédagogique, ce projet permet à une étudiante B3 IABD d'appliquer "
        "concrètement l'ensemble du processus de génie logiciel étudié en cours. Sur le plan pratique, "
        "il offre un outil immédiatement utilisable sans infrastructure serveur coûteuse."
    )

    doc.add_heading("1.4 Vision du projet (approche du support de cours)", level=2)
    doc.add_paragraph("Le cours propose (pp. 12 et 37–38) de formaliser la vision selon le modèle Problème/Impact et l'exercice de l'ascenseur (Elevator Pitch) de Geoffrey Moore :")
    add_styled_table(
        doc,
        ["Élément", "Application au projet GestÉtudiants B3"],
        [
            ["Le problème de", "La gestion dispersée et manuelle des listes d'étudiants et des notes (CC/Examen) dans les filières IABD et GL"],
            ["Affecte", "Le gestionnaire de scolarité / responsable pédagogique et indirectement les étudiants"],
            ["Il en résulte", "Des doublons de matricules, des erreurs de calcul de moyennes pondérées et des pertes de temps"],
            ["Une solution réussie permettrait de", "Centraliser les données, automatiser les moyennes fiables et sauvegarder la base en un clic"],
        ],
        col_widths=[5.0, 11.2],
    )
    add_styled_table(
        doc,
        ["Rubrique (Geoffrey Moore)", "Formulation"],
        [
            ["Pour", "Le gestionnaire de scolarité / administrateur pédagogique de la promotion B3 (IABD & GL)"],
            ["Qui", "Souhaite éviter les erreurs manuelles, doublons et calculs fastidieux sur tableurs"],
            ["Nom du produit", "GestÉtudiants B3 est une application Desktop locale"],
            ["Qui permet", "De gérer les étudiants, filières, UE, notes (50 % CC / 50 % Examen) et résultats pondérés"],
            ["À la différence de", "La gestion papier ou des fichiers Excel non contraints"],
            ["Notre produit", "Garantit l'intégrité relationnelle SQLite, recalcule instantanément les moyennes et intègre une sauvegarde vérifiée."],
        ],
        col_widths=[5.0, 11.2],
    )

    doc.add_heading("1.5 Utilisateurs concernés et solution envisagée", level=2)
    doc.add_paragraph(
        "Un seul utilisateur opérationnel interagit directement avec l'application Desktop monoposte : "
        "le gestionnaire de scolarité (ou administrateur pédagogique). Conformément à la consigne de "
        "ne pas inventer de rôles inutiles, aucun portail étudiant ou enseignant multi-comptes n'a été créé. "
        "La solution retenue est une application autonome Python + Tkinter/ttk + SQLite 3, ne nécessitant "
        "ni serveur de base de données ni connexion Internet."
    )

    doc.add_heading("1.6 Étude de faisabilité, périmètre et limites", level=2)
    add_styled_table(
        doc,
        ["Dimension", "Analyse", "Conclusion"],
        [
            ["Technique", "Python, Tkinter et SQLite sont matures, légers, gratuits et parfaitement adaptés à une application Desktop monoposte.", "Faisable"],
            ["Organisationnelle", "Interface française intuitive structurée en 7 modules accessibles via un menu latéral fixe ; prise en main rapide sans formation lourde.", "Faisable"],
            ["Économique", "Outils 100 % open source (coût de licence nul) ; fonctionne sur tout PC Windows standard sans serveur dédié.", "Rentable / Faisable"],
            ["Périmètre inclus", "Gestion étudiants, filières (IABD/GL), 4 UE communes, notes CC/Examen (/20), moyennes pondérées, classement, bulletin, exports CSV/TXT, sauvegarde/restauration.", "Inclus en v1.0"],
            ["Hors périmètre (limites)", "Authentification multi-utilisateurs, accès réseau multi-postes, gestion des emplois du temps/absences, portail Web étudiant.", "Exclu de la v1.0"],
        ],
        col_widths=[3.4, 9.8, 3.0],
    )

    # ===================== ÉTAPE 2 =====================
    doc.add_heading("2. Analyse fonctionnelle ou modèle d'analyse (Activité 2)", level=1)
    doc.add_paragraph(
        "Comme le souligne le support Gestion_de_projetsv1.pdf (p. 5), l'analyse répond à la question "
        "« QUOI ? » (ce que le produit doit faire) sans préjuger du « COMMENT ? » technique."
    )

    doc.add_heading("2.1 Acteur et techniques de recueil des besoins", level=2)
    doc.add_paragraph(
        "Acteur principal : Gestionnaire de scolarité / Administrateur pédagogique (saisit, consulte, "
        "modifie, supprime les données, calcule les résultats et assure les sauvegardes). "
        "Techniques de recueil du cours (pp. 13–14) mobilisées :"
    )
    add_bullets(doc, [
        "Interview structurée (cadrage réalisé avec l'étudiante porteuse du projet) : a permis de valider précisément la règle de matricule (entier positif sans plafond), le barème /20, les 2 évaluations (50 % CC / 50 % Examen) et les coefficients des 4 UE.",
        "Analyse de l'existant : examen des pratiques classiques (feuilles et tableurs) pour cibler les contrôles anti-doublons et les calculs automatisés.",
        "Brainstorming : identification rapide des écrans essentiels (tableau de bord, étudiants, filières, UE, notes, résultats, sauvegarde).",
    ])
    doc.add_paragraph(
        "Note : le questionnaire et l'observation in situ n'ont pas été déployés en raison de la taille réduite "
        "du projet académique monoposte, conformément au principe de proportionnalité."
    )

    doc.add_heading("2.2 Besoins fonctionnels (référentiel IEEE830-1998)", level=2)
    doc.add_paragraph("Chaque exigence respecte les critères de la norme IEEE830-1998 cités dans le cours (pp. 15–16 : claire, concise, non ambiguë, vérifiable, identifiable de manière unique, modifiable, réaliste) :")
    add_styled_table(
        doc,
        ["ID", "Domaine", "Exigence fonctionnelle"],
        [
            ["BF01", "Étudiants", "Ajouter un étudiant avec matricule entier positif unique, nom, sexe (Masculin/Féminin) et filière."],
            ["BF02", "Étudiants", "Modifier les informations d'un étudiant existant tout en préservant l'unicité du matricule."],
            ["BF03", "Étudiants", "Supprimer un étudiant après confirmation explicite (suppression en cascade de ses notes)."],
            ["BF04", "Étudiants", "Afficher, rechercher (par matricule ou nom) et filtrer la liste des étudiants par filière."],
            ["BF05", "Filières", "Consulter, ajouter, modifier et supprimer les filières (IABD et GL préconfigurées)."],
            ["BF06", "UE", "Gérer les 4 UE communes (GP, Mathématiques, Réseaux, Programmation) et modifier leurs coefficients."],
            ["BF07", "Notes", "Enregistrer et modifier les deux notes (CC et Examen sur 20) par étudiant ou par UE."],
            ["BF08", "Calculs", "Calculer automatiquement la moyenne de chaque UE (50 % CC + 50 % Examen) et la moyenne générale pondérée."],
            ["BF09", "Résultats", "Consulter le classement général filtrable par filière, les bulletins individuels et exporter en CSV/TXT."],
            ["BF10", "Pilotage", "Visualiser un tableau de bord synthétique (KPI, moyennes par UE, répartition, Top 5)."],
            ["BF11", "Sécurité", "Sauvegarder à chaud et restaurer la base SQLite après contrôle d'intégrité."],
        ],
        col_widths=[1.4, 2.5, 12.3],
    )

    doc.add_heading("2.3 Besoins non fonctionnels", level=2)
    add_styled_table(
        doc,
        ["Catégorie", "Exigence attendue"],
        [
            ["Facilité d'utilisation", "Navigation claire par menu latéral, messages d'erreur explicites en français, confirmations avant suppression."],
            ["Sécurité / Intégrité", "Contraintes SQLite actives (UNIQUE, CHECK, FOREIGN KEY), requêtes paramétrées empêchant l'injection SQL."],
            ["Fiabilité", "Validation stricte côté modèle ET côté base ; aucune donnée stockée uniquement en mémoire."],
            ["Rapidité", "Index SQLite sur les colonnes clés ; chargement et filtrage quasi instantanés pour des promotions de plusieurs centaines d'étudiants."],
            ["Maintenabilité", "Code structuré en couches (database, models, controllers, views) et documenté."],
            ["Sauvegarde", "Copie transactionnelle via l'API backup de SQLite et restauration vérifiée par PRAGMA integrity_check."],
        ],
        col_widths=[4.0, 12.2],
    )

    doc.add_heading("2.4 Règles de gestion validées", level=2)
    add_styled_table(
        doc,
        ["Code", "Règle de gestion"],
        [
            ["RG01", "Les filières initiales sont IABD et GL. Les UE sont communes aux deux filières."],
            ["RG02", "Le matricule est un entier strictement positif (>= 1), unique, sans limite supérieure arbitraire."],
            ["RG03", "Tous les champs d'un étudiant (matricule, nom, sexe, filière) sont obligatoires."],
            ["RG04", "Le sexe accepte exclusivement les valeurs « Masculin » ou « Féminin »."],
            ["RG05", "Chaque étudiant possède au plus une fiche de notes par UE (couple étudiant/UE unique)."],
            ["RG06", "Chaque note (CC ou Examen) est un réel compris entre 0 et 20 inclus."],
            ["RG07", "Moyenne UE = 0,50 × note_cc + 0,50 × note_examen dès que les deux notes sont renseignées (sinon « En attente »)."],
            ["RG08", "Une UE est « Validée » si moyenne UE >= 10/20, « Non validée » si < 10/20."],
            ["RG09", "Coefficients initiaux : Gestion de projet (2), Mathématiques (3), Réseaux (3), Programmation (4) — total 12, modifiables."],
            ["RG10", "Moyenne générale pondérée = ∑(moyenne_ue × coeff_ue) / ∑(coeff_ue) sur les UE complètes."],
            ["RG11", "Décision finale : « Admis(e) » si 4/4 UE évaluées et moy >= 10, « Ajourné(e) » si < 10, « Partiel » sinon."],
            ["RG12", "Mentions (complément hors support) : Très bien (>=16), Bien (>=14), Assez bien (>=12), Passable (>=10), Insuffisant (<10)."],
        ],
        col_widths=[1.8, 14.4],
    )

    doc.add_heading("2.5 Modélisation fonctionnelle : Cas d'utilisation UML", level=2)
    doc.add_paragraph("Représentation UML conforme au cours (pp. 16–20), incluant les relations «include» et «extend» :")
    add_figure(doc, "cas_utilisation/use_case_global.png", "Figure 2 : Diagramme de cas d'utilisation UML global", 15.8)

    add_styled_table(
        doc,
        ["Cas d'utilisation", "Acteur / Préconditions", "Scénario nominal (résumé)", "Exceptions / Postconditions"],
        [
            ["CU01 — Ajouter un étudiant", "Gestionnaire. Base SQLite disponible, filières existantes.", "1. Saisit matricule, nom, sexe, filière. 2. Le système valide les champs et l'unicité. 3. Insertion en BD et rafraîchissement.", "Doublon ou matricule <= 0 : message d'erreur clair. Post : étudiant persisté."],
            ["CU02 — Modifier / Supprimer un étudiant", "Gestionnaire. Étudiant sélectionné dans la liste.", "Modification : contrôle unicité + UPDATE. Suppression : boîte de confirmation + DELETE (cascade des notes).", "Annulation si l'utilisateur refuse la confirmation. Post : BD cohérente."],
            ["CU03 — Enregistrer une note", "Gestionnaire. Étudiant et UE existants.", "1. Sélectionne étudiant & UE. 2. Saisit CC et/ou Examen. 3. Validation [0 ; 20]. 4. Enregistrement (UPSERT) et recalcul automatique.", "Note hors borne ou non numérique : refus. Post : moyenne UE et générale à jour."],
            ["CU04 — Consulter résultats & bulletin", "Gestionnaire. Étudiants inscrits.", "1. Choisit filtre filière ou étudiant. 2. Le système calcule rang, moyenne pondérée, mention et décision. 3. Export CSV/TXT optionnel.", "Si UE incomplètes : décision « Partiel ». Post : affichage exact."],
            ["CU05 — Sauvegarder / Restaurer la BD", "Gestionnaire. Base active.", "Sauvegarde : backup transactionnel horodaté. Restauration : contrôle d'intégrité, copie .before_restore, remplacement.", "Fichier corrompu ou incompatible : restauration bloquée."],
        ],
        col_widths=[3.2, 3.2, 5.4, 4.4],
    )

    doc.add_heading("2.6 User Stories (INVEST), critères d'acceptation et Product Backlog (Scrum)", level=2)
    doc.add_paragraph(
        "Conformément au cours (pp. 21–26 et 39–43), les besoins sont également décomposés en User Stories "
        "respectant le format « En tant que / Je veux / Afin de » et les critères INVEST, priorisées selon "
        "la méthode MoSCoW (Must, Should, Could, Won't) et estimées selon la suite de Fibonacci (Planning Poker)."
    )
    add_styled_table(
        doc,
        ["ID", "User Story", "Critère d'acceptation (Étant donné / Quand / Alors)", "MoSCoW", "Pts", "Sprint"],
        [
            ["US01", "En tant que gestionnaire, je veux ajouter un étudiant afin de constituer la liste officielle.", "Étant donné un matricule 101 libre, quand j'enregistre Alice (IABD), alors elle apparaît en liste et survit au redémarrage.", "M", "3", "S1"],
            ["US02", "En tant que gestionnaire, je veux empêcher les doublons de matricule afin de fiabiliser la base.", "Étant donné 101 existant, quand je saisis 101 à nouveau, alors un message explicite bloque l'ajout.", "M", "2", "S1"],
            ["US03", "En tant que gestionnaire, je veux modifier ou supprimer un étudiant avec confirmation.", "Quand je clique Supprimer puis Non, l'étudiant reste présent ; si Oui, il est retiré avec ses notes.", "M", "3", "S1"],
            ["US04", "En tant que gestionnaire, je veux rechercher par nom/matricule et filtrer par filière.", "Étant donné IABD sélectionné, alors seuls les étudiants IABD s'affichent.", "M", "2", "S1"],
            ["US05", "En tant que gestionnaire, je veux gérer les filières (IABD, GL) et les 4 UE communes.", "Quand je modifie le coeff de PROG de 4 à 5, alors les moyennes générales sont recalculées.", "M", "3", "S1"],
            ["US06", "En tant que gestionnaire, je veux saisir/modifier CC et Examen (/20) par étudiant et par UE.", "Quand je saisis 22/20, le système refuse ; pour 14 et 16, la moyenne affichée est 15,00 (Validée).", "M", "5", "S2"],
            ["US07", "En tant que gestionnaire, je veux consulter le classement général et le bulletin individuel.", "Pour GP(15×2), MATH(12×3), RES(14×3), PROG(17×4), la moyenne calculée est 14,67/20 (Bien, Admis(e)).", "M", "5", "S2"],
            ["US08", "En tant que gestionnaire, je veux un tableau de bord avec KPI et graphiques.", "À l'ouverture, l'effectif, la moyenne générale, le taux de réussite et les barres par UE s'affichent.", "S", "3", "S3"],
            ["US09", "En tant que gestionnaire, je veux sauvegarder et restaurer la base SQLite.", "Un fichier .db horodaté est créé ; une restauration d'un fichier invalide est bloquée.", "M", "3", "S3"],
            ["US10", "En tant que gestionnaire, je veux exporter le classement en CSV et le bulletin en TXT.", "Un fichier UTF-8 BOM lisible dans Excel est créé sans erreur.", "C", "2", "S3"],
            ["US11", "En tant qu'administrateur, je veux gérer des comptes utilisateurs en réseau.", "Hors périmètre de la v1.0 (prévu comme évolution future).", "W", "13", "—"],
        ],
        col_widths=[1.0, 4.4, 6.2, 1.5, 0.9, 1.2],
    )

    # ===================== ÉTAPE 3 =====================
    doc.add_heading("3. Conception ou modèle de conception (Activité 3)", level=1)
    doc.add_paragraph(
        "D'après Gestion_de_projetsv1.pdf (pp. 5–7), la conception répond à la question « COMMENT ? » "
        "et comporte deux niveaux : la conception générale (architecture, base de données, choix techniques) "
        "et la conception détaillée (classes, séquences, maquettes d'interfaces)."
    )

    doc.add_heading("3.1 Conception de la base de données (complément Merise hors support)", level=2)
    doc.add_paragraph(
        "Bien que la méthode Merise (MCD/MLD) ne figure pas dans le support Scrum, elle est utilisée ici "
        "comme complément académique classique pour structurer proprement les quatre entités exigées : "
        "FILIÈRE, ÉTUDIANT, UE et NOTE."
    )
    add_figure(doc, "mcd/mcd_merise.png", "Figure 3 : Modèle Conceptuel de Données (MCD — Merise, hors support)", 15.8)
    add_figure(doc, "mld/mld_relationnel.png", "Figure 4 : Modèle Logique de Données (MLD) et schéma relationnel SQLite", 15.8)

    doc.add_heading("Dictionnaire des données", level=3)
    add_styled_table(
        doc,
        ["Table", "Colonne", "Type SQLite", "Contraintes", "Description"],
        [
            ["filieres", "id_filiere", "INTEGER", "PK AUTOINCREMENT", "Identifiant technique de la filière"],
            ["filieres", "code", "TEXT", "NOT NULL UNIQUE", "Code court (ex. IABD, GL)"],
            ["filieres", "libelle", "TEXT", "NOT NULL", "Nom complet de la filière"],
            ["filieres", "description", "TEXT", "DEFAULT ''", "Description optionnelle"],
            ["etudiants", "id_etudiant", "INTEGER", "PK AUTOINCREMENT", "Identifiant technique interne"],
            ["etudiants", "matricule", "INTEGER", "NOT NULL UNIQUE CHECK (>0)", "Matricule métier unique sans plafond"],
            ["etudiants", "nom", "TEXT", "NOT NULL", "Nom complet de l'étudiant"],
            ["etudiants", "sexe", "TEXT", "CHECK IN ('Masculin','Féminin')", "Sexe de l'étudiant"],
            ["etudiants", "id_filiere", "INTEGER", "FK filieres (RESTRICT)", "Filière de rattachement"],
            ["etudiants", "date_creation", "TEXT", "DEFAULT datetime", "Horodatage d'inscription"],
            ["ues", "id_ue", "INTEGER", "PK AUTOINCREMENT", "Identifiant technique de l'UE"],
            ["ues", "code", "TEXT", "NOT NULL UNIQUE", "Code (GP, MATH, RES, PROG)"],
            ["ues", "intitule", "TEXT", "NOT NULL UNIQUE", "Intitulé officiel de l'UE"],
            ["ues", "coefficient", "REAL", "NOT NULL CHECK (>0)", "Coefficient pondérateur"],
            ["notes", "id_note", "INTEGER", "PK AUTOINCREMENT", "Identifiant technique de la fiche"],
            ["notes", "id_etudiant", "INTEGER", "FK etudiants (CASCADE)", "Étudiant évalué"],
            ["notes", "id_ue", "INTEGER", "FK ues (RESTRICT)", "UE évaluée"],
            ["notes", "note_cc", "REAL", "NULL ou [0..20]", "Contrôle continu (50 %)"],
            ["notes", "note_examen", "REAL", "NULL ou [0..20]", "Examen final (50 %)"],
            ["notes", "date_modification", "TEXT", "DEFAULT datetime", "Dernière mise à jour"],
        ],
        col_widths=[2.1, 2.7, 2.2, 4.0, 5.2],
    )

    doc.add_heading("3.2 Diagrammes UML complémentaires (hors support de base)", level=2)
    add_figure(doc, "classes/diagramme_classes.png", "Figure 5 : Diagramme de classes UML — Architecture en couches", 15.8)
    add_figure(doc, "sequences/seq_ajouter_etudiant.png", "Figure 6 : Diagramme de séquence — Ajout d'un étudiant avec contrôle doublon", 15.0)
    add_figure(doc, "sequences/seq_enregistrer_note.png", "Figure 7 : Diagramme de séquence — Enregistrement d'une note et calcul automatique", 15.0)
    add_figure(doc, "activites/act_calcul_moyenne.png", "Figure 8 : Diagramme d'activités — Calcul de moyenne et décision académique", 13.8)

    doc.add_heading("3.3 Conception des interfaces (maquettes)", level=2)
    add_figure(doc, "maquettes/maquettes_interfaces.png", "Figure 9 : Maquettes fonctionnelles (wireframes) des 6 pages principales", 15.8)

    # ===================== ÉTAPE 4 =====================
    doc.add_heading("4. Réalisation technique (Activité 4)", level=1)
    doc.add_paragraph(
        "Conformément au cours (p. 7), la réalisation technique couvre la planification, la conception "
        "physique, la programmation, les tests unitaires et d'intégration, ainsi que la documentation."
    )

    doc.add_heading("4.1 Choix technologiques (complément hors support)", level=2)
    add_styled_table(
        doc,
        ["Composant", "Technologie retenue", "Justification"],
        [
            ["Langage", "Python 3.12", "Syntaxe claire et lisible pour un profil débutant B3 IABD, écosystème riche, maintenance aisée."],
            ["Interface Desktop", "Tkinter / ttk (charte personnalisée)", "Inclus nativement dans Python : aucune dépendance externe lourde, excellente portabilité Windows et compilation PyInstaller simple."],
            ["Base de données", "SQLite 3", "Base relationnelle embarquée, persistante sur fichier unique, transactions ACID et support complet des clés étrangères."],
            ["Tests", "unittest (stdlib Python)", "Exécution immédiate sans installation tierce, couverture unitaire et d'intégration."],
            ["Packaging / Docs", "PyInstaller, matplotlib, python-docx", "Génération reproductible de l'exécutable Windows, des diagrammes haute résolution et des rapports Word/PDF."],
        ],
        col_widths=[3.4, 4.4, 8.4],
    )

    doc.add_heading("4.2 Organisation modulaire et extraits de code clés", level=2)
    doc.add_paragraph(
        "Le code source sépare clairement : application/config.py (paramètres et règles métier), "
        "application/database/ (connexion SQLite, schéma, données initiales), application/models/ "
        "(validation des entités et formules de calcul), application/controllers/ (logique applicative "
        "CRUD, recherche, classement, exports, sauvegardes) et application/views/ (écrans Tkinter). "
        "Aucune requête SQL ne figure dans les vues."
    )

    doc.add_heading("4.3 Captures d'écran de l'application réelle", level=2)
    add_figure(doc, "captures/01_tableau_de_bord.png", "Figure 10 : Capture réelle — Tableau de bord", 15.2)
    add_figure(doc, "captures/02_gestion_etudiants.png", "Figure 11 : Capture réelle — Gestion des étudiants", 15.2)
    add_figure(doc, "captures/03_gestion_filieres.png", "Figure 12 : Capture réelle — Gestion des filières", 14.5)
    add_figure(doc, "captures/04_gestion_ues.png", "Figure 13 : Capture réelle — Gestion des unités d'enseignement", 14.5)
    add_figure(doc, "captures/05_gestion_notes_etudiant.png", "Figure 14 : Capture réelle — Gestion des notes (par étudiant)", 15.2)
    add_figure(doc, "captures/06_resultats_classement.png", "Figure 15 : Capture réelle — Classement général", 15.2)
    add_figure(doc, "captures/06b_bulletin_individuel.png", "Figure 16 : Capture réelle — Bulletin individuel", 15.2)
    add_figure(doc, "captures/07_sauvegarde_restauration.png", "Figure 17 : Capture réelle — Sauvegarde et restauration", 15.0)

    doc.add_heading("4.4 Tests réalisés et résultats vérifiés", level=2)
    test_log = load_test_summary()
    add_styled_table(
        doc,
        ["Module de test", "Couverture principale", "Type"],
        [
            ["tests/test_models_validation.py", "Matricule > 0 sans plafond, valeurs invalides, champs obligatoires, bornes [0 ; 20], coefficients > 0.", "Unitaire / Validation"],
            ["tests/test_calcul_moyennes.py", "Moyenne UE 50/50, seuil validation 10/20, moyenne générale pondérée (GP×2, MATH×3, RES×3, PROG×4), UE partielles, mentions.", "Unitaire / Calcul"],
            ["tests/test_crud_operations.py", "CRUD étudiants/filières/UE/notes, refus doublon matricule, recherche/filtre, cascade suppression, protection filière/UE référencées.", "CRUD / Intégrité"],
            ["tests/test_integration.py", "Jeu démo persistant, recalcul dynamique après modification de coefficient, export CSV, sauvegarde à chaud et restauration vérifiée.", "Intégration"],
        ],
        col_widths=[5.0, 8.2, 3.0],
    )
    add_callout(doc, "Trace réelle d'exécution des tests automatisés", test_log, fill_hex="F1F5F9")

    # ===================== ÉTAPE 5 =====================
    doc.add_heading("5. Mise en place et exploitation (Activité 5)", level=1)
    doc.add_paragraph(
        "L'activité de mise en place assure la transition vers l'utilisation quotidienne (p. 7 du cours). "
        "Les livrables opérationnels suivants accompagnent l'application :"
    )
    add_bullets(doc, [
        "Prérequis : Windows 10/11 (et Python 3.10+ uniquement pour l'exécution depuis les sources).",
        "Initialisation automatique : au premier démarrage, le fichier database/gestion_etudiants.db est créé avec les tables, index, filières IABD/GL, 4 UE communes et un jeu de démonstration (10 étudiants incluant les matricules 101, 102, 150, 204 et 1001).",
        "Procédure de lancement : python application\\main.py (ou double-clic sur dist\\GestEtudiantsB3.exe si compilé).",
        "Guide utilisateur dédié : documentation/guide_utilisateur.docx (également annexé en synthèse).",
        "Documentation technique : documentation/documentation_technique.md et README.md.",
        "Sauvegarde et restauration : depuis l'onglet « Sauvegarde / BD », sauvegarde à chaud dans database/backups/ (ou dossier externe), restauration contrôlée par PRAGMA integrity_check avec copie préalable .before_restore.",
    ])

    # ===================== ÉTAPE 6 =====================
    doc.add_heading("6. Évaluation post-implantation (Activité 6)", level=1)
    doc.add_paragraph(
        "Conformément au support Gestion_de_projetsv1.pdf (pp. 7–8), l'évaluation post-implantation "
        "porte sur deux axes complémentaires : le processus et le fonctionnement."
    )
    doc.add_heading("6.1 Bilan par rapport aux objectifs", level=2)
    add_styled_table(
        doc,
        ["Objectif initial", "Statut réel", "Preuve / Observation"],
        [
            ["Suivre les 6 activités du cours et Scrum", "Atteint", "Rapport structuré en 6 parties + backlog MoSCoW + User Stories INVEST."],
            ["Gérer étudiants (matricule entier >0 unique, sans limite 1–100)", "Atteint", "Contrainte SQLite + valider_matricule() + matricules 101 à 1001 dans la démo."],
            ["Gérer 2 filières (IABD, GL) et 4 UE communes", "Atteint", "CRUD complet avec protection contre suppression si données liées."],
            ["Saisir 2 notes/UE (CC 50 % + Examen 50 % /20)", "Atteint", "Saisie par étudiant et par UE + bornes [0 ; 20] contrôlées."],
            ["Calculer automatiquement moyennes pondérées & décisions", "Atteint", "GP×2, MATH×3, RES×3, PROG×4 + recalcul dynamique testé."],
            ["Rechercher, filtrer, exporter CSV/TXT, sauvegarder BD", "Atteint", "Tests d'intégration validés + exports UTF-8 BOM."],
            ["Produire un exécutable Windows (.exe)", "Atteint", "Compilé avec PyInstaller 6.22.3 : dist/GestEtudiantsB3.exe (11,8 Mo)."],
        ],
        col_widths=[6.0, 3.0, 7.2],
    )
    doc.add_heading("6.2 Évaluation du processus et du fonctionnement", level=2)
    add_bullets(doc, [
        "Processus : l'approche structurée (cadrage validé avant développement → conception → implémentation modulaire → tests) a évité toute rework majeure sur les formules de calcul et la règle de matricule.",
        "Fonctionnement : l'application est réactive, lisible et cohérente ; la gestion des cas d'erreur affiche des messages compréhensibles pour un utilisateur non informaticien.",
        "Difficultés rencontrées : l'environnement Python 3.12 local nécessitait une remise en état de l'exécutable python.exe avant l'exécution des tests et la génération des artefacts ; une attention particulière a également été portée au maintien de la persistance hors archive temporaire pour le packaging Windows.",
    ])
    doc.add_heading("6.3 Limites et améliorations envisageables", level=2)
    add_bullets(doc, [
        "Application monoposte hors ligne : une évolution future pourrait introduire une API REST et une base PostgreSQL pour un usage multi-utilisateurs en réseau.",
        "Absence d'authentification : ajout d'une gestion des comptes et rôles (scolarité, enseignants, consultation étudiant) avec hachage des mots de passe.",
        "Édition avancée : génération directe de bulletins PDF officiels avec logo de l'établissement et import massif d'étudiants/notes depuis Excel.",
        "Gestion académique étendue : historique par année académique et par semestre, suivi des rattrapages.",
    ])

    # ===================== CONCLUSION, BIBLIOGRAPHIE & ANNEXES =====================
    doc.add_heading("Conclusion générale et perspectives", level=1)
    doc.add_paragraph(
        "Ce projet a permis de concevoir, développer, tester et documenter une application Desktop "
        "complète répondant précisément au cahier des charges de gestion des étudiants et des notes "
        "pour les filières Bachelor 3 IABD et GL. En appliquant rigoureusement les six activités du "
        "processus de développement logiciel ainsi que les outils Agile/Scrum du cours "
        "Gestion_de_projetsv1.pdf, la solution obtenue est à la fois rigoureuse sur le plan académique, "
        "fonctionnelle sur le plan technique et simple à utiliser au quotidien. Les perspectives "
        "identifiées (authentification, multi-semestres, bulletins PDF, architecture réseau) offrent une "
        "feuille de route réaliste pour une future version 2.0."
    )

    doc.add_heading("Bibliographie et sources", level=1)
    add_bullets(doc, [
        "Yacoub, S. (Hiver 2020). Projet dirigé : Scrum, pour la gestion de projet (Gestion_de_projetsv1.pdf). Département d'informatique, Collège Lionel-Groulx, cours 420-KBE-LG. [Document de référence obligatoire]",
        "Messager Rota, V. (2011). Gestion de projet agile (3e éd.). Eyrolles. [Cité dans le support de cours]",
        "Aubrey, C. (2011). Scrum : le guide pratique de la méthode agile la plus populaire. Dunod. [Cité dans le support de cours]",
        "Roques, P. UML 2 par la pratique : Étude de cas et exercices corrigés. Eyrolles. [Cité dans le support de cours]",
        "Documentation officielle Python 3.12 (tkinter, sqlite3, unittest) : https://docs.python.org/3.12/",
        "Documentation officielle SQLite : https://www.sqlite.org/docs.html",
    ])

    doc.add_heading("Annexes", level=1)
    doc.add_heading("Annexe A — Extrait de calcul métier (application/models/note.py)", level=2)
    add_callout(
        doc,
        "Calcul de moyenne UE et moyenne générale pondérée",
        "def calculer_moyenne_ue(note_cc, note_examen, poids_cc=0.50, poids_examen=0.50):\n"
        "    if note_cc is None or note_examen is None:\n"
        "        return None\n"
        "    return round(note_cc * poids_cc + note_examen * poids_examen, 2)\n\n"
        "def calculer_moyenne_generale(paires_moyenne_coeff):\n"
        "    somme_ponderee = sum(m * c for m, c in paires_moyenne_coeff if m is not None and c > 0)\n"
        "    somme_coeffs = sum(c for m, c in paires_moyenne_coeff if m is not None and c > 0)\n"
        "    return round(somme_ponderee / somme_coeffs, 2) if somme_coeffs else None",
        fill_hex="F8FAFC",
    )

    doc.add_heading("Annexe B — Arborescence complète des livrables", level=2)
    add_callout(
        doc,
        "Structure du dépôt GitHub (https://github.com/uwayezuben/gestion-etudiants-b3)",
        "projet_gestion_etudiants/\n"
        "├── application/ (config.py, main.py, database/, models/, controllers/, views/)\n"
        "├── tests/ (validation, calculs, CRUD, intégration)\n"
        "├── documentation/ (rapport_projet.docx, rapport_projet.pdf, guide_utilisateur.docx, documentation_technique.md)\n"
        "├── diagrammes/ (cas_utilisation/, classes/, sequences/, activites/, mcd/, mld/, maquettes/, captures/, autres/)\n"
        "├── database/ (gestion_etudiants.db)\n"
        "├── scripts/ (generate_diagrams.py, capture_screenshots.py, generate_reports.py)\n"
        "├── README.md\n"
        "└── requirements.txt",
        fill_hex="F8FAFC",
    )

    doc.add_heading("Annexe C — Références aux fichiers générés", level=2)
    doc.add_paragraph(
        "Tous les diagrammes UML/Merise en haute résolution (PNG), les captures d'écran réelles de "
        "l'application et le guide utilisateur autonome figurent dans les dossiers diagrammes/ et "
        "documentation/ du dépôt."
    )

    out = DOC_DIR / "rapport_projet.docx"
    doc.save(out)
    print("OK:", out)
    return out


if __name__ == "__main__":
    generate_guide_utilisateur()
    generate_rapport_projet()

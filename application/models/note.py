"""Modèle métier Note et fonctions de calcul académique."""

from dataclasses import dataclass

from application.config import NOTE_MAX, NOTE_MIN, POIDS_CC, POIDS_EXAMEN, SEUIL_VALIDATION


def parse_note(valeur: str | float | int | None, nom_champ: str = "La note") -> float | None:
    """Convertit et valide une note sur [0, 20]. Retourne None si la saisie est vide."""
    if valeur is None:
        return None
    if isinstance(valeur, bool):
        raise ValueError(f"{nom_champ} doit être un nombre compris entre {NOTE_MIN:g} et {NOTE_MAX:g}.")
    texte = str(valeur).strip().replace(",", ".")
    if texte == "":
        return None
    try:
        note = float(texte)
    except ValueError as exc:
        raise ValueError(
            f"{nom_champ} doit être une valeur numérique comprise entre {NOTE_MIN:g} et {NOTE_MAX:g}."
        ) from exc
    if note < NOTE_MIN or note > NOTE_MAX:
        raise ValueError(
            f"{nom_champ} doit être comprise entre {NOTE_MIN:g} et {NOTE_MAX:g} (valeur saisie : {note:g})."
        )
    return round(note, 2)


def calculer_moyenne_ue(
    note_cc: float | None,
    note_examen: float | None,
    poids_cc: float = POIDS_CC,
    poids_examen: float = POIDS_EXAMEN,
) -> float | None:
    """Calcule la moyenne d'une UE (50 % CC + 50 % Examen) lorsque les deux notes sont saisies."""
    if note_cc is None or note_examen is None:
        return None
    return round(note_cc * poids_cc + note_examen * poids_examen, 2)


def determiner_statut_ue(moyenne_ue: float | None, seuil: float = SEUIL_VALIDATION) -> str:
    """Détermine si l'UE est Validée, Non validée ou En attente."""
    if moyenne_ue is None:
        return "En attente"
    return "Validée" if moyenne_ue >= seuil else "Non validée"


def determiner_mention(moyenne: float | None) -> str:
    """Retourne la mention académique standard associée à une moyenne sur 20."""
    if moyenne is None:
        return "Incomplet"
    if moyenne >= 16.0:
        return "Très bien"
    if moyenne >= 14.0:
        return "Bien"
    if moyenne >= 12.0:
        return "Assez bien"
    if moyenne >= 10.0:
        return "Passable"
    return "Insuffisant"


def calculer_moyenne_generale(paires_moyenne_coeff: list[tuple[float | None, float]]) -> float | None:
    """Calcule la moyenne générale pondérée sur les UE dont la moyenne est complète."""
    somme_ponderee = 0.0
    somme_coeffs = 0.0
    for moy, coeff in paires_moyenne_coeff:
        if moy is not None and coeff > 0:
            somme_ponderee += moy * coeff
            somme_coeffs += coeff
    if somme_coeffs == 0:
        return None
    return round(somme_ponderee / somme_coeffs, 2)


@dataclass
class Note:
    """Représente les deux évaluations (CC et Examen) d'un étudiant pour une UE."""

    id_etudiant: int
    id_ue: int
    note_cc: float | None = None
    note_examen: float | None = None
    id_note: int | None = None
    date_modification: str = ""

    def valider(self) -> None:
        if not self.id_etudiant or int(self.id_etudiant) <= 0:
            raise ValueError("L'étudiant est obligatoire.")
        if not self.id_ue or int(self.id_ue) <= 0:
            raise ValueError("L'unité d'enseignement est obligatoire.")
        self.note_cc = parse_note(self.note_cc, "La note de contrôle continu (CC)")
        self.note_examen = parse_note(self.note_examen, "La note d'examen final")

    @property
    def moyenne(self) -> float | None:
        return calculer_moyenne_ue(self.note_cc, self.note_examen)

    @property
    def statut(self) -> str:
        return determiner_statut_ue(self.moyenne)

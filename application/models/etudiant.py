"""Modèle métier Étudiant."""

from dataclasses import dataclass

from application.config import MATRICULE_MAX, MATRICULE_MIN, SEXES_AUTORISES


def valider_matricule(valeur: str | int) -> int:
    """Valide qu'un matricule est un entier strictement compris entre 1 et 100 inclus."""
    if isinstance(valeur, bool):
        raise ValueError(
            f"Le matricule doit être un nombre entier compris entre {MATRICULE_MIN} et {MATRICULE_MAX}."
        )
    if isinstance(valeur, float):
        raise ValueError(
            f"Le matricule ne peut pas être un nombre décimal (entier entre {MATRICULE_MIN} et {MATRICULE_MAX})."
        )
    texte = str(valeur).strip()
    if not texte:
        raise ValueError("Le matricule est obligatoire.")
    if texte.startswith("-"):
        raise ValueError(
            f"Le matricule ne peut pas être négatif (entier compris entre {MATRICULE_MIN} et {MATRICULE_MAX})."
        )
    if "." in texte or "," in texte:
        raise ValueError(
            f"Le matricule ne peut pas être un nombre décimal (entier compris entre {MATRICULE_MIN} et {MATRICULE_MAX})."
        )
    if not texte.isdigit():
        raise ValueError(
            f"Le matricule doit contenir uniquement des chiffres (entier entre {MATRICULE_MIN} et {MATRICULE_MAX})."
        )
    num = int(texte)
    if num == 0:
        raise ValueError(
            f"Le matricule ne peut pas être égal à 0 (entier compris entre {MATRICULE_MIN} et {MATRICULE_MAX})."
        )
    if num < MATRICULE_MIN or num > MATRICULE_MAX:
        raise ValueError(
            f"Le matricule doit être compris entre {MATRICULE_MIN} et {MATRICULE_MAX} inclus (valeur saisie : {num})."
        )
    return num


@dataclass
class Etudiant:
    """Représente un étudiant inscrit dans une filière."""

    matricule: int
    nom: str
    sexe: str
    id_filiere: int
    id_etudiant: int | None = None
    code_filiere: str = ""
    libelle_filiere: str = ""
    date_creation: str = ""

    def valider(self) -> None:
        self.matricule = valider_matricule(self.matricule)
        self.nom = self.nom.strip()
        self.sexe = self.sexe.strip()
        if not self.nom:
            raise ValueError("Le nom de l'étudiant est obligatoire.")
        if len(self.nom) < 2:
            raise ValueError("Le nom de l'étudiant doit contenir au moins 2 caractères.")
        if self.sexe not in SEXES_AUTORISES:
            raise ValueError(
                f"Le sexe doit être « {' » ou « '.join(SEXES_AUTORISES)} »."
            )
        if not self.id_filiere or int(self.id_filiere) <= 0:
            raise ValueError("La filière est obligatoire.")

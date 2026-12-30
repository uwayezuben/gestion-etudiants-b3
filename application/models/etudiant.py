"""Modèle métier Étudiant."""

from dataclasses import dataclass

from application.config import SEXES_AUTORISES


def valider_matricule(valeur: str | int) -> int:
    """Valide qu'un matricule est un entier strictement positif, sans limite supérieure."""
    if isinstance(valeur, bool):
        raise ValueError("Le matricule doit être un nombre entier strictement positif.")
    texte = str(valeur).strip()
    if not texte:
        raise ValueError("Le matricule est obligatoire.")
    if not texte.isdigit():
        raise ValueError("Le matricule doit contenir uniquement des chiffres (entier positif).")
    num = int(texte)
    if num <= 0:
        raise ValueError("Le matricule doit être un entier strictement positif (supérieur à 0).")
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

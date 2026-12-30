"""Modèle métier Filière."""

from dataclasses import dataclass


@dataclass
class Filiere:
    """Représente une filière d'enseignement (ex. IABD ou GL)."""

    code: str
    libelle: str
    description: str = ""
    id_filiere: int | None = None
    nb_etudiants: int = 0

    def valider(self) -> None:
        self.code = self.code.strip().upper()
        self.libelle = self.libelle.strip()
        self.description = self.description.strip()
        if not self.code:
            raise ValueError("Le code de la filière est obligatoire.")
        if len(self.code) > 20:
            raise ValueError("Le code de la filière ne doit pas dépasser 20 caractères.")
        if not self.libelle:
            raise ValueError("Le libellé de la filière est obligatoire.")

"""Modèle métier Unité d'Enseignement (UE)."""

from dataclasses import dataclass


@dataclass
class UE:
    """Représente une unité d'enseignement commune aux deux filières."""

    code: str
    intitule: str
    coefficient: float
    description: str = ""
    id_ue: int | None = None

    def valider(self) -> None:
        self.code = self.code.strip().upper()
        self.intitule = self.intitule.strip()
        self.description = self.description.strip()
        if not self.code:
            raise ValueError("Le code de l'UE est obligatoire.")
        if len(self.code) > 15:
            raise ValueError("Le code de l'UE ne doit pas dépasser 15 caractères.")
        if not self.intitule:
            raise ValueError("L'intitulé de l'UE est obligatoire.")
        try:
            coeff = float(str(self.coefficient).replace(",", "."))
        except (TypeError, ValueError) as exc:
            raise ValueError("Le coefficient doit être un nombre positif.") from exc
        if coeff <= 0:
            raise ValueError("Le coefficient doit être strictement supérieur à 0.")
        self.coefficient = round(coeff, 2)

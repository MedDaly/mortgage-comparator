# forms.py
from typing import Optional

from fastapi import Form
from pydantic import BaseModel

from domain.inputs import CreditInput, IRAInput


class CreditForm(BaseModel):
    taux: Optional[float]
    prix: Optional[float]
    apport: Optional[float]
    ptz: Optional[float]
    periode: Optional[int]
    taux_assurance: Optional[float]
    frais_dossier: Optional[float]
    frais_courtage: Optional[float]
    taux_frais_notaire: Optional[float]
    ira_taux: Optional[float]
    ira_expiration: Optional[int]

    @classmethod
    def as_form(
            cls,
            taux: Optional[float] = Form(None),
            prix: Optional[float] = Form(None),
            apport: Optional[float] = Form(None),
            ptz: Optional[float] = Form(None),
            periode: Optional[int] = Form(None),
            taux_assurance: Optional[float] = Form(None),
            frais_dossier: Optional[float] = Form(None),
            frais_courtage: Optional[float] = Form(None),
            taux_frais_notaire: Optional[float] = Form(None),
            ira_taux: Optional[float] = Form(None),
            ira_expiration: Optional[int] = Form(None),
    ):
        return cls(
            taux=taux,
            prix=prix,
            apport=apport,
            ptz=ptz,
            periode=periode,
            taux_assurance=taux_assurance,
            frais_dossier=frais_dossier,
            frais_courtage=frais_courtage,
            taux_frais_notaire=taux_frais_notaire,
            ira_taux=ira_taux,
            ira_expiration=ira_expiration,
        )

    def has_missing_required_fields(self) -> bool:
        """Vérifie si un champ obligatoire est vide."""
        required_fields = ["taux", "prix", "periode"]
        return any(getattr(self, f) is None for f in required_fields)

    def to_credit_input(self) -> CreditInput:
        """Convertit le formulaire en DTO métier CreditInput."""

        ira = None
        if self.ira_taux is not None and self.ira_taux > 0:
            ira = IRAInput(taux=self.ira_taux,
                           expiration=self.ira_expiration or 0)

        return CreditInput(
            taux=self.taux,
            prix=self.prix,
            apport=self.apport or 0,
            ptz=self.ptz or 0,
            periode=self.periode,
            taux_assurance=self.taux_assurance or 0,
            frais_dossier=self.frais_dossier or 0,
            frais_courtage=self.frais_courtage or 0,
            taux_frais_notaire=self.taux_frais_notaire or 0,
            ira=ira,
        )

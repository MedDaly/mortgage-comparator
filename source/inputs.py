from pydantic import BaseModel, Field, confloat, conint
from typing import Optional


class IRAInput(BaseModel):
    """
    Indemnité de Remboursement Anticipé (IRA)
    """
    taux: confloat(ge=0) = Field(
        ...,
        description="Taux appliqué sur le capital restant dû en cas de remboursement anticipé."
    )
    expiration: conint(ge=0) = Field(
        ...,
        description="Durée durant laquelle l'IRA s'applique (en mois)."
    )


class CreditInput(BaseModel):
    """
    Données d'entrée pour une simulation simple de crédit immobilier.
    """

    taux: confloat(ge=0) = Field(
        ...,
        description="Taux nominal annuel du prêt (en pourcentage)."
    )

    prix: confloat(gt=0) = Field(
        ...,
        description="Prix du bien immobilier."
    )

    apport: confloat(ge=0) = Field(
        0,
        description="Apport personnel en euros."
    )

    periode: conint(gt=0) = Field(
        ...,
        description="Durée du crédit en mois."
    )

    taux_assurance: confloat(ge=0) = Field(
        0,
        description="Taux annuel de l’assurance emprunteur (en pourcentage)."
    )

    frais_dossier: confloat(ge=0) = Field(
        0,
        description="Frais de dossier facturés par la banque."
    )

    # --- Nouveaux champs ---
    taux_frais_notaire: confloat(ge=0) = Field(
        0,
        description="Taux des frais de notaire appliqué au prix du bien (ex: 7.5 pour 7,5%)."
    )

    caution: confloat(ge=0) = Field(
        0,
        description="Montant de la caution (frais de garantie)."
    )

    ira: Optional[IRAInput] = Field(
        None,
        description="Objet représentant l'indemnité de remboursement anticipé (optionnel)."
    )

    # --- Helpers ---
    def frais_notaire(self) -> float:
        """Calcule les frais de notaire en euros."""
        return self.prix * (self.taux_frais_notaire / 100)

    def montant_emprunte(self) -> float:
        """
        Montant total emprunté :
        prix - apport + frais de dossier + caution + frais notaire
        """
        montant = max(0, self.prix - self.apport)
        montant += self.frais_dossier + self.caution + self.frais_notaire()
        return montant
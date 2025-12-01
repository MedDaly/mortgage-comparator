from pydantic import BaseModel, Field
from typing import Optional


class IRAInput(BaseModel):
    """
    Indemnité de Remboursement Anticipé (IRA)
    """
    taux: float = Field(
        ...,
        description=
        "Taux appliqué sur le capital restant dû en cas de remboursement anticipé."
    )
    expiration: int = Field(
        ..., description="Durée durant laquelle l'IRA s'applique (en mois).")


class CreditInput(BaseModel):
    """
    Données d'entrée pour une simulation simple de crédit immobilier.
    """

    taux: float = Field(
        ..., description="Taux nominal annuel du prêt (en pourcentage).")

    prix: float = Field(..., description="Prix du bien immobilier.")

    apport: float = Field(0, description="Apport personnel en euros.")

    ptz: float = Field(0, description="Pret a taux zero.")

    periode: int = Field(..., description="Durée du crédit en mois.")

    taux_assurance: float = Field(
        0,
        description="Taux annuel de l’assurance emprunteur (en pourcentage).")

    frais_dossier: float = Field(
        0, description="Frais de dossier facturés par la banque.")

    taux_frais_notaire: float = Field(
        0,
        description=
        "Taux des frais de notaire appliqué au prix du bien (ex: 7.5 pour 7,5%)."
    )

    frais_courtage: float = Field(0, description="Frais de courtage en euros.")

    ira: Optional[IRAInput] = Field(
        None,
        description=
        "Objet représentant l'indemnité de remboursement anticipé (optionnel)."
    )

    @property
    def frais_notaire(self) -> float:
        """Calcule les frais de notaire en euros."""
        return self.prix * (self.taux_frais_notaire / 100)

    @property
    def montant_emprunte(self) -> float:
        """
        Montant total emprunté :
        prix - apport + frais de dossier + caution + frais notaire
        """
        montant = max(0, self.prix - self.apport)
        montant += self.frais_dossier + self.frais_notaire
        return montant

    @property
    def caution(self) -> float:
        """
        Estimation de la caution : 1,6% du montant emprunté.

        On modélise un organisme de caution type Crédit Logement :
        coût approximativement proportionnel au capital emprunté.
        """
        return self.montant_emprunte * 0.016

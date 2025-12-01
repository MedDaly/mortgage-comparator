from pydantic import BaseModel


class Result(BaseModel):
  # Inputs dérivés
  montant_emprunte: float
  capital_principal: float
  ptz: float
  periode: int

  frais_notaire: float
  frais_dossier: float
  frais_courtage: float
  caution: float

  # Mensualités
  mensualite_sans_assurance: float
  mensualite_assurance: float
  mensualite_ptz: float
  mensualite_totale: float

  # Coûts
  cout_total_interets: float
  cout_total_assurance: float
  cout_total_credit: float
  cout_total_global: float

  # IRA pour les 10 premières années
  ira_par_annee: list

  # TAEG
  taeg: float

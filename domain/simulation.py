from domain.inputs import CreditInput
from domain.result import Result


def calcul_mensualites(
    montant_emprunte: float,
    ptz: float,
    periode: int,
    taux: float,
    taux_assurance: float,
):
    """
    Retourne un tuple contenant :
    - mensualité hors assurance (prêt principal)
    - mensualité assurance
    - mensualité PTZ
    - mensualité totale (principal + assurance + PTZ)

    Hypothèses :
    - assurance type A (sur capital initial, mensualité fixe)
    - PTZ amorti linéairement sur toute la durée (pas de différé en V1)
    """
    # Capital financé par le prêt principal (hors PTZ)
    capital_principal = max(0.0, montant_emprunte - ptz)

    # Nombre total de mensualités
    n = periode
    if n <= 0:
        raise ValueError("La durée du prêt (periode) doit être > 0 mois.")

    # Taux mensuel (conversion du % en décimal)
    r = (taux / 100.0) / 12.0

    # Mensualité hors assurance du prêt principal
    if capital_principal <= 0:
        mensualite_principal = 0.0
    elif r == 0:
        mensualite_principal = capital_principal / n
    else:
        mensualite_principal = capital_principal * r / (1 - (1 + r)**-n)

    # Assurance (type A, sur capital initial du prêt principal)
    t_assur = taux_assurance / 100.0
    if t_assur <= 0 or capital_principal <= 0:
        mensualite_assurance = 0.0
    else:
        mensualite_assurance = capital_principal * t_assur / 12.0

    # PTZ (taux 0%, amortissement linéaire sur la même durée)
    if ptz <= 0:
        mensualite_ptz = 0.0
    else:
        mensualite_ptz = ptz / n

    # Total payé tous les mois
    mensualite_totale = mensualite_principal + mensualite_assurance + mensualite_ptz

    return (
        mensualite_principal,
        mensualite_assurance,
        mensualite_ptz,
        mensualite_totale,
    )


def calcul_couts_totaux(montant_emprunte: float, ptz: float, periode: int,
                        taux: float, taux_assurance: float,
                        frais_courtage: float, caution: float,
                        frais_dossier: float, frais_notaire: float,
                        apport: float):
    """
    Calcule et retourne :
    - coût total des intérêts (prêt principal)
    - coût total de l'assurance
    - coût total du crédit principal (capital principal + intérêts + assurance + courtage + caution)
    - coût total global incluant le PTZ (crédit principal + PTZ)
    """
    (
        mensualite_principal,
        mensualite_assurance,
        mensualite_ptz,
        mensualite_totale,
    ) = calcul_mensualites(
        montant_emprunte=montant_emprunte,
        ptz=ptz,
        periode=periode,
        taux=taux,
        taux_assurance=taux_assurance,
    )

    # Capital principal réellement financé par le prêt bancaire (hors PTZ)
    capital_principal = max(0.0, montant_emprunte - ptz)

    n = periode

    # Coût total des intérêts : tout ce qu'on paye en plus du capital, hors assurance
    total_verse_hors_assurance = mensualite_principal * n
    cout_total_interets = max(0.0,
                              total_verse_hors_assurance - capital_principal)

    # Coût total de l'assurance (mensualité fixe sur toute la durée)
    cout_total_assurance = mensualite_assurance * n

    # Coût total du crédit principal (hors PTZ)
    cout_total_credit = (cout_total_interets + cout_total_assurance +
                         max(0.0, frais_courtage) + max(0.0, caution) +
                         max(0.0, frais_dossier))

    # Coût total du PTZ = juste le capital (taux 0)
    cout_total_ptz = max(0.0, ptz)

    # Coût global du financement (principal + PTZ)
    cout_total_global = cout_total_credit + frais_notaire + apport + cout_total_ptz + capital_principal

    return (
        cout_total_interets,
        cout_total_assurance,
        cout_total_credit,
        cout_total_global,
    )


def calcul_crd(
    montant_emprunte: float,
    ptz: float,
    periode: int,
    taux: float,
    annee: int,
) -> float:
    """
    Calcule le capital restant dû (CRD) du prêt principal (hors PTZ)
    après un certain nombre d'années.

    - montant_emprunte : montant total emprunté (hors PTZ pris à part)
    - ptz : montant du prêt à taux zéro
    - periode : durée totale du crédit en mois
    - taux : taux nominal annuel en pourcentage (ex: 4.5 pour 4,5%)
    - annee : nombre d'années écoulées (1 -> après 1 an, etc.)

    Retourne le CRD (float), hors assurance, hors PTZ.
    """
    # Capital du prêt principal (hors PTZ)
    C = max(0.0, montant_emprunte - ptz)

    # Nombre total de mensualités déjà payées
    k = annee * 12
    if k <= 0:
        return C
    if k >= periode:
        # Au-delà de la durée du prêt, il ne reste plus rien
        return 0.0

    # Taux mensuel en décimal
    r = (taux / 100.0) / 12.0

    # Cas taux 0% -> amortissement linéaire
    if r == 0:
        mensualite = C / periode
        crd = C - mensualite * k
        return max(0.0, crd)

    # Mensualité hors assurance (formule standard)
    mensualite = C * r / (1 - (1 + r)**-periode)

    # Formule fermée du CRD après k mensualités
    crd = C * (1 + r)**k - mensualite * ((1 + r)**k - 1) / r

    return max(0.0, crd)


def calcul_ira(
    montant_emprunte: float,
    ptz: float,
    periode: int,
    taux: float,
    ira_taux: float,
    ira_expiration_mois: int,
    annee: int,
) -> float:
    """
    Calcule l'indemnité de remboursement anticipé (IRA) pour un remboursement total
    à un certain nombre d'années.

    - montant_emprunte : montant total emprunté (hors PTZ pris à part)
    - ptz : montant du prêt à taux zéro
    - periode : durée totale du crédit en mois
    - taux : taux nominal annuel en pourcentage (ex: 4.5 pour 4,5%)
    - ira_taux : taux contractuel de l'IRA en pourcentage (ex: 3 pour 3%)
    - ira_expiration_mois : durée pendant laquelle l'IRA s'applique (en mois)
    - annee : nombre d'années écoulées au moment du remboursement

    Retourne le montant de l'IRA en euros.
    """
    # Nombre de mois écoulés au moment du remboursement
    mois_ecoules = annee * 12

    # Si on rembourse après l'expiration contractuelle -> pas d'IRA
    if ira_expiration_mois is not None and mois_ecoules > ira_expiration_mois:
        return 0.0

    # On récupère le capital restant dû à cette date
    crd = calcul_crd(
        montant_emprunte=montant_emprunte,
        ptz=ptz,
        periode=periode,
        taux=taux,
        annee=annee,
    )

    if crd <= 0:
        return 0.0

    # Taux en décimal
    taux_contrat = ira_taux / 100.0
    taux_nominal = taux / 100.0

    # 1) Plafond contractuel
    ira_contrat = crd * max(0.0, taux_contrat)

    # 2) Plafond légal 3% du CRD
    ira_3pct = crd * 0.03

    # 3) Plafond légal 6 mois d'intérêts
    ira_6mois = 0.5 * crd * max(0.0, taux_nominal)

    # On prend le minimum des plafonds applicables
    ira = min(ira_contrat, ira_3pct, ira_6mois)

    return max(0.0, ira)


def calcul_taeg(
    montant_emprunte: float,
    ptz: float,
    periode: int,
    taux: float,
    taux_assurance: float,
    frais_dossier: float,
    frais_courtage: float,
    caution: float,
    apport: float,
) -> float:
    """
    Calcule un TAEG approximatif en résolvant un IRR sur les flux suivants :

    t = 0 : + (montant_emprunte + ptz) - (frais_dossier + frais_courtage + caution + apport)
    t = 1..n : - mensualite_totale (principal + assurance + PTZ)

    Retourne le TAEG annuel en pourcentage.
    """

    (
        mensualite_principal,
        mensualite_assurance,
        mensualite_ptz,
        mensualite_totale,
    ) = calcul_mensualites(
        montant_emprunte=montant_emprunte,
        ptz=ptz,
        periode=periode,
        taux=taux,
        taux_assurance=taux_assurance,
    )

    # Flux initial (ce que l'emprunteur reçoit vraiment)
    montant_net_recu = (montant_emprunte + ptz) - (
        frais_dossier + frais_courtage + caution + apport)

    n = periode
    cashflows = [montant_net_recu] + [-mensualite_totale] * n

    def npv(rate_mensuel: float) -> float:
        total = 0.0
        for t, cf in enumerate(cashflows):
            total += cf / ((1 + rate_mensuel)**t)
        return total

    # Recherche binaire sur le taux mensuel (ex: entre 0% et 3% mensuel)
    low, high = 0.0, 0.03
    for _ in range(60):  # 60 itérations -> précision largement suffisante
        mid = (low + high) / 2
        val = npv(mid)

        if val > 0:
            # NPV > 0 -> taux trop élevé -> on baisse la borne haute
            high = mid
        else:
            # NPV < 0 -> taux trop bas -> on monte la borne basse
            low = mid

    taux_mensuel = (low + high) / 2
    taeg_annuel = ((1 + taux_mensuel)**12 - 1) * 100.0
    return taeg_annuel


class CreditSimulation:

    def __init__(self, inputs: CreditInput):
        self.inputs = inputs

    def simulate(self) -> Result:
        ci = self.inputs

        # Base
        montant_emprunte = ci.montant_emprunte
        ptz = ci.ptz
        periode = ci.periode

        # Mensualités
        mensu_sans_assur, mensu_assur, mensu_ptz, mensu_totale = calcul_mensualites(
            montant_emprunte=montant_emprunte,
            ptz=ptz,
            periode=periode,
            taux=ci.taux,
            taux_assurance=ci.taux_assurance,
        )

        # Coûts globaux
        cout_interets, cout_assurance, cout_credit, cout_global = calcul_couts_totaux(
            montant_emprunte=montant_emprunte,
            ptz=ptz,
            periode=periode,
            taux=ci.taux,
            taux_assurance=ci.taux_assurance,
            frais_courtage=ci.frais_courtage,
            caution=ci.caution,
            frais_dossier=ci.frais_dossier,
            frais_notaire=ci.frais_notaire,
            apport=ci.apport)

        # TAEG
        taeg = calcul_taeg(montant_emprunte=montant_emprunte,
                           ptz=ptz,
                           periode=periode,
                           taux=ci.taux,
                           taux_assurance=ci.taux_assurance,
                           frais_dossier=ci.frais_dossier,
                           frais_courtage=ci.frais_courtage,
                           caution=ci.caution,
                           apport=ci.apport)

        # IRA pour les 10 premières années
        ira_par_annee = []
        if ci.ira is not None:
            for annee in range(1, 11):
                crd = calcul_crd(
                    montant_emprunte=montant_emprunte,
                    ptz=ptz,
                    periode=periode,
                    taux=ci.taux,
                    annee=annee,
                )

                ira_montant = calcul_ira(
                    montant_emprunte=montant_emprunte,
                    ptz=ptz,
                    periode=periode,
                    taux=ci.taux,
                    ira_taux=ci.ira.taux,
                    ira_expiration_mois=ci.ira.expiration,
                    annee=annee,
                )

                ira_par_annee.append({
                    "annee": annee,
                    "crd": crd,
                    "ira": ira_montant,
                })
        else:
            ira_par_annee = []

        # Capital principal (hors PTZ)
        capital_principal = max(0.0, montant_emprunte - ptz)

        return Result(
            # Inputs dérivés
            montant_emprunte=montant_emprunte,
            capital_principal=capital_principal,
            ptz=ptz,
            periode=periode,
            frais_notaire=ci.frais_notaire,
            frais_dossier=ci.frais_dossier,
            frais_courtage=ci.frais_courtage,
            caution=ci.caution,

            # Mensualités
            mensualite_sans_assurance=mensu_sans_assur,
            mensualite_assurance=mensu_assur,
            mensualite_ptz=mensu_ptz,
            mensualite_totale=mensu_totale,

            # Coûts
            cout_total_interets=cout_interets,
            cout_total_assurance=cout_assurance,
            cout_total_credit=cout_credit,
            cout_total_global=cout_global,

            # Liste complète d’IRA (10 ans)
            ira_par_annee=ira_par_annee,

            # TAEG
            taeg=taeg)

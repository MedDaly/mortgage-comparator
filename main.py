# main.py

from fastapi import FastAPI, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from interface.forms import CreditForm
from interface.outputs import CreditOutput
from domain.simulation import CreditSimulation

app = FastAPI()

templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """
    Page principale : affiche uniquement le formulaire,
    sans résultat ni erreur au départ.
    """
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "form": None,
            "error": None,
            "result_json": None,
        },
    )


@app.post("/simulate", response_class=HTMLResponse)
async def simulate(
        request: Request,
        form: CreditForm = Depends(CreditForm.as_form),
):
    """
    Traite le formulaire :
    - vérifie les champs obligatoires
    - convertit en CreditInput
    - construit un CreditOutput
    - renvoie la même page avec le résultat JSON en bas
    """

    # 1) Vérifier les champs obligatoires
    if form.has_missing_required_fields():
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "form": form,
                "error": "Merci de remplir tous les champs obligatoires.",
                "result_json": None,
            },
            status_code=400,
        )

    # 2) Conversion en DTO de domaine (CreditInput)
    try:
        credit_input = form.to_credit_input()
    except Exception as e:
        return templates.TemplateResponse(
            "index.html",
            {
                "request": request,
                "form": form,
                "error": f"Erreur dans les données : {str(e)}",
                "result_json": None,
            },
            status_code=400,
        )

    # 3) Construire un output structuré
    result = CreditSimulation(credit_input).simulate()
    output = CreditOutput(inputs=credit_input, result=result)

    # 4) Renvoyer la même page avec le JSON du résultat
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "form": form,
            "error": None,
            "result_json": output.model_dump_json(indent=2,
                                                  ensure_ascii=False),
        },
    )

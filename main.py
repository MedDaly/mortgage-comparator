from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

app = FastAPI()

# Dossier où se trouvent les templates HTML
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """
    Route principale : affiche une page avec un titre.
    """
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "title": "Comparateur de prêts immobiliers"
        }
    )


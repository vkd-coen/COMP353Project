from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .database import get_locations_raw

app = FastAPI()

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse("home.html", {
        "request": request,
        "active_tab": "home"
    })


@app.get("/locations")
def read_locations(request: Request):
    locations = get_locations_raw()
    return templates.TemplateResponse("location.html", {
        "request": request,
        "locations": locations,
        "active_tab": "locations"
    })

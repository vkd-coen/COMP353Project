from fastapi import FastAPI, Request, Form
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.responses import RedirectResponse

from .database import get_locations_raw, insert_location_raw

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

@app.post("/locations/add")
def add_location(
    name: str = Form(...),
    loc_type: str = Form(...),
    address: str = Form(""),
    city: str = Form(""),
    province: str = Form(""),
    postalCode: str = Form(""),
    phoneNumbers: str = Form(""),
    webAddress: str = Form(""),
    capacity: int = Form(...)
):
    insert_location_raw(
        name, loc_type, address, city, province,
        postalCode, phoneNumbers, webAddress, capacity
    )
    return RedirectResponse(url="/locations", status_code=303)

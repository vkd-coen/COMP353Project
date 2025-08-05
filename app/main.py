from typing import List
from fastapi import FastAPI, Request, Form
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.responses import RedirectResponse

from sqlalchemy.exc import IntegrityError
import pymysql.err

from .database import get_locations_raw, insert_location_raw, delete_location_raw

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

@app.post("/locations")
def add_location(
    request: Request,
    name: str = Form(...),
    loc_type: str = Form(...),
    address: str = Form(""),
    city: str = Form(""),
    province: str = Form(""),
    postalCode: str = Form(""),
    phoneNumbers: str = Form(""),
    webAddress: str = Form(""),
    capacity: int = Form(...),
):
    try:
        insert_location_raw(
            name, loc_type, address, city, province,
            postalCode, phoneNumbers, webAddress, capacity
        )
        return RedirectResponse(url="/locations", status_code=303)

    except (pymysql.err.DataError, IntegrityError, ValueError):
        locations = get_locations_raw()
        return templates.TemplateResponse("location.html", {
            "request": request,
            "locations": locations,
            "active_tab": "locations",
            "error": "You have added an invalid tuple; please respect the data-types."
        })
    
@app.post("/locations/delete")
def delete_location(request: Request, delete_names: List[str] = Form(...)):
    for name in delete_names:
        try:
            delete_location_raw(name)
        except pymysql.err.IntegrityError:
            locations = get_locations_raw()
            return templates.TemplateResponse("location.html", {
                "request": request,
                "locations": locations,
                "active_tab": "locations",
                "error": f"Location '{name}' cannot be deleted because it is referenced by other entities."
            })
    
    return RedirectResponse(url="/locations", status_code=303)

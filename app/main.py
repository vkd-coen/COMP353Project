from typing import List, Optional
from fastapi import FastAPI, Request, Form, Query
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.responses import RedirectResponse

from sqlalchemy.exc import IntegrityError
import pymysql.err

from .database import get_locations_raw, insert_location_raw, delete_location_raw, search_locations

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
def read_locations(
    request: Request,
    q: Optional[str] = None,
    page: int = Query(1, ge=1),
):
    per_page = 10

    if q:
        locations = search_locations(q, page, per_page)
    else:
        locations = get_locations_raw(page, per_page)

    return templates.TemplateResponse("location.html", {
        "request": request,
        "locations": locations,
        "active_tab": "locations",
        "search": q or "",
        "page": page,
        "per_page": per_page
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
def delete_locations(request: Request, delete_names: Optional[List[str]] = Form(None)):
    if not delete_names:
        locations = get_locations_raw()
        return templates.TemplateResponse(
            "location.html",
            {"request": request, "locations": locations, "error": "Please select at least one location to delete."}
        )
    
    for name in delete_names:
        delete_location_raw(name)

    return RedirectResponse(url="/locations", status_code=303)

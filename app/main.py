# main.py

from typing import Optional
from fastapi import FastAPI, Request, Query, Form
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.responses import RedirectResponse

from sqlalchemy.exc import IntegrityError
import pymysql.err

from .database import (
    fetch_locations,
    insert_location_raw,
    delete_location_raw,
    update_location_raw
)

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
    q: str | None = Query(None),
    page: int = Query(1, ge=1),
    sort_by: str | None = Query(None),
    sort_dir: str | None = Query(None),
    filter_name: str = Query("", alias="filter_name"),
    filter_type: str = Query("", alias="filter_type"),
    filter_city: str = Query("", alias="filter_city"),
    filter_province: str = Query("", alias="filter_province"),
    filter_postalCode: str = Query("", alias="filter_postalCode"),
    filter_phoneNumbers: str = Query("", alias="filter_phoneNumbers"),
    filter_webAddress: str = Query("", alias="filter_webAddress"),
    filter_capacity: str = Query("", alias="filter_capacity"),
):
    per_page = 10

    filters = {
        "name": filter_name,
        "type": filter_type,
        "city": filter_city,
        "province": filter_province,
        "postalCode": filter_postalCode,
        "phoneNumbers": filter_phoneNumbers,
        "webAddress": filter_webAddress,
        "capacity": filter_capacity,
    }

    locations = fetch_locations(
        page=page,
        per_page=per_page,
        sort_by=sort_by,
        sort_dir=sort_dir,
        filters=filters,
        search=q
    )

    return templates.TemplateResponse("location.html", {
        "request": request,
        "locations": locations,
        "page": page,
        "per_page": per_page,
        "sort_by": sort_by,
        "sort_dir": sort_dir,
        "filters": filters,
        "search": q or ""
    })

@app.post("/locations")
def add_location(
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
    except pymysql.err.DataError:
        return RedirectResponse(url="/locations?error=invalid", status_code=303)

@app.post("/locations/delete")
def delete_locations(delete_names: Optional[list[str]] = Form(None)):
    if not delete_names:
        return RedirectResponse(url="/locations?error=nodelete", status_code=303)
    for name in delete_names:
        delete_location_raw(name)
    return RedirectResponse(url="/locations", status_code=303)

@app.post("/locations/update")
def update_location(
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
        update_location_raw(
            name, loc_type, address, city, province,
            postalCode, phoneNumbers, webAddress, capacity
        )
        return RedirectResponse(url="/locations", status_code=303)
    except IntegrityError:
        return RedirectResponse(url="/locations?error=duplicate", status_code=303)

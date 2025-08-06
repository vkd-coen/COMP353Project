import urllib.parse
import pymysql
from pymysql.err import OperationalError, IntegrityError

from fastapi import APIRouter, Request, Form, Query
from fastapi.responses import RedirectResponse

from ..crud import fetch_all, search_all, insert, update, delete

router = APIRouter()

TABLE    = "Location"
COLUMNS  = [
    "name", "type", "address", "city", "province",
    "postalCode", "phoneNumbers", "webAddress", "capacity"
]
PK_COL   = "name"
PER_PAGE = 10

@router.get("/locations")
def list_locations(
    request: Request,
    q: str | None       = Query(None),
    page: int           = Query(1, ge=1),
    sort_by: str        = Query("name"),
    sort_dir: str       = Query("asc"),
):
    filters = {
        key.removeprefix("filter_"): val
        for key, val in request.query_params.items()
        if key.startswith("filter_") and val
    }

    if q:
        rows = search_all(
            TABLE, COLUMNS,
            sort_by, sort_dir,
            page, PER_PAGE,
            q
        )
    else:
        rows = fetch_all(
            TABLE, COLUMNS,
            sort_by, sort_dir,
            page, PER_PAGE,
            filters or None
        )

    return request.scope["templates"].TemplateResponse(
        "location.html",
        {
            "request":    request,
            "locations":  rows,
            "search":     q or "",
            "page":       page,
            "per_page":   PER_PAGE,
            "filters":    filters,
            "sort_by":    sort_by,
            "sort_dir":   sort_dir,
            "active_tab": "locations",
        }
    )


@router.post("/locations")
def create_location(
    name: str          = Form(...),
    type: str          = Form(...),
    address: str       = Form(""),
    city: str          = Form(""),
    province: str      = Form(""),
    postalCode: str    = Form(""),
    phoneNumbers: str  = Form(""),
    webAddress: str    = Form(""),
    capacity: int      = Form(0),
):
    data = {
        "name": name,
        "type": type,
        "address": address,
        "city": city,
        "province": province,
        "postalCode": postalCode,
        "phoneNumbers": phoneNumbers,
        "webAddress": webAddress,
        "capacity": capacity,
    }
    try:
        insert(TABLE, data)
    except (OperationalError, IntegrityError) as e:
        # extract the database/trigger error message
        msg = e.args[1]
        safe = urllib.parse.quote_plus(msg)
        return RedirectResponse(f"/locations?error={safe}", status_code=303)

    return RedirectResponse("/locations", status_code=303)


@router.post("/locations/update")
def edit_location(
    name: str          = Form(...),
    type: str          = Form(...),
    address: str       = Form(""),
    city: str          = Form(""),
    province: str      = Form(""),
    postalCode: str    = Form(""),
    phoneNumbers: str  = Form(""),
    webAddress: str    = Form(""),
    capacity: int      = Form(0),
):
    data = {
        "type": type,
        "address": address,
        "city": city,
        "province": province,
        "postalCode": postalCode,
        "phoneNumbers": phoneNumbers,
        "webAddress": webAddress,
        "capacity": capacity,
    }
    try:
        update(TABLE, PK_COL, name, data)
    except (OperationalError, IntegrityError) as e:
        msg = e.args[1]
        safe = urllib.parse.quote_plus(msg)
        return RedirectResponse(f"/locations?error={safe}", status_code=303)

    return RedirectResponse("/locations", status_code=303)


@router.post("/locations/delete")
def remove_locations(delete_names: list[str] | None = Form(None)):
    if delete_names:
        for n in delete_names:
            delete(TABLE, PK_COL, n)
    return RedirectResponse("/locations", status_code=303)

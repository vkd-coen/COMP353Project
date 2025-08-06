import urllib.parse
import pymysql
from pymysql.err import OperationalError, IntegrityError

from fastapi import APIRouter, Request, Form, Query
from fastapi.responses import RedirectResponse

from ..crud import fetch_all, search_all, insert, update, delete

router = APIRouter()

TABLE    = "Personnel"
COLUMNS  = [
    "firstName","lastName","birthdate","SSN","medicareCardNumber",
    "telephoneNumber","address","city","province","postalCode",
    "emailAddress","role","mandate","startDate","endDate","locationName"
]
PK_COL   = "SSN"
PER_PAGE = 10

@router.get("/personnel")
def list_personnel(
    request: Request,
    q: str | None       = Query(None),
    page: int           = Query(1, ge=1),
    sort_by: str | None = Query(None),
    sort_dir: str       = Query("asc"),
):
    filters = {
      k.removeprefix("filter_"): v
      for k,v in request.query_params.items()
      if k.startswith("filter_") and v
    }

    if q:
        rows = search_all(TABLE, COLUMNS, sort_by, sort_dir, page, PER_PAGE, q)
    else:
        rows = fetch_all(TABLE, COLUMNS, sort_by, sort_dir, page, PER_PAGE, filters or None)

    return request.scope["templates"].TemplateResponse(
      "personnel.html",
      {
        "request": request,
        "members": rows,
        "search":  q or "",
        "page":    page,
        "per_page":PER_PAGE,
        "filters": filters,
        "sort_by": sort_by,
        "sort_dir":sort_dir,
        "active_tab":"personnel",
      }
    )

@router.post("/personnel")
def create_personnel(
    firstName: str          = Form(...),
    lastName: str           = Form(...),
    birthdate: str          = Form(...),
    SSN: int                = Form(...),
    medicareCardNumber: str = Form(""),
    telephoneNumber: str    = Form(""),
    address: str            = Form(""),
    city: str               = Form(""),
    province: str           = Form(""),
    postalCode: str         = Form(""),
    emailAddress: str       = Form(""),
    role: str               = Form(None),
    mandate: str            = Form(None),
    startDate: str          = Form(None),
    endDate: str            = Form(None),
    locationName: str       = Form(""),
):
    data = locals()
    try:
        insert(TABLE, data)
    except (OperationalError, IntegrityError) as e:
        msg  = e.args[1]
        safe = urllib.parse.quote_plus(msg)
        return RedirectResponse(f"/personnel?error={safe}", status_code=303)
    return RedirectResponse("/personnel", status_code=303)

@router.post("/personnel/update")
def edit_personnel(
    firstName: str          = Form(...),
    lastName: str           = Form(...),
    birthdate: str          = Form(...),
    SSN: int                = Form(...),
    medicareCardNumber: str = Form(""),
    telephoneNumber: str    = Form(""),
    address: str            = Form(""),
    city: str               = Form(""),
    province: str           = Form(""),
    postalCode: str         = Form(""),
    emailAddress: str       = Form(""),
    role: str               = Form(None),
    mandate: str            = Form(None),
    startDate: str          = Form(None),
    endDate: str            = Form(None),
    locationName: str       = Form(""),
):
    data = {k:v for k,v in locals().items() if k!="SSN"}
    try:
        update(TABLE, PK_COL, SSN, data)
    except (OperationalError, IntegrityError) as e:
        msg  = e.args[1]
        safe = urllib.parse.quote_plus(msg)
        return RedirectResponse(f"/personnel?error={safe}", status_code=303)
    return RedirectResponse("/personnel", status_code=303)

@router.post("/personnel/delete")
def remove_personnel(delete_ssns: list[int] | None = Form(None)):
    if delete_ssns:
        for s in delete_ssns:
            delete(TABLE, PK_COL, s)
    return RedirectResponse("/personnel", status_code=303)

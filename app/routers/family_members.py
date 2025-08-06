import urllib.parse
import pymysql
from pymysql.err import OperationalError, IntegrityError

from fastapi import APIRouter, Request, Form, Query
from fastapi.responses import RedirectResponse

from ..crud import fetch_all, search_all, insert, update, delete

router = APIRouter()

TABLE    = "FamilyMember"
COLUMNS  = [
    "firstName","lastName","dateOfBirth","SSN",
    "medicareCardNumber","telephoneNumber",
    "address","city","province","postalCode","email","location"
]
PK_COL   = "SSN"
PER_PAGE = 10

@router.get("/family-members")
def list_family(
    request: Request,
    q: str | None       = Query(None),
    page: int           = Query(1, ge=1),
    sort_by: str        = Query("lastName"),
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
        "family_member.html",
        {
            "request":     request,
            "members":     rows,
            "search":      q or "",
            "page":        page,
            "per_page":    PER_PAGE,
            "filters":     filters,
            "sort_by":     sort_by,
            "sort_dir":    sort_dir,
            "active_tab":  "family",
        }
    )


@router.post("/family-members")
def create_family(
    firstName: str          = Form(...),
    lastName: str           = Form(...),
    dateOfBirth: str        = Form(...),
    SSN: int                = Form(...),
    medicareCardNumber: str = Form(""),
    telephoneNumber: str    = Form(""),
    address: str            = Form(""),
    city: str               = Form(""),
    province: str           = Form(""),
    postalCode: str         = Form(""),
    email: str              = Form(""),
    location: str           = Form(""),
):
    data = {
        "firstName": firstName,
        "lastName": lastName,
        "dateOfBirth": dateOfBirth,
        "SSN": SSN,
        "medicareCardNumber": medicareCardNumber,
        "telephoneNumber": telephoneNumber,
        "address": address,
        "city": city,
        "province": province,
        "postalCode": postalCode,
        "email": email,
        "location": location,
    }
    try:
        insert(TABLE, data)
    except (OperationalError, IntegrityError) as e:
        msg = e.args[1]
        safe = urllib.parse.quote_plus(msg)
        return RedirectResponse(f"/family-members?error={safe}", status_code=303)

    return RedirectResponse("/family-members", status_code=303)


@router.post("/family-members/update")
def edit_family(
    firstName: str          = Form(...),
    lastName: str           = Form(...),
    dateOfBirth: str        = Form(...),
    SSN: int                = Form(...),
    medicareCardNumber: str = Form(""),
    telephoneNumber: str    = Form(""),
    address: str            = Form(""),
    city: str               = Form(""),
    province: str           = Form(""),
    postalCode: str         = Form(""),
    email: str              = Form(""),
    location: str           = Form(""),
):
    data = {
        "firstName": firstName,
        "lastName": lastName,
        "dateOfBirth": dateOfBirth,
        "medicareCardNumber": medicareCardNumber,
        "telephoneNumber": telephoneNumber,
        "address": address,
        "city": city,
        "province": province,
        "postalCode": postalCode,
        "email": email,
        "location": location,
    }
    try:
        update(TABLE, PK_COL, SSN, data)
    except (OperationalError, IntegrityError) as e:
        msg = e.args[1]
        safe = urllib.parse.quote_plus(msg)
        return RedirectResponse(f"/family-members?error={safe}", status_code=303)

    return RedirectResponse("/family-members", status_code=303)


@router.post("/family-members/delete")
def remove_family(delete_ssns: list[int] | None = Form(None)):
    if delete_ssns:
        for s in delete_ssns:
            delete(TABLE, PK_COL, s)
    return RedirectResponse("/family-members", status_code=303)

# app/routers/secondary_family_members.py

import urllib.parse
import pymysql
from pymysql.err import OperationalError, IntegrityError

from fastapi import APIRouter, Request, Form, Query
from fastapi.responses import RedirectResponse

from ..crud import fetch_all, search_all, insert, update, delete

router = APIRouter()

TABLE    = "secondaryFamilyMember"
COLUMNS  = [
    "firstName",
    "lastName",
    "secondarySSN",
    "telephoneNumber",
    "email",
]
PK_COL   = "secondarySSN"
PER_PAGE = 10

@router.get("/secondary-family-members")
def list_secondary(
    request: Request,
    q: str | None        = Query(None),
    page: int            = Query(1, ge=1),
    sort_by: str | None  = Query(None),
    sort_dir: str        = Query("asc"),
):
    # collect per-column filters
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
        "secondary_family_member.html",
        {
            "request":    request,
            "members":    rows,
            "search":     q or "",
            "page":       page,
            "per_page":   PER_PAGE,
            "filters":    filters,
            "sort_by":    sort_by,
            "sort_dir":   sort_dir,
            "active_tab": "secondary",
        }
    )

@router.post("/secondary-family-members")
def create_secondary(
    firstName: str        = Form(...),
    lastName: str         = Form(...),
    secondarySSN: int     = Form(...),
    telephoneNumber: str  = Form(""),
    email: str            = Form(""),
):
    data = {
        "firstName":        firstName,
        "lastName":         lastName,
        "secondarySSN":     secondarySSN,
        "telephoneNumber":  telephoneNumber,
        "email":            email,
    }
    try:
        insert(TABLE, data)
    except (OperationalError, IntegrityError) as e:
        msg = e.args[1]
        safe = urllib.parse.quote_plus(msg)
        return RedirectResponse(f"/secondary-family-members?error={safe}", status_code=303)

    return RedirectResponse("/secondary-family-members", status_code=303)


@router.post("/secondary-family-members/update")
def edit_secondary(
    firstName: str        = Form(...),
    lastName: str         = Form(...),
    secondarySSN: int     = Form(...),
    telephoneNumber: str  = Form(""),
    email: str            = Form(""),
):
    data = {
        "firstName":        firstName,
        "lastName":         lastName,
        "telephoneNumber":  telephoneNumber,
        "email":            email,
    }
    try:
        update(TABLE, PK_COL, secondarySSN, data)
    except (OperationalError, IntegrityError) as e:
        msg = e.args[1]
        safe = urllib.parse.quote_plus(msg)
        return RedirectResponse(f"/secondary-family-members?error={safe}", status_code=303)

    return RedirectResponse("/secondary-family-members", status_code=303)


@router.post("/secondary-family-members/delete")
def remove_secondary(delete_ssns: list[int] | None = Form(None)):
    if delete_ssns:
        for ssn in delete_ssns:
            delete(TABLE, PK_COL, ssn)
    return RedirectResponse("/secondary-family-members", status_code=303)
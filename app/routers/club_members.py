import urllib.parse
import pymysql
from pymysql.err import OperationalError, IntegrityError

from fastapi import APIRouter, Request, Form, Query
from fastapi.responses import RedirectResponse

from ..crud import fetch_all, search_all, insert, update, delete

router = APIRouter()

TABLE    = "ClubMember"
COLUMNS  = [
    "clubMembershipNumber",
    "firstName",
    "lastName",
    "dateOfBirth",
    "height",
    "weight",
    "SSN",
    "medicareCardNumber",
    "telephoneNumber",
    "address",
    "city",
    "province",
    "postalCode",
    "location",
    "familyMember",
    "secondaryFamilyMemberSSN",
    "gender",
    "relationship",
    "secondaryRelationship",
    "email",
]
PK_COL   = "clubMembershipNumber"
PER_PAGE = 10

@router.get("/club-members")
def list_club(
    request: Request,
    q: str | None        = Query(None),
    page: int            = Query(1, ge=1),
    sort_by: str | None  = Query(None),
    sort_dir: str        = Query("asc"),
):
    filters = {
        key.removeprefix("filter_"): val
        for key, val in request.query_params.items()
        if key.startswith("filter_") and val
    }

    if q:
        rows = search_all(TABLE, COLUMNS, sort_by, sort_dir, page, PER_PAGE, q)
    else:
        rows = fetch_all(TABLE, COLUMNS, sort_by, sort_dir, page, PER_PAGE, filters or None)

    return request.scope["templates"].TemplateResponse(
        "club_member.html",
        {
            "request":    request,
            "members":    rows,
            "search":     q or "",
            "page":       page,
            "per_page":   PER_PAGE,
            "filters":    filters,
            "sort_by":    sort_by,
            "sort_dir":   sort_dir,
            "active_tab": "club",
        }
    )

@router.post("/club-members")
def create_club(
    firstName: str        = Form(...),
    lastName: str         = Form(...),
    dateOfBirth: str      = Form(...),
    height: float         = Form(0.0),
    weight: float         = Form(0.0),
    SSN: int              = Form(...),
    medicareCardNumber: str = Form(""),
    telephoneNumber: str  = Form(""),
    address: str          = Form(""),
    city: str             = Form(""),
    province: str         = Form(""),
    postalCode: str       = Form(""),
    location: str         = Form(""),
    familyMember: int | None            = Form(None),
    secondaryFamilyMemberSSN: int | None = Form(None),
    gender: str | None     = Form(None),
    relationship: str | None = Form(None),
    secondaryRelationship: str | None = Form(None),
    email: str             = Form(...),
):
    data = {
        "firstName": firstName,
        "lastName": lastName,
        "dateOfBirth": dateOfBirth,
        "height": height,
        "weight": weight,
        "SSN": SSN,
        "medicareCardNumber": medicareCardNumber,
        "telephoneNumber": telephoneNumber,
        "address": address,
        "city": city,
        "province": province,
        "postalCode": postalCode,
        "location": location,
        "familyMember": familyMember,
        "secondaryFamilyMemberSSN": secondaryFamilyMemberSSN,
        "gender": gender,
        "relationship": relationship,
        "secondaryRelationship": secondaryRelationship,
        "email": email,
    }
    try:
        insert(TABLE, data)
    except (OperationalError, IntegrityError) as e:
        msg = e.args[1]
        safe = urllib.parse.quote_plus(msg)
        return RedirectResponse(f"/club-members?error={safe}", status_code=303)
    return RedirectResponse("/club-members", status_code=303)

@router.post("/club-members/update")
def edit_club(
    clubMembershipNumber: int = Form(...),
    firstName: str            = Form(...),
    lastName: str             = Form(...),
    dateOfBirth: str          = Form(...),
    height: float             = Form(0.0),
    weight: float             = Form(0.0),
    SSN: int                  = Form(...),
    medicareCardNumber: str   = Form(""),
    telephoneNumber: str      = Form(""),
    address: str              = Form(""),
    city: str                 = Form(""),
    province: str             = Form(""),
    postalCode: str           = Form(""),
    location: str             = Form(""),
    familyMember: int | None            = Form(None),
    secondaryFamilyMemberSSN: int | None = Form(None),
    gender: str | None        = Form(None),
    relationship: str | None  = Form(None),
    secondaryRelationship: str | None = Form(None),
    email: str                = Form(...),
):
    data = {
        "firstName": firstName,
        "lastName": lastName,
        "dateOfBirth": dateOfBirth,
        "height": height,
        "weight": weight,
        "SSN": SSN,
        "medicareCardNumber": medicareCardNumber,
        "telephoneNumber": telephoneNumber,
        "address": address,
        "city": city,
        "province": province,
        "postalCode": postalCode,
        "location": location,
        "familyMember": familyMember,
        "secondaryFamilyMemberSSN": secondaryFamilyMemberSSN,
        "gender": gender,
        "relationship": relationship,
        "secondaryRelationship": secondaryRelationship,
        "email": email,
    }
    try:
        update(TABLE, PK_COL, clubMembershipNumber, data)
    except (OperationalError, IntegrityError) as e:
        msg = e.args[1]
        safe = urllib.parse.quote_plus(msg)
        return RedirectResponse(f"/club-members?error={safe}", status_code=303)
    return RedirectResponse("/club-members", status_code=303)

@router.post("/club-members/delete")
def remove_club(delete_ids: list[int] | None = Form(None)):
    if delete_ids:
        for i in delete_ids:
            delete(TABLE, PK_COL, i)
    return RedirectResponse("/club-members", status_code=303)

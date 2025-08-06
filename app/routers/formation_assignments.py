import urllib.parse
from pymysql.err import OperationalError, IntegrityError
from fastapi import APIRouter, Request, Form, Query
from fastapi.responses import RedirectResponse

from ..crud import fetch_all, search_all, insert
from ..db import get_db_connection

router = APIRouter()

TABLE    = "FormationAssignment"
COLUMNS  = ["formationID", "clubMembershipNumber", "teamName", "role"]
PER_PAGE = 10

@router.get("/formation-assignments")
def list_assignments(
    request: Request,
    q: str | None        = Query(None),
    page: int            = Query(1, ge=1),
    sort_by: str | None  = Query(None),
    sort_dir: str        = Query("asc"),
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
        "formation_assignment.html",
        {
            "request":    request,
            "assignments":rows,
            "search":     q or "",
            "page":       page,
            "per_page":   PER_PAGE,
            "filters":    filters,
            "sort_by":    sort_by,
            "sort_dir":   sort_dir,
            "active_tab": "formation-assignments",
        }
    )

@router.post("/formation-assignments")
def create_assignment(
    formationID:           int    = Form(...),
    clubMembershipNumber:  int    = Form(...),
    teamName:              str    = Form(...),
    role:                  str    = Form(...),
):
    data = {
        "formationID":          formationID,
        "clubMembershipNumber": clubMembershipNumber,
        "teamName":             teamName,
        "role":                 role,
    }
    try:
        insert(TABLE, data)
    except (OperationalError, IntegrityError) as e:
        safe = urllib.parse.quote_plus(e.args[1])
        return RedirectResponse(f"/formation-assignments?error={safe}", status_code=303)
    return RedirectResponse("/formation-assignments", status_code=303)

@router.post("/formation-assignments/update")
def edit_assignment(
    formationID:          int = Form(...),
    clubMembershipNumber: int = Form(...),
    role:                 str = Form(...),
):
    # only role is editable
    try:
        with get_db_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                "UPDATE FormationAssignment SET role=%s "
                "WHERE formationID=%s AND clubMembershipNumber=%s",
                (role, formationID, clubMembershipNumber)
            )
            conn.commit()
    except (OperationalError, IntegrityError) as e:
        safe = urllib.parse.quote_plus(e.args[1])
        return RedirectResponse(f"/formation-assignments?error={safe}", status_code=303)
    return RedirectResponse("/formation-assignments", status_code=303)

@router.post("/formation-assignments/delete")
def remove_assignments(delete_keys: list[str] | None = Form(None)):
    if delete_keys:
        with get_db_connection() as conn:
            cur = conn.cursor()
            for key in delete_keys:
                fid, mem = key.split("|",1)
                cur.execute(
                    "DELETE FROM FormationAssignment WHERE formationID=%s AND clubMembershipNumber=%s",
                    (fid, mem)
                )
            conn.commit()
    return RedirectResponse("/formation-assignments", status_code=303)

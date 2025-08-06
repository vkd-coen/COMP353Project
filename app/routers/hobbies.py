import urllib.parse
from pymysql.err import OperationalError, IntegrityError
from fastapi import APIRouter, Request, Form, Query
from fastapi.responses import RedirectResponse

from ..crud import fetch_all, search_all, insert
from ..db import get_db_connection

router = APIRouter()

TABLE    = "Hobbies"
COLUMNS  = ["clubMembershipNumber", "hobby"]
PER_PAGE = 10

@router.get("/hobbies")
def list_hobbies(
    request: Request,
    q: str | None        = Query(None),
    page: int            = Query(1, ge=1),
    sort_by: str | None  = Query(None),
    sort_dir: str        = Query("asc"),
):
    # per-column filters
    filters = {
        key.removeprefix("filter_"): val
        for key,val in request.query_params.items()
        if key.startswith("filter_") and val
    }

    if q:
        rows = search_all(TABLE, COLUMNS, sort_by, sort_dir, page, PER_PAGE, q)
    else:
        rows = fetch_all(TABLE, COLUMNS, sort_by, sort_dir, page, PER_PAGE, filters or None)

    return request.scope["templates"].TemplateResponse(
        "hobbies.html",
        {
            "request":    request,
            "hobbies":    rows,
            "search":     q or "",
            "page":       page,
            "per_page":   PER_PAGE,
            "filters":    filters,
            "sort_by":    sort_by,
            "sort_dir":   sort_dir,
            "active_tab": "hobbies",
        }
    )


@router.post("/hobbies")
def create_hobbies(
    clubMembershipNumber: int = Form(...),
    hobby:                str = Form(...),
):
    data = {"clubMembershipNumber": clubMembershipNumber, "hobby": hobby}
    try:
        insert(TABLE, data)
    except (OperationalError, IntegrityError) as e:
        safe = urllib.parse.quote_plus(e.args[1])
        return RedirectResponse(f"/hobbies?error={safe}", status_code=303)
    return RedirectResponse("/hobbies", status_code=303)


@router.post("/hobbies/update")
def edit_hobbies(
    originalClubMembershipNumber: int = Form(...),
    originalHobby:               str = Form(...),
    clubMembershipNumber:        int = Form(...),
    hobby:                       str = Form(...),
):
    try:
        with get_db_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                "UPDATE Hobbies "
                "SET clubMembershipNumber=%s, hobby=%s "
                "WHERE clubMembershipNumber=%s AND hobby=%s",
                (
                  clubMembershipNumber,
                  hobby,
                  originalClubMembershipNumber,
                  originalHobby
                )
            )
            conn.commit()
    except (OperationalError, IntegrityError) as e:
        safe = urllib.parse.quote_plus(e.args[1])
        return RedirectResponse(f"/hobbies?error={safe}", status_code=303)
    return RedirectResponse("/hobbies", status_code=303)


@router.post("/hobbies/delete")
def remove_hobbies(delete_keys: list[str] | None = Form(None)):
    if delete_keys:
        try:
            with get_db_connection() as conn:
                cur = conn.cursor()
                for key in delete_keys:
                    club_id, hobby_name = key.split("|", 1)
                    cur.execute(
                        "DELETE FROM Hobbies "
                        "WHERE clubMembershipNumber=%s AND hobby=%s",
                        (club_id, hobby_name)
                    )
                conn.commit()
        except (OperationalError, IntegrityError) as e:
            safe = urllib.parse.quote_plus(e.args[1])
            return RedirectResponse(f"/hobbies?error={safe}", status_code=303)
    return RedirectResponse("/hobbies", status_code=303)

import urllib.parse
from pymysql.err import OperationalError, IntegrityError
from fastapi import APIRouter, Request, Form, Query
from fastapi.responses import RedirectResponse

from ..crud import fetch_all, search_all, insert, update, delete

router = APIRouter()

TABLE    = "Team"
COLUMNS  = ["teamName", "clubLocation", "headCoach"]
PK_COL   = "teamName"
PER_PAGE = 10

@router.get("/teams")
def list_teams(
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
        "teams.html",
        {
            "request":       request,
            "teams":         rows,
            "search":        q or "",
            "page":          page,
            "per_page":      PER_PAGE,
            "filters":       filters,
            "sort_by":       sort_by,
            "sort_dir":      sort_dir,
            "active_tab":    "teams",
        }
    )


@router.post("/teams")
def create_team(
    teamName:     str = Form(...),
    clubLocation: str = Form(...),
    headCoach:    int = Form(...),
):
    data = {
        "teamName":     teamName,
        "clubLocation": clubLocation,
        "headCoach":    headCoach,
    }
    try:
        insert(TABLE, data)
    except (OperationalError, IntegrityError) as e:
        safe = urllib.parse.quote_plus(e.args[1])
        return RedirectResponse(f"/teams?error={safe}", status_code=303)
    return RedirectResponse("/teams", status_code=303)


@router.post("/teams/update")
def edit_team(
    teamName:     str = Form(...),
    clubLocation: str = Form(...),
    headCoach:    int = Form(...),
):
    data = {
        "clubLocation": clubLocation,
        "headCoach":    headCoach,
    }
    try:
        update(TABLE, PK_COL, teamName, data)
    except (OperationalError, IntegrityError) as e:
        safe = urllib.parse.quote_plus(e.args[1])
        return RedirectResponse(f"/teams?error={safe}", status_code=303)
    return RedirectResponse("/teams", status_code=303)


@router.post("/teams/delete")
def remove_teams(delete_names: list[str] | None = Form(None)):
    if delete_names:
        for name in delete_names:
            delete(TABLE, PK_COL, name)
    return RedirectResponse("/teams", status_code=303)

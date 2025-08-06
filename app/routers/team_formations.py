import urllib.parse
import pymysql
from pymysql.err import OperationalError, IntegrityError

from fastapi import APIRouter, Request, Form, Query
from fastapi.responses import RedirectResponse

from ..crud import fetch_all, search_all, insert, update, delete

router = APIRouter()

TABLE    = "TeamFormation"
COLUMNS  = [
    "formationID","teamName","opponentTeam","address","clubLocation",
    "score","result","Type","startTime","endTime","date"
]
PK_COL   = "formationID"
PER_PAGE = 10

@router.get("/team-formations")
def list_formations(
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
      "team_formation.html",
      {
        "request":    request,
        "items":      rows,
        "search":     q or "",
        "page":       page,
        "per_page":   PER_PAGE,
        "filters":    filters,
        "sort_by":    sort_by,
        "sort_dir":   sort_dir,
        "active_tab":"formations",
      }
    )

@router.post("/team-formations")
def create_formation(
    teamName: str       = Form(...),
    opponentTeam: str   = Form(...),
    address: str        = Form(""),
    clubLocation: str   = Form(""),
    score: str          = Form(""),
    result: str         = Form(None),
    Type: str           = Form(None),
    startTime: str      = Form(...),
    endTime: str        = Form(...),
    date: str           = Form(...),
):
    data = locals()
    try:
        insert(TABLE, data)
    except (OperationalError, IntegrityError) as e:
        msg  = e.args[1]
        safe = urllib.parse.quote_plus(msg)
        return RedirectResponse(f"/team-formations?error={safe}", status_code=303)
    return RedirectResponse("/team-formations", status_code=303)

@router.post("/team-formations/update")
def edit_formation(
    formationID: int    = Form(...),
    teamName: str       = Form(...),
    opponentTeam: str   = Form(...),
    address: str        = Form(""),
    clubLocation: str   = Form(""),
    score: str          = Form(""),
    result: str         = Form(None),
    Type: str           = Form(None),
    startTime: str      = Form(...),
    endTime: str        = Form(...),
    date: str           = Form(...),
):
    data = {k:v for k,v in locals().items() if k!="formationID"}
    try:
        update(TABLE, PK_COL, formationID, data)
    except (OperationalError, IntegrityError) as e:
        msg  = e.args[1]
        safe = urllib.parse.quote_plus(msg)
        return RedirectResponse(f"/team-formations?error={safe}", status_code=303)
    return RedirectResponse("/team-formations", status_code=303)

@router.post("/team-formations/delete")
def remove_formation(delete_ids: list[int] | None = Form(None)):
    if delete_ids:
        for i in delete_ids:
            delete(TABLE, PK_COL, i)
    return RedirectResponse("/team-formations", status_code=303)

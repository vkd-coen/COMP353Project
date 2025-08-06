import urllib.parse
from pymysql.err import OperationalError, IntegrityError
from fastapi import APIRouter, Request, Form, Query
from fastapi.responses import RedirectResponse

from ..crud import fetch_all, search_all, insert
from ..db import get_db_connection

router = APIRouter()

TABLE    = "TeamMember"
COLUMNS  = ["teamName", "clubMembershipNumber", "role"]
PER_PAGE = 10

@router.get("/team-members")
def list_team_members(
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
        "team_member.html",
        {
            "request":    request,
            "members":    rows,
            "search":     q or "",
            "page":       page,
            "per_page":   PER_PAGE,
            "filters":    filters,
            "sort_by":    sort_by,
            "sort_dir":   sort_dir,
            "active_tab": "team-members",
        }
    )


@router.post("/team-members")
def create_team_member(
    teamName:             str = Form(...),
    clubMembershipNumber: int = Form(...),
    role:                 str = Form(...),
):
    data = {
        "teamName":             teamName,
        "clubMembershipNumber": clubMembershipNumber,
        "role":                 role,
    }
    try:
        insert(TABLE, data)
    except (OperationalError, IntegrityError) as e:
        safe = urllib.parse.quote_plus(e.args[1])
        return RedirectResponse(f"/team-members?error={safe}", status_code=303)
    return RedirectResponse("/team-members", status_code=303)


@router.post("/team-members/update")
def edit_team_member(
    originalTeamName:             str = Form(...),
    originalClubMembershipNumber: int = Form(...),
    role:                         str = Form(...),
):
    # only allow changing the role
    try:
        with get_db_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                "UPDATE TeamMember SET role=%s "
                "WHERE teamName=%s AND clubMembershipNumber=%s",
                (role, originalTeamName, originalClubMembershipNumber)
            )
            conn.commit()
    except (OperationalError, IntegrityError) as e:
        safe = urllib.parse.quote_plus(e.args[1])
        return RedirectResponse(f"/team-members?error={safe}", status_code=303)
    return RedirectResponse("/team-members", status_code=303)


@router.post("/team-members/delete")
def remove_team_members(delete_keys: list[str] | None = Form(None)):
    if delete_keys:
        try:
            with get_db_connection() as conn:
                cur = conn.cursor()
                for key in delete_keys:
                    team, member = key.split("|", 1)
                    cur.execute(
                        "DELETE FROM TeamMember WHERE teamName=%s AND clubMembershipNumber=%s",
                        (team, member)
                    )
                conn.commit()
        except (OperationalError, IntegrityError) as e:
            safe = urllib.parse.quote_plus(e.args[1])
            return RedirectResponse(f"/team-members?error={safe}", status_code=303)
    return RedirectResponse("/team-members", status_code=303)

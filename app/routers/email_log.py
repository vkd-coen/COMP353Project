import urllib.parse
from pymysql.err import OperationalError, IntegrityError
from fastapi import APIRouter, Request, Form, Query
from fastapi.responses import RedirectResponse

from ..crud import fetch_all, search_all, insert, update, delete

router = APIRouter()

TABLE    = "emailLog"
COLUMNS  = ["emailID", "teamName", "sender", "receiver", "subject", "content", "formationID", "emailDate"]
PK_COL   = "emailID"
PER_PAGE = 10

@router.get("/email-log")
def list_emails(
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
        "email_log.html",
        {
            "request":    request,
            "emails":     rows,
            "search":     q or "",
            "page":       page,
            "per_page":   PER_PAGE,
            "filters":    filters,
            "sort_by":    sort_by,
            "sort_dir":   sort_dir,
            "active_tab": "email-log",
        }
    )

@router.post("/email-log")
def create_email(
    teamName:     str = Form(...),
    sender:       str = Form(...),
    receiver:     str = Form(...),
    subject:      str = Form(...),
    content:      str = Form(...),
    formationID:  int = Form(...),
    emailDate:    str = Form(...),
):
    data = {
        "teamName":    teamName,
        "sender":      sender,
        "receiver":    receiver,
        "subject":     subject,
        "content":     content,
        "formationID": formationID,
        "emailDate":   emailDate,
    }
    try:
        insert(TABLE, data)
    except (OperationalError, IntegrityError) as e:
        safe = urllib.parse.quote_plus(e.args[1])
        return RedirectResponse(f"/email-log?error={safe}", status_code=303)
    return RedirectResponse("/email-log", status_code=303)

@router.post("/email-log/update")
def edit_email(
    emailID:      int = Form(...),
    teamName:     str = Form(...),
    sender:       str = Form(...),
    receiver:     str = Form(...),
    subject:      str = Form(...),
    content:      str = Form(...),
    formationID:  int = Form(...),
    emailDate:    str = Form(...),
):
    data = {
        "teamName":    teamName,
        "sender":      sender,
        "receiver":    receiver,
        "subject":     subject,
        "content":     content,
        "formationID": formationID,
        "emailDate":   emailDate,
    }
    try:
        update(TABLE, PK_COL, emailID, data)
    except (OperationalError, IntegrityError) as e:
        safe = urllib.parse.quote_plus(e.args[1])
        return RedirectResponse(f"/email-log?error={safe}", status_code=303)
    return RedirectResponse("/email-log", status_code=303)

@router.post("/email-log/delete")
def remove_emails(delete_ids: list[int] | None = Form(None)):
    if delete_ids:
        for eid in delete_ids:
            delete(TABLE, PK_COL, eid)
    return RedirectResponse("/email-log", status_code=303)

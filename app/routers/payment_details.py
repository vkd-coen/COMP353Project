import urllib.parse
from pymysql.err import OperationalError, IntegrityError
from fastapi import APIRouter, Request, Form, Query
from fastapi.responses import RedirectResponse

from ..crud import fetch_all, search_all, insert, update, delete

router = APIRouter()

TABLE    = "PaymentDetails"
COLUMNS  = [
    "paymentId",
    "clubMembershipNumber",
    "paymentDate",
    "amountOfPayment",
    "methodOfPayment",
    "dateOfMembershipPayment",
    "locationName",
]
PK_COL   = "paymentId"
PER_PAGE = 10

@router.get("/payment-details")
def list_payments(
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
        "payment_details.html",
        {
            "request":    request,
            "payments":   rows,
            "search":     q or "",
            "page":       page,
            "per_page":   PER_PAGE,
            "filters":    filters,
            "sort_by":    sort_by,
            "sort_dir":   sort_dir,
            "active_tab": "payments",
        }
    )


@router.post("/payment-details")
def create_payment(
    clubMembershipNumber:    int     = Form(...),
    paymentDate:             str     = Form(...),
    amountOfPayment:         float   = Form(...),
    methodOfPayment:         str     = Form(...),
    dateOfMembershipPayment: str     = Form(""),
    locationName:            str     = Form(""),
):
    data = {
        "clubMembershipNumber":    clubMembershipNumber,
        "paymentDate":             paymentDate,
        "amountOfPayment":         amountOfPayment,
        "methodOfPayment":         methodOfPayment,
        "dateOfMembershipPayment": dateOfMembershipPayment,
        "locationName":            locationName or None,
    }
    try:
        insert(TABLE, data)
    except (OperationalError, IntegrityError) as e:
        safe = urllib.parse.quote_plus(e.args[1])
        return RedirectResponse(f"/payment-details?error={safe}", status_code=303)
    return RedirectResponse("/payment-details", status_code=303)


@router.post("/payment-details/update")
def edit_payment(
    paymentId:                int     = Form(...),
    clubMembershipNumber:    int     = Form(...),
    paymentDate:             str     = Form(...),
    amountOfPayment:         float   = Form(...),
    methodOfPayment:         str     = Form(...),
    dateOfMembershipPayment: str     = Form(""),
    locationName:            str     = Form(""),
):
    data = {
        "clubMembershipNumber":    clubMembershipNumber,
        "paymentDate":             paymentDate,
        "amountOfPayment":         amountOfPayment,
        "methodOfPayment":         methodOfPayment,
        "dateOfMembershipPayment": dateOfMembershipPayment,
        "locationName":            locationName or None,
    }
    try:
        update(TABLE, PK_COL, paymentId, data)
    except (OperationalError, IntegrityError) as e:
        safe = urllib.parse.quote_plus(e.args[1])
        return RedirectResponse(f"/payment-details?error={safe}", status_code=303)
    return RedirectResponse("/payment-details", status_code=303)


@router.post("/payment-details/delete")
def remove_payments(delete_ids: list[int] | None = Form(None)):
    if delete_ids:
        for pid in delete_ids:
            delete(TABLE, PK_COL, pid)
    return RedirectResponse("/payment-details", status_code=303)

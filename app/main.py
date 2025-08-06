from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .routers import locations, family_members, secondary_family_members, club_members, personnel, team_formations, hobbies, payment_details, teams, team_members, email_log, formation_assignments
import urllib.parse
from fastapi.exceptions import RequestValidationError
from fastapi.responses import RedirectResponse
from fastapi import Request


app = FastAPI()
templates = Jinja2Templates(directory="app/templates")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# make templates accessible in endpoints
@app.middleware("http")
async def add_templates(request, call_next):
    request.scope["templates"] = templates
    return await call_next(request)

@app.get("/", include_in_schema=False)
def read_home(request: Request):
    # renders home.html with the "home" tab active
    return templates.TemplateResponse("home.html", {
        "request": request,
        "active_tab": "home"
    })

app.include_router(locations.router)
app.include_router(family_members.router)
app.include_router(secondary_family_members.router)
app.include_router(club_members.router)
app.include_router(personnel.router)
app.include_router(team_formations.router)
app.include_router(hobbies.router)
app.include_router(payment_details.router)
app.include_router(teams.router)
app.include_router(team_members.router)
app.include_router(email_log.router)
app.include_router(formation_assignments.router)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    # pick the first error message
    msg = exc.errors()[0]["msg"]
    safe = urllib.parse.quote_plus(msg)
    # preserve the path so /locations or /family-members works
    return RedirectResponse(f"{request.url.path}?error={safe}", status_code=303)

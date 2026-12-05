from base64 import b64decode
from binascii import Error as DecodeError
from hmac import compare_digest
from html import escape
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles

from app.api.tickets import router as tickets_router
from app.core.config import get_settings

settings = get_settings()
password = settings.dashboard_password
if settings.environment == "production" and not (
    password and password.get_secret_value() and settings.database_url.startswith("postgresql+psycopg://")
):
    raise RuntimeError("Production requires a dashboard password and PostgreSQL.")

app = FastAPI(
    title=settings.app_name,
    description=(
        "Intelligent and security-focused customer support classification system."
    ),
    version=settings.app_version,
)

app.include_router(
    tickets_router,
    prefix=settings.api_v1_prefix,
)


@app.get("/", tags=["System"])
def root() -> dict[str, str]:
    return {
        "application": settings.app_name,
        "status": "running",
    }


@app.get("/health", tags=["System"])
def health_check() -> dict[str, str]:
    return {
        "status": "healthy",
        "environment": settings.environment,
    }


web = Path(__file__).with_name("web")
app.mount("/assets", StaticFiles(directory=web), name="assets")


@app.get("/dashboard", include_in_schema=False)
def dashboard(request: Request) -> HTMLResponse:
    template = (web / "index.html").read_text(encoding="utf-8")
    prefix = request.scope.get("root_path", "") + settings.api_v1_prefix
    return HTMLResponse(template.replace("__API_PREFIX__", escape(prefix, quote=True)))



@app.middleware("http")
async def require_dashboard_password(request: Request, call_next):
    if not password or not password.get_secret_value() or request.url.path == "/health":
        return await call_next(request)

    scheme, _, token = request.headers.get("authorization", "").partition(" ")
    supplied = b""
    if scheme.lower() == "basic":
        try:
            user, separator, secret = b64decode(token, validate=True).partition(b":")
            if separator and user == b"admin":
                supplied = secret
        except (ValueError, DecodeError):
            pass

    if compare_digest(supplied, password.get_secret_value().encode("utf-8")):
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        return response

    return Response(status_code=401, headers={"WWW-Authenticate": 'Basic realm="Cyber Assistant AI"'})


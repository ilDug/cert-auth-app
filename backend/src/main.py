from datetime import datetime

import fastapi
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from icecream import ic

from core.config import CORS, get_settings
from core.handlers.exception_handlers import (
    PKI_error_handler,
    http_rewrite_header_handler,
    validation_exception_handler,
)
from core.middlewares import SecurityTokenMiddleware
from core.paths import get_paths
from core.version import API_VERSION
from models import PKIException
from routers import certificates_router, pki_router
from services.inspector import clear_inspector_cache, scan_pki

ic.configureOutput(includeContext=True)

app = FastAPI(
    title="Cert Auth App",
    description="A FastAPI application for certificate Authority.",
    version=API_VERSION,
)


# EXCEPTION HANDLERS
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(PKIException, PKI_error_handler)
app.add_exception_handler(HTTPException, http_rewrite_header_handler)


# MIDDLEWARE
app.add_middleware(CORSMiddleware, **CORS)
if get_settings().MODE == "production":
    app.add_middleware(SecurityTokenMiddleware, token=get_settings().SECURITY_TOKEN)


@app.middleware("http")
async def check_pki(request: Request, call_next):
    if request.url.path.startswith("/api"):
        try:
            scan_pki(get_paths(), request)
        except PKIException as exc:
            clear_inspector_cache()
            return await PKI_error_handler(request, exc)
        except Exception:
            clear_inspector_cache()
            raise

    return await call_next(request)


# ROUTERS
app.include_router(pki_router, prefix="/api")
app.include_router(certificates_router, prefix="/api")


# FRONTEND
if get_settings().MODE != "production":
    app.frontend("/", directory=get_settings().FRONTEND_PATH, fallback="index.html")


#  STATIC FILES
# app.mount("/assets", StaticFiles(directory=ASSETS_PATH), name="static_media")


@app.get("/info", response_class=PlainTextResponse)
def get_info():
    return f"""API SERVER RUNNING... FASTAPI {fastapi.__version__}
App version: {app.version}.
Server time: {datetime.now()} (isoformat: {datetime.now().isoformat() })
MODE: {get_settings().MODE}
"""


@app.get("/health-check")
async def health_check():
    return True

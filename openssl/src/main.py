from datetime import datetime
from core.config import CORS, get_settings, AppConfig
from core.paths import get_paths, AppPaths
from core.handlers.exception_handlers import (
    http_rewrite_header_handler,
    validation_exception_handler,
    PKI_error_handler,
)
from core.middlewares import SecurityTokenMiddleware
from core.version import API_VERSION
from models import PKIException
from routers import pki_router

import fastapi
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from icecream import ic
from services.inspector import scan_pki, clear_inspector_cache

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
# app.add_middleware(SecurityTokenMiddleware, token=get_settings().SECURITY_TOKEN)


@app.middleware("http")
async def check_pki(request: Request, call_next):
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
# app.include_router(display_router, prefix="/api")
# app.include_router(generate_router, prefix="/api")
# app.include_router(pki_utils_router, prefix="/api")
# app.include_router(erase_router, prefix="/api")


# FRONTEND
# app.frontend("/", directory=settings.NG_PATH, fallback="index.html")

#  STATIC FILES
# app.mount("/assets", StaticFiles(directory=ASSETS_PATH), name="static_media")


@app.get("/info", response_class=PlainTextResponse)
def get_info():
    return f"""API SERVER RUNNING... FASTAPI {fastapi.__version__}
App version: {app.version}.
Server time: {datetime.now()} (isoformat: {datetime.now().isoformat() })
"""


@app.get("/health-check")
async def health_check():
    return True

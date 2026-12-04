from typing import Annotated, Literal

from fastapi import APIRouter

from core.paths import AppPaths
from services.pki import Pki

router = APIRouter()

IssuesType = Literal["server", "client"]


@router.get("/{type}/certificates")
async def list_certificates(type: IssuesType, paths: AppPaths):
    pki = Pki(paths, str(type).upper())
    certificates = await pki.list_certificates()
    return certificates

@router.get("/{type}/keys")
async def list_keys(type: IssuesType, paths: AppPaths):
    pki = Pki(paths, str(type).upper())
    keys = pki.list_keys()
    return keys

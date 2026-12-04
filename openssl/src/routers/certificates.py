from typing import Annotated, Literal

from fastapi import APIRouter, Path, Query, Body, HTTPException

from core.paths import AppPaths
from services.pki import Pki
from services.issuer import CertificateAuthority
from models import LeafCertificateInputModel, PKIException

router = APIRouter()

IssuesType = Literal["server", "client"]


@router.get("/{type}/certificates")
async def list_certificates(type: Annotated[IssuesType, Path()], paths: AppPaths):
    pki = Pki(paths, str(type).upper())
    certificates = await pki.list_certificates()
    return certificates


@router.post("/{type}/certificates")
async def create_certificate(
    paths: AppPaths,
    type: Annotated[IssuesType, Path()],
    cert: Annotated[LeafCertificateInputModel, Body()],
    force: Annotated[bool, Query()] = False,
):
    ca = CertificateAuthority(paths, str(type).upper())
    try:
        ca.issue_certificate(cert, force)
        return True
    except PKIException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{type}/keys")
async def list_keys(type: Annotated[IssuesType, Path()], paths: AppPaths):
    pki = Pki(paths, str(type).upper())
    keys = pki.list_keys()
    return keys

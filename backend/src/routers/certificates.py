from typing import Annotated

from fastapi import APIRouter, Body, HTTPException, Path, Query

from core.paths import AppPaths, IssuesDir, IssuesType
from models import LeafCertificateInputModel, PKIException, Certificate, CertificateInfo
from services.handler import CertHandler
from services.issuer import CertificateAuthority
from services.pki import Pki

router = APIRouter()


@router.get("/{type}/certificates")
async def list_certificates(
    type: IssuesType,
    paths: AppPaths,
) -> list[Certificate | CertificateInfo]:
    pki = Pki(paths, type)
    certificates = await pki.list_certificates()
    return certificates


@router.post("/{type}/certificates")
async def create_certificate(
    paths: AppPaths,
    type: IssuesType,
    cert: Annotated[LeafCertificateInputModel, Body()],
    force: Annotated[bool, Query()] = False,
) -> bool:
    ca = CertificateAuthority(paths, type)
    try:
        ca.issue_certificate(cert, force)
        return True
    except (PKIException, HTTPException):
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{type}/certificates/{common_name}")
async def get_certificate(dir: IssuesDir, common_name: Annotated[str, Path()]):
    try:

        handler = CertHandler(common_name, dir)
        cert = handler.get_certificate(with_pem_output=True)
        return cert
    except PKIException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{type}/keys")
async def list_keys(type: IssuesType, paths: AppPaths):
    pki = Pki(paths, type)
    keys = pki.list_keys()
    return keys


@router.delete("/{type}/certificates/{common_name}")
async def delete_certificate(
    dir: IssuesDir,
    common_name: Annotated[str, Path()],
) -> bool:
    handler = CertHandler(common_name, dir)
    handler.delete()
    return True

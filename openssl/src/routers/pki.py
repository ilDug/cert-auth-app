from fastapi import APIRouter
from icecream import ic

from core.paths import AppPaths
from services.scaffolder import Scaffolder
from services.architect import Architect
from services.builder import RootCABuilder, IntermediateCABuilder
from models.certificate_input import CertificateInputModel

router = APIRouter()


@router.post("/pki/root")
def install_pki(paths: AppPaths, input: CertificateInputModel):
    ic("Installing PKI root")
    Scaffolder(paths).cleanup().setup().db_files()
    Architect(paths).root_config(input)
    RootCABuilder(paths).build()
    return {"PKI": "recreated", "Root": "generated", "CA": input.common_name}


@router.post("/pki/intermediate")
def install_intermediate_pki(paths: AppPaths, input: CertificateInputModel):
    ic("Installing PKI intermediate", input)
    Architect(paths).intermediate_config(input)
    IntermediateCABuilder(paths).build()
    return {"PKI": "recreated", "Intermediate": "generated", "CA": input.common_name}

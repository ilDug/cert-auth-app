from fastapi import APIRouter, BackgroundTasks, UploadFile, HTTPException
from icecream import ic
from fastapi.responses import FileResponse, PlainTextResponse

from core.paths import AppPaths
from core.utils import cleanup_tmp_file
from services.scaffolder import Scaffolder
from services.architect import Architect
from services.builder import RootCABuilder, IntermediateCABuilder
from services.pki import Pki
from services.importer import Importer
from models import CertificateInputModel, RootPackage

router = APIRouter()


@router.post("/pki/root")
def install_pki(paths: AppPaths, input: CertificateInputModel):
    ic("Installing PKI root")
    Scaffolder(paths).cleanup().setup().db_files()
    Architect(paths).root_config(input)
    RootCABuilder(paths).build()
    return {"PKI": "recreated", "Root": "generated", "CA": input.common_name}


@router.get("/pki/root/download", response_class=FileResponse)
def download_root_ca(paths: AppPaths, background_tasks: BackgroundTasks):
    pki = Pki(paths)
    zip_path = pki.download_root()
    background_tasks.add_task(cleanup_tmp_file, zip_path)
    return FileResponse(
        path=zip_path,
        filename=zip_path.name,
        media_type="application/zip",
    )


@router.post("/pki/intermediate")
def install_intermediate_ca(paths: AppPaths, input: CertificateInputModel):
    ic("Installing PKI intermediate", input)
    Architect(paths).intermediate_config(input)
    IntermediateCABuilder(paths).build()
    return {"PKI": "recreated", "Intermediate": "generated", "CA": input.common_name}


@router.get("/pki/intermediate", response_class=PlainTextResponse)
def get_intermediate_details(paths: AppPaths):
    pki = Pki(paths)
    intermediate_info = pki.show_issuer()
    return intermediate_info


@router.get("/pki/export", response_class=FileResponse)
def export_pki(paths: AppPaths, background_tasks: BackgroundTasks):
    pki = Pki(paths)
    zip_path = pki.export()
    background_tasks.add_task(cleanup_tmp_file, zip_path)
    return FileResponse(
        path=zip_path,
        filename=zip_path.name,
        media_type="application/zip",
    )


@router.post("/pki/import/archive")
async def import_pki(file: UploadFile, bt: BackgroundTasks, paths: AppPaths) -> bool:
    if file.content_type not in [
        "application/zip",
        "application/zip-compressed",
        "application/x-zip-compressed",
    ]:
        raise HTTPException(400, "il file deve essere un archivio zip")

    importer = Importer(paths)
    zip_path = await importer.replace_pki(file)
    bt.add_task(cleanup_tmp_file, zip_path)
    return True


@router.post("/pki/import/root")
async def import_root_ca(input: RootPackage, paths: AppPaths) -> bool:
    importer = Importer(paths)
    await importer.import_root(**input.model_dump(by_alias=True))
    return True

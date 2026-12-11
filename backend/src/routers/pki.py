from fastapi import APIRouter, BackgroundTasks, HTTPException, UploadFile, Request
from fastapi.responses import FileResponse, PlainTextResponse
from icecream import ic

from core import paths
from core.paths import AppPaths
from core.utils import cleanup_tmp_file
from models import CertificateInputModel, RootPackage, PkiDetails
from services.architect import Architect
from services.builder import IntermediateCABuilder, RootCABuilder
from services.importer import Importer
from services.pki import Pki
from services.scaffolder import Scaffolder
from services.inspector import scan_pki, clear_inspector_cache, root_ca_input_model

router = APIRouter()


@router.get("/pki/scan")
def scan(paths: AppPaths, request: Request) -> bool:
    clear_inspector_cache()
    scan_pki(paths, request)
    return True


@router.get("/pki/root/download", response_class=FileResponse)
def download_root_ca(
    paths: AppPaths, background_tasks: BackgroundTasks
) -> FileResponse:
    pki = Pki(paths)
    zip_path = pki.download_root()
    background_tasks.add_task(cleanup_tmp_file, zip_path)
    return FileResponse(
        path=zip_path,
        filename=zip_path.name,
        media_type="application/zip",
    )


@router.post("/pki/root/import")
async def import_root_ca(input: RootPackage, paths: AppPaths) -> bool:
    importer = Importer(paths)
    await importer.import_root(**input.model_dump(by_alias=True))
    root_model = await root_ca_input_model(paths)
    ic("creating root configuration")
    root_config = Architect(paths).root_config(root_model)
    ic("configurazione root create", root_config.exists())
    clear_inspector_cache()
    return True


@router.post("/pki/root")
def install_pki(paths: AppPaths, input: CertificateInputModel) -> dict:
    ic("Installing PKI root")
    Scaffolder(paths).cleanup().setup().db_files()
    Architect(paths).root_config(input)
    RootCABuilder(paths).build()
    clear_inspector_cache()
    return {"PKI": "recreated", "Root": "generated", "CA": input.common_name}


@router.post("/pki/intermediate")
def install_intermediate_ca(paths: AppPaths, input: CertificateInputModel):
    ic("Installing PKI intermediate", input)
    Architect(paths).intermediate_config(input)
    IntermediateCABuilder(paths).build()
    clear_inspector_cache()
    return {"PKI": "recreated", "Intermediate": "generated", "CA": input.common_name}


@router.get("/pki/intermediate")
async def get_intermediate_details(paths: AppPaths) -> PkiDetails:
    pki = Pki(paths)
    intermediate_info = await pki.show_issuer()
    return intermediate_info


@router.get("/pki/export", response_class=FileResponse)
def export_pki(paths: AppPaths, background_tasks: BackgroundTasks) -> FileResponse:
    pki = Pki(paths)
    zip_path = pki.export()
    background_tasks.add_task(cleanup_tmp_file, zip_path)
    return FileResponse(
        path=zip_path,
        filename=zip_path.name,
        media_type="application/zip",
    )


@router.post("/pki/import")
async def import_pki(file: UploadFile, bt: BackgroundTasks, paths: AppPaths) -> bool:
    if file.content_type not in [
        "application/zip",
        "application/zip-compressed",
        "application/x-zip-compressed",
    ]:
        raise HTTPException(400, "il file deve essere un archivio zip")

    importer = Importer(paths)
    zip_path = await importer.replace_pki(file)
    clear_inspector_cache()
    bt.add_task(cleanup_tmp_file, zip_path)
    return True


@router.delete("/pki/reset")
def reset_pki(paths: AppPaths) -> bool:
    ic("Resetting PKI")
    Scaffolder(paths).cleanup()
    clear_inspector_cache()
    return True

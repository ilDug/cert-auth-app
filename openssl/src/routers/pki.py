from fastapi import APIRouter
from icecream import ic

router = APIRouter()


@router.post("/pki/root")
def install_pki():
    ic("Installing PKI root")


@router.post("/pki/intermediate")
def install_intermediate_pki():
    ic("Installing PKI intermediate")

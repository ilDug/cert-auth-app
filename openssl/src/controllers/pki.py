from enum import IntEnum, auto
import asyncio

from icecream import ic
from models.certificate import CertificateDBRecord
from core.paths import PkiPaths
from typing import Literal
from datetime import datetime
from controllers.certificate import CertificateController


class CertificateType(IntEnum):
    STATUS = 0
    EXP_DATE = 1
    REVOCATION_DATE = 2
    SERIAL = 3
    FILENAME_UNKNOWN = 4
    DISTINGUISHED_NAME = 5


class Pki:
    def __init__(self, paths: PkiPaths):
        self.paths = paths

    async def list_certificates(self, type: Literal["SERVER", "CLIENT"] = "SERVER"):
        directory = self.paths.SERVERS if type == "SERVER" else self.paths.CLIENTS
        subjects = [x for x in directory.iterdir() if x.is_dir()]

        def get_certificate_details(subject_name: str):
            ctrl = CertificateController(common_name=subject_name, paths=self.paths)
            return ctrl.details()

        loop = asyncio.get_event_loop()
        certificates = await asyncio.gather(
            *[
                loop.run_in_executor(None, get_certificate_details, s.name)
                for s in subjects
            ]
        )
        return certificates

    def list_keys(self, type: Literal["SERVER", "CLIENT"] = "SERVER"):
        directory = self.paths.SERVERS if type == "SERVER" else self.paths.CLIENTS
        return [
            x.name
            for x in directory.iterdir()
            if (x.is_dir() and (x / f"{x.name}.key").exists())
        ]

    def export(self):
        raise NotImplementedError(
            "Exporting certificates and keys is not implemented yet."
        )

    def download_root(self):
        raise NotImplementedError(
            "Downloading root certificate is not implemented yet."
        )

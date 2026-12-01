import asyncio
from enum import IntEnum
from typing import Literal
from pathlib import Path
from controllers.handler import CertHandler
from core.paths import PkiPaths

class CertificateType(IntEnum):
    STATUS = 0
    EXP_DATE = 1
    REVOCATION_DATE = 2
    SERIAL = 3
    FILENAME_UNKNOWN = 4
    DISTINGUISHED_NAME = 5


class Pki:

    def __init__(self, path: PkiPaths, typ: Literal["SERVER", "CLIENT"]):
        self.path = path
        self.wd = path.SERVERS if typ == "SERVER" else path.CLIENTS

    async def list_certificates(self):
        subjects = [x.name for x in self.wd.iterdir() if x.is_dir()]

        def get_certificate_details(subject_name: str):
            ctrl = CertHandler(common_name=subject_name, wd=self.wd)
            return ctrl.get_certificate(with_pem_output=False)

        return await asyncio.gather(
            *(asyncio.to_thread(get_certificate_details, s) for s in subjects)
        )

    def list_keys(self):
        return [
            x.name
            for x in self.wd.iterdir()
            if (x.is_dir() and (x / f"{x.name}.key").exists())
        ]

    def delete_certificate(self, common_name: str):
        # remove files of the certificate and the associated directory
        CertHandler(common_name=common_name, wd=self.wd).delete()
        # update database to remove the record of the deleted certificate
        db = self.path.INTERMEDIATE_CA / "index.txt"
        if db.exists():
            with db.open("r") as f:
                lines = f.readlines()
            with db.open("w") as f:
                for line in lines:
                    if common_name not in line:
                        f.write(line)

    def export(self):
        raise NotImplementedError(
            "Exporting certificates and keys is not implemented yet."
        )

    def download_root(self):
        raise NotImplementedError(
            "Downloading root certificate is not implemented yet."
        )

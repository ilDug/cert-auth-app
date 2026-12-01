from enum import IntEnum, auto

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

    def list_certificates(self, type: Literal["SERVER", "CLIENT"] = "SERVER"):
        # with (self.paths.INTERMEDIATE_CA / "index.txt").open("r") as db:
        #     lines = [line.strip() for line in db.readlines()]
        #     items = [line.split("\t") for line in lines]
        #     records = [self._parse_db_record(item) for item in items]
        #     return records
        subjects = [x for x in self.paths.SERVERS.iterdir() if x.is_dir()]
        for s in subjects:
            cert = CertificateController(common_name=s.name, paths=self.paths)
            details = cert.details()
            ic(details.model_dump_json())

    # def _convert_date(self, raw: str):
    #     try:
    #         return datetime.strptime(raw, "%y%m%d%H%M%SZ")
    #     except (ValueError, TypeError):
    #         return None

    # def _extract_common_name(self, dn: str) -> str:
    #     items = dn.split("/")
    #     cn = list(filter(lambda x: x.startswith("CN="), items)).pop().replace("CN=", "")
    #     return cn

    # def _parse_db_record(self, item: list[str]) -> CertificateDBRecord:

    #     values = {
    #         "status": item[CertificateType.STATUS],
    #         "exp_date": self._convert_date(item[CertificateType.EXP_DATE]),
    #         "revocation_date": self._convert_date(
    #             item[CertificateType.REVOCATION_DATE]
    #         ),
    #         "serial": item[CertificateType.SERIAL],
    #         "distinguished_name": item[CertificateType.DISTINGUISHED_NAME],
    #         "common_name": self._extract_common_name(
    #             item[CertificateType.DISTINGUISHED_NAME]
    #         ),
    #     }
    #     return CertificateDBRecord(**values)

    def list_keys(self, type: Literal["SERVER", "CLIENT"] = "SERVER"):
        raise NotImplementedError("Listing client keys is not implemented yet.")

    def export(self):
        raise NotImplementedError(
            "Exporting certificates and keys is not implemented yet."
        )

    def download_root(self):
        raise NotImplementedError(
            "Downloading root certificate is not implemented yet."
        )

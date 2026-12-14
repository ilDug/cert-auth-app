import asyncio
import subprocess
import zipfile
from datetime import datetime
from enum import IntEnum
from pathlib import Path
from typing import Literal

import core.openssl as cmds
from core.paths import PkiPaths
from models import PkiDetails
from services.handler import CertHandler
from services.inspector import ca_details


class CertificateType(IntEnum):
    """Identifica i campi di una riga del database dei certificati."""

    STATUS = 0
    EXP_DATE = 1
    REVOCATION_DATE = 2
    SERIAL = 3
    FILENAME_UNKNOWN = 4
    DISTINGUISHED_NAME = 5


class Pki:
    """PKI controller performing operations on certificates.

    This controller allows listing, deleting, and exporting certificates,
    as well as downloading the root CA certificate, key, and password.

    Args:
        path (PkiPaths): The paths related to the PKI structure.
        typ (Literal["SERVER", "CLIENT"]): The type of certificates to manage.
    """

    def __init__(self, path: PkiPaths, typ: Literal["server", "client"] = "server"):
        """Seleziona la directory dei certificati server o client."""

        self.path = path
        self.wd = path.SERVERS if typ == "server" else path.CLIENTS

    async def list_certificates(self):
        """List all certificates in the PKI issues TYPE folder."""

        subjects = [x.name for x in self.wd.iterdir() if x.is_dir()]

        def get_certificate_details(subject_name: str):
            """Legge i dettagli del certificato per il soggetto indicato."""
            ctrl = CertHandler(common_name=subject_name, wd=self.wd)
            return ctrl.get_certificate(with_pem_output=False)

        return await asyncio.gather(
            *(asyncio.to_thread(get_certificate_details, s) for s in subjects)
        )

    def list_keys(self):
        """Elenca i nomi delle directory che contengono una chiave privata corrispondente."""
        return [
            x.name
            for x in self.wd.iterdir()
            if (x.is_dir() and (x / f"{x.name}.key").exists())
        ]

    def delete_certificate(self, common_name: str):
        """Delete a certificate and its associated files and folder."""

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
        """export the entire PKI folder as zip file"""

        zipname = f"pki-{datetime.now().strftime('%Y%d%m-%H%M%S')}.zip"
        zip_path = Path("/tmp/exports") / zipname
        zip_path.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(
            zip_path,
            "w",
            compresslevel=zipfile.ZIP_DEFLATED,
            compression=zipfile.ZIP_DEFLATED,
        ) as archive:
            for file_path in self.path.PKI.rglob("*"):
                archive.write(file_path, arcname=file_path.relative_to(self.path.PKI))
        return zip_path

    def download_root(self):
        """Download the root CA certificate, key, and password as a zip file."""

        zip_name = "root-ca.zip"
        zip_path = Path("/tmp") / zip_name

        with zipfile.ZipFile(zip_path, "w") as archive:
            for file in [
                self.path.ROOT_CRT,
                self.path.ROOT_KEY,
                self.path.ROOT_PASS,
            ]:
                archive.write(file, arcname=file.name)

        with zipfile.ZipFile(zip_path, mode="r") as archive:
            archive.printdir()

        return zip_path

    async def show_issuer(self) -> PkiDetails:
        """Show the issuer INTERMEDIATE CA certificate details."""

        def run_cert_show():
            crt = self.path.INTERMEDIATE_CRT
            cmd = cmds.parse_cmd(cmds.CRT_SHOW, {"crtpath": crt})
            return subprocess.run(
                cmd, capture_output=True, text=True, check=True
            ).stdout

        details_raw, info = await asyncio.gather(
            ca_details(self.path), asyncio.to_thread(run_cert_show)
        )

        details = PkiDetails(**details_raw)
        details.info = info

        return details

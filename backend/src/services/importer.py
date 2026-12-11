import asyncio
import subprocess
import zipfile
from pathlib import Path

import aiofiles
from fastapi import UploadFile
from icecream import ic

from core.paths import PkiPaths
from models import PKIImportingException, PKIRootImportException
from services.scaffolder import Scaffolder


class Importer(Scaffolder):
    """Service for importing certificates and related data."""

    def __init__(self, paths: PkiPaths):
        super().__init__(paths)

    async def import_root(self, crt: str, key: str, passphrase: str):
        """Import a root certificate along with its key and passphrase."""
        self.cleanup()
        self.setup()
        self.db_files()
        try:
            async with aiofiles.open(self.paths.ROOT_CRT, "w") as f:
                await f.write(crt)
            async with aiofiles.open(self.paths.ROOT_KEY, "w") as f:
                await f.write(key)
            async with aiofiles.open(self.paths.ROOT_PASS, "w") as f:
                await f.write(passphrase)
            # self.paths.ROOT_CRT.chmod(0o444)
            # self.paths.ROOT_KEY.chmod(0o400)
            # self.paths.ROOT_PASS.chmod(0o400)
        except Exception as e:
            print(f"Error importing root certificate: {e}")
            raise PKIRootImportException()

        try:
            ic("Verifying root certificate with provided key and passphrase")
            loop = asyncio.get_event_loop()
            cert_public_key = await loop.run_in_executor(
                None,
                lambda: subprocess.run(
                    [
                        "openssl",
                        "x509",
                        "-in",
                        str(self.paths.ROOT_CRT),
                        "-pubkey",
                        "-noout",
                    ],
                    check=True,
                    capture_output=True,
                ),
            )
            key_public_key = await loop.run_in_executor(
                None,
                lambda: subprocess.run(
                    [
                        "openssl",
                        "pkey",
                        "-in",
                        str(self.paths.ROOT_KEY),
                        "-passin",
                        f"file:{self.paths.ROOT_PASS}",
                        "-pubout",
                    ],
                    check=True,
                    capture_output=True,
                ),
            )
            if cert_public_key.stdout != key_public_key.stdout:
                ic("Root certificate and private key do not match")
                raise ValueError("Root certificate and private key do not match")
        except Exception:
            raise PKIRootImportException(
                detail="Certificate can not be verified with the provided key and passphrase"
            )

    async def replace_pki(self, pki_zip_file: UploadFile) -> Path:
        """Replace the existing PKI with the contents of the provided zip file."""
        tmp = Path("/tmp/imports") / pki_zip_file.filename
        tmp.parent.mkdir(parents=True, exist_ok=True)
        self.cleanup()
        try:
            async with aiofiles.open(tmp, "wb") as archive:
                # Read the zip file in chunks
                while content := await pki_zip_file.read(1024):
                    await archive.write(content)  # async write to file

            with zipfile.ZipFile(tmp, mode="r") as zip_ref:
                zip_ref.extractall(self.paths.PKI)

            # Set appropriate permissions for the imported files
            # self.paths.ROOT_CRT.chmod(0o444)
            # self.paths.ROOT_KEY.chmod(0o400)
            # self.paths.ROOT_PASS.chmod(0o400)
            return tmp
        except Exception as e:
            # Handle exceptions if needed, e.g., log the error
            print(f"Error replacing PKI: {e}")
            raise PKIImportingException()

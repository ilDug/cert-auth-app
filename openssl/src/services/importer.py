from fastapi import UploadFile
from pathlib import Path
from core.config import Settings
from core.paths import PkiPaths
from services.scaffolder import Scaffolder
import aiofiles
import zipfile
from models.pki_exceptions import PKIImportingException, PKIRootImportException

class Importer(Scaffolder):
    """Service for importing certificates and related data."""

    def __init__(self, cnf: Settings, paths: PkiPaths):
        super().__init__(cnf, paths)

    def import_root(self, crt: str, key: str, passphrase: str):
        """Import a root certificate along with its key and passphrase."""
        # Implementation for importing the root certificate goes here
        try:
            self.paths.ROOT_CRT.write_text(crt)
            self.paths.ROOT_KEY.write_text(key)
            self.paths.ROOT_PASS.write_text(passphrase)
            self.paths.ROOT_CRT.chmod(0o444)
            self.paths.ROOT_KEY.chmod(0o400)
            self.paths.ROOT_PASS.chmod(0o400)
        except Exception as e:
            print(f"Error importing root certificate: {e}")
            raise PKIRootImportException()

    async def replace_pki(self, pki_zip_file: UploadFile) -> bool:
        """Replace the existing PKI with the contents of the provided zip file."""
        tmp = Path("/tmp/imports") / pki_zip_file.filename
        tmp.parent.mkdir(parents=True, exist_ok=True)

        try:
            async with aiofiles.open(tmp, "wb") as archive:
                # Read the zip file in chunks
                while content := await pki_zip_file.read(1024):
                    await archive.write(content)  # async write to file

            with zipfile.ZipFile(tmp, mode="r") as zip_ref:
                zip_ref.extractall(self.paths.PKI)

            # Set appropriate permissions for the imported files
            self.paths.ROOT_CRT.chmod(0o444)
            self.paths.ROOT_KEY.chmod(0o400)
            self.paths.ROOT_PASS.chmod(0o400)
            return True
        except Exception as e:
            # Handle exceptions if needed, e.g., log the error
            print(f"Error replacing PKI: {e}")
            raise PKIImportingException()
        finally:
            # Optionally, clean up the temporary zip file
            if tmp.exists():
                tmp.unlink()

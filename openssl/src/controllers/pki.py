from core.paths import PkiPaths
from typing import Literal


class Pki:
    def __init__(self, paths: PkiPaths):
        self.paths = paths

    def list_certificates(self, type: Literal["SERVER", "CLIENT"] = "SERVER"):
        raise NotImplementedError("Listing server certificates is not implemented yet.")

    def list_keys(self, type: Literal["SERVER", "CLIENT"] = "SERVER"):
        raise NotImplementedError("Listing client keys is not implemented yet.")

    def export(self):
        raise NotImplementedError("Exporting certificates and keys is not implemented yet.")

    def download_root(self):
        raise NotImplementedError("Downloading root certificate is not implemented yet.")

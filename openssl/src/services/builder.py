import subprocess
from pathlib import Path

from icecream import ic

import core.openssl as cmds
from core.config import Settings
from core.paths import PkiPaths
from models.pki_exceptions import (
    PKIBuilderCSRException,
    PKIBuilderCertificateIssueException,
    PKIBuilderGenerateKeyException,
    PKIBuilderPassphraseException,
    PKIIntermediateCrtNotVerifiedException,
)


class CABuilder:
    """Fornisce operazioni comuni per creare chiavi e passphrase delle CA."""

    def __init__(self, paths: PkiPaths):
        """Memorizza le impostazioni e i percorsi della PKI."""

        self.paths = paths

    def generate_private_key(
        self,
        destination: Path,
        passphrase: str,
        bits: int,
    ):
        """Genera una chiave privata RSA cifrata nel percorso indicato."""
        values = {
            "passphrase": passphrase,
            "bits": str(bits),
            "output": str(destination),
        }
        cmd = cmds.parse_cmd(cmds.KEY_GEN_PROTECTED, values)
        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            ic(e)
            raise PKIBuilderGenerateKeyException()
        destination.chmod(0o400)

    def set_passphrase(self, destination: Path, passphrase: str | None = None):
        """Salva la passphrase fornita o ne genera una casuale."""
        # se la passprhase è menod di 24 caratteri , raise un errore
        if passphrase is not None and len(passphrase) < 24:
            raise ValueError("Passphrase must be at least 24 characters long.")

        if passphrase is not None:
            destination.write_text(passphrase)

        else:
            try:
                cmd = cmds.PASSPHRASE.split(" ")
                result = subprocess.run(
                    cmd,
                    check=True,
                    capture_output=True,
                    text=True,
                    encoding="ascii",
                )
                phrase = (
                    result.stdout.strip()
                    .replace("/", "_")
                    .replace(".", "_")
                    .replace("+", "_")
                    .replace("=", "_")
                )
                destination.write_text(phrase)
            except subprocess.CalledProcessError as e:
                ic(e)
                raise PKIBuilderPassphraseException()

        destination.chmod(0o400)


####################################################################################
class RootCABuilder(CABuilder):
    """Crea la chiave e il certificato autofirmato della CA root."""

    def __init__(self, paths: PkiPaths):
        """Inizializza il builder con le impostazioni e i percorsi della PKI."""
        super().__init__(paths)

    def build(self):
        """Genera la passphrase, la chiave e il certificato della CA root."""
        self.set_passphrase()
        self.generate_private_key()
        self.issue_selfsigned_root_certificate()

    def set_passphrase(self, passphrase: str | None = None):
        """Salva o genera la passphrase della CA root."""
        super().set_passphrase(self.paths.ROOT_PASS, passphrase)

    def generate_private_key(self):
        """Genera la chiave privata cifrata della CA root."""
        super().generate_private_key(
            destination=self.paths.ROOT_KEY,
            passphrase=self.paths.ROOT_PASS.read_text(),
            bits=4096,
        )

    def issue_selfsigned_root_certificate(
        self,
        passphrasepath: Path | None = None,
        cakeypath: Path | None = None,
        cacrtpath: Path | None = None,
    ):
        """Emette il certificato root autofirmato usando i percorsi indicati o predefiniti."""
        if passphrasepath is None:
            passphrasepath = self.paths.ROOT_PASS
        if cakeypath is None:
            cakeypath = self.paths.ROOT_KEY
        if cacrtpath is None:
            cacrtpath = self.paths.ROOT_CRT

        values = {
            "configpath": self.paths.ROOT_CONF,
            "passphrasepath": passphrasepath,
            "cakeypath": cakeypath,
            "cacrtpath": cacrtpath,
        }
        try:
            cmd = cmds.parse_cmd(cmds.ROOT_CRT_GEN, values)
            subprocess.run(cmd, check=True)
            cacrtpath.chmod(0o444)
        except subprocess.CalledProcessError as e:
            ic(e)
            raise PKIBuilderCertificateIssueException()


####################################################################################
class IntermediateCABuilder(CABuilder):
    """Crea e verifica la CA intermedia firmata dalla CA root."""

    def __init__(self, paths: PkiPaths):
        """Inizializza il builder con le impostazioni e i percorsi della PKI."""
        super().__init__(paths)

    def build(self):
        """Genera la chiave intermedia, quindi genera e verifica richiesta e certificato."""
        self.set_passphrase()
        self.generate_private_key()
        self.issue_intermediate_csr()
        self.issue_intermediate_certificate()
        self.verify_intermediate_certificate()

    def set_passphrase(self, passphrase: str | None = None):
        """Salva o genera la passphrase della CA intermedia."""
        super().set_passphrase(self.paths.INTERMEDIATE_PASS, passphrase)

    def generate_private_key(self):
        """Genera la chiave privata cifrata della CA intermedia."""
        super().generate_private_key(
            destination=self.paths.INTERMEDIATE_KEY,
            passphrase=self.paths.INTERMEDIATE_PASS.read_text(),
            bits=3072,
        )

    def issue_intermediate_csr(self):
        """Genera e verifica la richiesta di certificato della CA intermedia."""
        ic("Issuing intermediate CSR")
        values = {
            "intermediateconfigpath": self.paths.INTERMEDIATE_CONF,
            "passphrasepath": self.paths.INTERMEDIATE_PASS,
            "intermediatekeypath": self.paths.INTERMEDIATE_KEY,
            "csrpath": self.paths.INTERMEDIATE_CSR,
        }
        try:
            # genera la richiesta di certificato intermedio (CSR)
            cmd = cmds.parse_cmd(cmds.INTERMEDIATE_CSR_GEN, values)
            subprocess.run(cmd, check=True)
            # verifica la richiesta di certificato intermedio (CSR)
            cmd = cmds.parse_cmd(
                cmds.INTERMEDIATE_CSR_VERIFY, {"csrpath": self.paths.INTERMEDIATE_CSR}
            )
            subprocess.run(cmd, check=True)

        except subprocess.CalledProcessError as e:
            ic(e)
            raise PKIBuilderCSRException()

    def issue_intermediate_certificate(self):
        """Firma la richiesta della CA intermedia con la CA root."""
        values = {
            "rootconfigpath": self.paths.ROOT_CONF,
            "csrpath": self.paths.INTERMEDIATE_CSR,
            "output": self.paths.INTERMEDIATE_CRT,
            "passphrasepath": self.paths.ROOT_PASS,
        }
        try:
            cmd = cmds.parse_cmd(cmds.ROOT_SIGN_INTERMEDIATE_CRT, values)
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            ic(e)
            raise PKIBuilderCertificateIssueException()

    def verify_intermediate_certificate(self):
        """Verifica il certificato intermedio rispetto al certificato root."""
        ic("Verifying intermediate certificate")
        values = {
            "crtpath": self.paths.INTERMEDIATE_CRT,
            "CAcrtpath": self.paths.ROOT_CRT,
        }
        try:
            cmd = cmds.parse_cmd(cmds.CRT_VERIFY, values)
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as e:
            ic(e)
            raise PKIIntermediateCrtNotVerifiedException()

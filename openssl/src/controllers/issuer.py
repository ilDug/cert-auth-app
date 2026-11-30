import subprocess
from pathlib import Path
from typing import Literal

import core.openssl as cmds
from controllers.architect import Architect
from core.config import Settings
from core.paths import PkiPaths
from models import LeafCertificateInputModel


class CertificateAuthority:
    def __init__(
        self,
        cnf: Settings,
        paths: PkiPaths,
        type: Literal["SERVER", "CLIENT"] = "SERVER",
    ):
        self.settings = cnf
        self.paths = paths
        self.type = type
        self.architect = Architect(cnf, paths)

    def issue_certificate(
        self, cnf: LeafCertificateInputModel, force: bool = False
    ) -> Path:
        """Issue a certificate based on the provided input model.

        Args:
            cnf (LeafCertificateInputModel): The input model containing certificate details.
            force (bool, optional): If True, overwrite existing certificate. Defaults to False.

        Returns:
            Path: The path to the issued certificate chain.
        """

        # Check if the certificate already exists
        if self.cn_exists(cnf.common_name) and not force:
            raise FileExistsError(f"Certificate for {cnf.common_name} already exists.")

        # 0 - Creazione della working directory per il certificato
        wd = self._mk_working_dir(cnf)
        # 1 - generare la configurazione a partire dal template
        cnf_path = self._compile_config(self.architect, cnf, wd)
        # 2 - generare extensioni per il certificato (alt_names, ecc.)
        ext_path = self._compile_extensions(self.architect, cnf, wd)
        # 3 - generare la chiave privata per il certificato (senza passphrase)
        key_path = self._generate_private_key(wd, cnf.common_name)
        # 4 - generare la richiesta di firma del certificato (CSR)
        csr_path = self._issue_csr(wd, cnf.common_name, cnf_path, key_path)
        # 5 - firmare la richiesta con l'autorità di certificazione appropriata ed emettere il certificato
        crt_path = self._sign_certificate(
            wd, cnf.common_name, csr_path, ext_path, cnf.days
        )
        # 6 - emettere il la chain del certificato assieme ai certificati intermedi
        chain_path = self._chain_certificate(wd, cnf.common_name, crt_path)
        return chain_path

    def cn_exists(self, cn: str) -> bool:
        """Check if a certificate with the given common name exists."""
        folder = self.paths.SERVERS if self.type == "SERVER" else self.paths.CLIENTS
        path = folder / cn
        return (path / f"{cn}.crt").exists()

    # def certificate_info(self, cn: str) -> dict[str, str] | None:
    #     """Read the certificate named after ``cn`` and return its metadata."""
    #     certificate_path = (
    #         (self.paths.SERVERS if self.type == "SERVER" else self.paths.CLIENTS)
    #         / cn
    #         / f"{cn}.crt"
    #     )
    #     if not certificate_path.is_file():
    #         return None

    #     result = subprocess.run(
    #         [
    #             "openssl",
    #             "x509",
    #             "-in",
    #             str(certificate_path),
    #             "-noout",
    #             "-subject",
    #             "-issuer",
    #             "-dates",
    #             "-serial",
    #             "-fingerprint",
    #             "-sha256",
    #             "-ext",
    #             "subjectAltName",
    #         ],
    #         check=True,
    #         capture_output=True,
    #         text=True,
    #     )

    #     info: dict[str, str] = {}
    #     reading_alt_names = False
    #     for line in result.stdout.splitlines():
    #         line = line.strip()
    #         if not line:
    #             continue
    #         if line.startswith("X509v3 Subject Alternative Name:"):
    #             reading_alt_names = True
    #             continue
    #         if reading_alt_names:
    #             info["subject_alt_name"] = line
    #             reading_alt_names = False
    #             continue
    #         key, separator, value = line.partition("=")
    #         if separator:
    #             info[key.strip().lower().replace(" ", "_")] = value.strip()
    #     return info

    def _mk_working_dir(self, model: LeafCertificateInputModel) -> Path:
        wd = (
            self.paths.SERVERS if self.type == "SERVER" else self.paths.CLIENTS
        ) / model.common_name

        wd.mkdir(parents=True, exist_ok=True)
        return wd

    def _compile_config(
        self, architect: Architect, model: LeafCertificateInputModel, wd: Path
    ) -> Path:
        return architect.leaf_config(model, output_dir=wd)

    def _compile_extensions(
        self, architect: Architect, model: LeafCertificateInputModel, wd: Path
    ) -> Path:
        if self.type == "SERVER":
            return architect.server_extensions(model, output_dir=wd)
        else:
            return architect.client_extensions(model, output_dir=wd)

    def _generate_private_key(self, wd: Path, name: str, bits: int = 2048) -> Path:
        key_path = wd / f"{name}.key"
        values = {"bits": bits, "output": key_path}
        cmd = cmds.parse_cmd(cmds.KEY_GEN, values)
        subprocess.run(cmd, check=True)
        return key_path

    def _issue_csr(self, wd: Path, name: str, cnf_path: Path, key_path: Path) -> Path:
        csr_path = wd / f"{name}.csr"
        values = {"configpath": cnf_path, "keypath": key_path, "csrpath": csr_path}

        cmd = cmds.parse_cmd(cmds.CSR_GEN, values)
        subprocess.run(cmd, check=True)

        cmd = cmds.parse_cmd(cmds.CSR_VERIFY, {"csrpath": csr_path})
        subprocess.run(cmd, check=True)
        return csr_path

    def _sign_certificate(
        self,
        wd: Path,
        name: str,
        csr_path: Path,
        ext_path: Path,
        days: int | None = None,
    ) -> Path:
        output_path: Path = wd / f"{name}.crt"
        values = {
            "csrpath": csr_path,
            "extpath": ext_path,
            "output": output_path,
            "intermediateconfigpath": self.paths.INTERMEDIATE_CONF,
            "intermediatepassphrasepath": self.paths.INTERMEDIATE_PASS,
        }

        # seleziona l'estensione corretta in base al tipo di certificato
        if self.type == "SERVER":
            values["extension"] = "server_cert"
        elif self.type == "CLIENT":
            values["extension"] = "client_cert"

        # general la lista dei comandi per la firma del certificato
        cmd = cmds.parse_cmd(cmds.CRT_SIGN, values)

        # aggiunge l'opzione -days se specificata
        if days is not None:
            cmd.append("-days")
            cmd.append(str(days))

        subprocess.run(cmd, check=True)
        return output_path

    def _chain_certificate(self, wd: Path, name: str, crt_path: Path) -> Path:
        chain_path = wd / f"{name}.fullchain.crt"
        with open(chain_path, "wb") as chain_file:
            with open(crt_path, "rb") as crt_file:
                chain_file.write(crt_file.read())
            with open(self.paths.INTERMEDIATE_CRT, "rb") as inter_file:
                chain_file.write(inter_file.read())
        return chain_path

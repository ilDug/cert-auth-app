from pathlib import Path
from string import Template

from core.paths import PkiPaths
from models import (
    CertificateInputModel,
    IntermediateCertificateInputModel,
    LeafCertificateInputModel,
    RootCertificateInputModel,
)


class Architect:
    """Genera i file di configurazione ed estensione OpenSSL dai template della PKI."""

    def __init__(self, paths: PkiPaths):
        """Memorizza le impostazioni e i percorsi della PKI."""

        self.paths = paths

    def root_config(self, values: CertificateInputModel) -> Path:
        """Genera la configurazione della CA root e ne restituisce il percorso."""

        model = RootCertificateInputModel(
            **values.model_dump(by_alias=True),
            rootCaDir=str(self.paths.ROOT_CA),
        )

        if not self.paths.CONFIG_ROOT_TEMPLATE.exists():
            raise FileNotFoundError(
                f"Template di configurazione root non trovato: {self.paths.CONFIG_ROOT_TEMPLATE}"
            )
        template = self.paths.CONFIG_ROOT_TEMPLATE.read_text(encoding="utf-8")
        config = Template(template).substitute(model.model_dump())
        config_path = self.paths.ROOT_CONF
        config_path.write_text(config, encoding="utf-8")
        return config_path

    def intermediate_config(self, values: CertificateInputModel) -> Path:
        """Genera la configurazione della CA intermedia e ne restituisce il percorso."""
        model = IntermediateCertificateInputModel(
            **values.model_dump(by_alias=True),
            intermediateCaDir=str(self.paths.INTERMEDIATE_CA),
        )

        if not self.paths.CONFIG_INTERMEDIATE_TEMPLATE.exists():
            raise FileNotFoundError(
                f"Template di configurazione intermedia non trovato: {self.paths.CONFIG_INTERMEDIATE_TEMPLATE}"
            )
        template = self.paths.CONFIG_INTERMEDIATE_TEMPLATE.read_text(encoding="utf-8")
        config = Template(template).substitute(model.model_dump())
        config_path = self.paths.INTERMEDIATE_CONF
        config_path.write_text(config, encoding="utf-8")
        return config_path

    def leaf_config(self, values: LeafCertificateInputModel, output_dir: Path) -> Path:
        """Genera nella directory indicata la configurazione di un certificato finale."""

        if not self.paths.CONFIG_LEAF_TEMPLATE.exists():
            raise FileNotFoundError(
                f"Template di configurazione leaf non trovato: {self.paths.CONFIG_LEAF_TEMPLATE}"
            )
        template = self.paths.CONFIG_LEAF_TEMPLATE.read_text(encoding="utf-8")
        config = Template(template).substitute(
            {
                "country": values.country,
                "state": values.state,
                "locality": values.locality,
                "organization": values.organization,
                "organizational_unit": values.organizational_unit,
                "common_name": values.common_name,
            }
        )
        config_path = output_dir / f"{values.common_name}.cnf"
        config_path.write_text(config, encoding="utf-8")
        return config_path

    def server_extensions(
        self, values: LeafCertificateInputModel, output_dir: Path
    ) -> Path:
        """Genera le estensioni server, inclusi i nomi alternativi DNS."""
        if not self.paths.EXT_SERVER_TEMPLATE.exists():
            raise FileNotFoundError(
                f"Template di estensioni server non trovato: {self.paths.EXT_SERVER_TEMPLATE}"
            )
        template = self.paths.EXT_SERVER_TEMPLATE.read_text(encoding="utf-8")
        san = ",".join(f"DNS:{name}" for name in values.alt_names)
        ext = Template(template).substitute({"san": san})
        ext_path = output_dir / f"{values.common_name}.ext"
        ext_path.write_text(ext, encoding="utf-8")
        return ext_path

    def client_extensions(
        self, values: LeafCertificateInputModel, output_dir: Path
    ) -> Path:
        """Genera le estensioni client, inclusi i nomi alternativi DNS."""
        if not self.paths.EXT_CLIENT_TEMPLATE.exists():
            raise FileNotFoundError(
                f"Template di estensioni client non trovato: {self.paths.EXT_CLIENT_TEMPLATE}"
            )
        template = self.paths.EXT_CLIENT_TEMPLATE.read_text(encoding="utf-8")
        san = ",".join(f"DNS:{name}" for name in values.alt_names)
        ext = Template(template).substitute({"san": san})
        ext_path = output_dir / f"{values.common_name}.ext"
        ext_path.write_text(ext, encoding="utf-8")
        return ext_path

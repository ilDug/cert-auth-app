from icecream import ic
from controllers.architect import Architect
from controllers.builder import IntermediateCABuilder, RootCABuilder
from controllers.scaffolder import Scaffolder
from core.config import get_settings
from core.paths import get_settings as get_paths
from models import (
    IntermediateCertificateInputModel,
    RootCertificateInputModel,
    LeafCertificateInputModel,
)
from controllers.issuer import CertificateAuthority
from controllers.pki import Pki

def main():
    pass
    settings = get_settings()
    paths = get_paths()

    cert_config = LeafCertificateInputModel(
        common_name="ek.com",
        country="IT",
        state="Lazio",
        locality="Rome",
        organization="EURO-K",
        organizational_unit="IT",
        days=20,
        wildcard=True,
    )
    ca = CertificateAuthority(settings, paths)
    ca.issue_certificate(cert_config)
    pki = Pki(paths)
    certificates = pki.list_certificates()
    ic(certificates)

    # install_pki(settings, paths)
    # build_root_ca(settings, paths)
    # build_intermediate_ca(settings, paths)


###############################################################################
def build_intermediate_ca(settings, paths):
    ca_architect = Architect(settings, paths)
    ca_architect.intermediate_config(
        values=IntermediateCertificateInputModel(
            intermediate_ca_dir=str(paths.INTERMEDIATE_CA),
            country="IT",
            state="Lombardy",
            locality="Milan",
            organization="DagTech",
            organizational_unit="IT",
            common_name="DagIntermediateCA",
        )
    )
    intermediate_ca = IntermediateCABuilder(settings, paths)
    intermediate_ca.build()


def build_root_ca(settings, paths):
    ca_architect = Architect(settings, paths)
    ca_architect.root_config(
        RootCertificateInputModel(
            root_ca_dir=str(paths.ROOT_CA),
            country="IT",
            state="Lombardy",
            locality="Milan",
            organization="DagTech",
            organizational_unit="IT",
            common_name="DagCA",
        )
    )

    root_ca = RootCABuilder(settings, paths)
    root_ca.build()


def install_pki(settings, paths):
    # Install the PKI infrastructure
    installer = Scaffolder(settings, paths)
    installer.cleanup()
    installer.setup()
    installer.db_files()


if __name__ == "__main__":
    main()

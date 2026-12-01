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
import asyncio

async def main():
    pass
    settings = get_settings()
    paths = get_paths()

    # install_pki(settings, paths)
    # build_root_ca(settings, paths)
    # build_intermediate_ca(settings, paths)

    cert1 = LeafCertificateInputModel(
        common_name="ek.com",
        country="IT",
        state="Lazio",
        locality="Rome",
        organization="EURO-K",
        organizational_unit="IT",
        days=20,
        wildcard=True,
    )
    cert2 = LeafCertificateInputModel(
        common_name="dag.com",
        country="IT",
        state="Lombardia",
        locality="Milano",
        organization="DagTeccccc",
        organizational_unit="IT",
        wildcard=False,
    )
    cert3 = LeafCertificateInputModel(
        common_name="example.com",
        country="IT",
        state="Emilia-Romagna",
        locality="Bologna",
        organization="ExampleOrg",
        organizational_unit="IT",
        wildcard=True,
        days=90,
        alt_names=["www.example.com", "app.example.com"],
    )

    # ca = CertificateAuthority(settings, paths)

    # ca.issue_certificate(cert1)
    # ca.issue_certificate(cert2)
    # ca.issue_certificate(cert3)

    pki = Pki(paths)
    await pki.list_certificates()
    for k in pki.list_keys():
        ic(k)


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
    asyncio.run(main())

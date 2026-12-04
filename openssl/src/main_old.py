import asyncio

from icecream import ic

from core.config import get_settings
from core.paths import get_paths as get_paths
from models import (
    IntermediateCertificateInputModel,
    LeafCertificateInputModel,
    RootCertificateInputModel,
)
from services.architect import Architect
from services.builder import IntermediateCABuilder, RootCABuilder
from services.pki import Pki
from services.scaffolder import Scaffolder


async def main():
    settings = get_settings()
    paths = get_paths()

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

    # ca = CertificateAuthority(paths)

    # ca.issue_certificate(cert1)
    # ca.issue_certificate(cert2)
    # ca.issue_certificate(cert3)

    pki = Pki(paths, "SERVER")
    certs = await pki.list_certificates()
    ic(certs)


if __name__ == "__main__":
    asyncio.run(main())

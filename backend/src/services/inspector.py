import datetime
import subprocess
from functools import lru_cache
import aiofiles
from cryptography import x509
from fastapi import Request
from icecream import ic
from core.paths import PkiPaths
from models import pki_exceptions, CertificateInputModel, RootCertificateInputModel

def clear_inspector_cache():
    """Svuota la cache dei risultati della verifica della PKI."""
    scan_pki.cache_clear()


exclusions = [
    [
        # esclude tutti gli endpoints relativi alla root CA
        ("/api/pki/root", "POST"),
        # esclude tutti gli endpoints relativi all'importazione della root CA
        ("/api/pki/root/import", "POST"),
        # esclude tutti gli endpoints relativi all'importazione della PKI
        ("/api/pki/import", "POST"),
        # esclude tutti gli endpoints relativi al reset della PKI
        ("/api/pki/reset", "DELETE"),
    ],
    [
        # esclude tutti gli endpoints relativi all'intermediate CA
        ("/api/pki/intermediate", "POST"),
    ],
]


@lru_cache
def scan_pki(paths: PkiPaths, request: Request) -> None:
    ic("INSPECTOR: Scanning PKI")

    """Verifica struttura, scadenze e catena di fiducia delle CA root e intermedia."""
    url = request.url.path
    method = request.method
    ####################################
    for url, method in exclusions[0]:
        if url == request.url.path and method == request.method:
            return
    ####################################
    # Check if the root CA  folder exists
    if not paths.ROOT_CA.exists():
        raise pki_exceptions.PKIRootNotFoundException()

    # Check if the root CA certificate  exists
    if not paths.ROOT_CRT.exists():
        raise pki_exceptions.PKIRootCrtNotFoundException()

    # Check if the root CA certificate is valid and not expired
    with open(paths.ROOT_CRT, "rb") as f:
        root_cert = x509.load_pem_x509_certificate(f.read())
    now = datetime.datetime.now(datetime.UTC)
    if root_cert.not_valid_after_utc < now:
        raise pki_exceptions.PKIRootCrtExpiredException()

    ####################################
    for url, method in exclusions[1]:
        if url == request.url.path and method == request.method:
            return
    ####################################

    # Check if the intermediate CA folder exists
    if not paths.INTERMEDIATE_CA.exists():
        raise pki_exceptions.PKIIntermediateNotFoundException()

    # Check if the intermediate CA certificate exists
    if not paths.INTERMEDIATE_CRT.exists():
        raise pki_exceptions.PKIIntermediateCrtNotFoundException()

    try:
        with open(paths.INTERMEDIATE_CRT, "rb") as f:
            cert = x509.load_pem_x509_certificate(f.read())
        if cert == root_cert:
            raise pki_exceptions.PKIIntermediateCrtNotVerifiedException(
                details="Intermediate certificate is the root certificate"
            )
        cert.verify_directly_issued_by(root_cert)

        constraints = cert.extensions.get_extension_for_class(
            x509.BasicConstraints
        ).value
        if not constraints.ca:
            raise pki_exceptions.PKIIntermediateCrtNotVerifiedException(
                details="Intermediate certificate is not a CA"
            )
        try:
            key_usage = cert.extensions.get_extension_for_class(x509.KeyUsage).value
        except x509.ExtensionNotFound:
            key_usage = None
        if key_usage is not None and not key_usage.key_cert_sign:
            raise pki_exceptions.PKIIntermediateCrtNotVerifiedException(
                details="Intermediate certificate cannot sign certificates"
            )

        root_constraints = root_cert.extensions.get_extension_for_class(
            x509.BasicConstraints
        ).value
        # OpenSSL treats the verified certificate as the target, not as a CA
        # below the root when applying the root's path length constraint.
        if root_constraints.path_length == 0 and cert.subject != cert.issuer:
            raise pki_exceptions.PKIIntermediateCrtNotVerifiedException(
                details="Root CA does not permit an intermediate CA"
            )
    except Exception as exc:
        raise pki_exceptions.PKIIntermediateCrtNotVerifiedException() from exc

    # Check if the intermediate CA certificate is expired
    if cert.not_valid_after_utc < now:
        raise pki_exceptions.PKIIntermediateCrtExpiredException()

    # Check if the intermediate CA certificate is revoked
    try:
        subprocess.run(
            [
                "openssl",
                "verify",
                "-check_ss_sig",
                "-trusted",
                str(paths.ROOT_CRT),
                str(paths.INTERMEDIATE_CRT),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as exc:
        raise pki_exceptions.PKIIntermediateCrtNotVerifiedException() from exc


async def ca_details(paths: PkiPaths) -> dict:
    try:
        async with aiofiles.open(paths.INTERMEDIATE_CRT, "rb") as f:
            intermediate_data = await f.read()
            intermediate_cert = x509.load_pem_x509_certificate(intermediate_data)
        async with aiofiles.open(paths.ROOT_CRT, "rb") as f:
            root_data = await f.read()
            root_cert = x509.load_pem_x509_certificate(root_data)
        # constraints = cert.extensions.get_extension_for_class(
        #     x509.BasicConstraints
        # ).value
        # key_usage = None
        # try:
        #     key_usage = cert.extensions.get_extension_for_class(x509.KeyUsage).value
        # except x509.ExtensionNotFound:
        #     pass
        return {
            "subject": intermediate_cert.subject.rfc4514_string(),
            "issuer": root_cert.subject.rfc4514_string(),
            "subject_exp": intermediate_cert.not_valid_after_utc,
            "root_exp": root_cert.not_valid_after_utc,
        }
    except Exception as exc:
        raise pki_exceptions.PKIIntermediateCrtNotVerifiedException() from exc


async def root_ca_input_model(paths: PkiPaths) -> CertificateInputModel:
    """Create a CertificateInputModel from the root existing CA certificate."""
    try:
        async with aiofiles.open(paths.ROOT_CRT, "rb") as f:
            root_data = await f.read()
            root_cert = x509.load_pem_x509_certificate(root_data)
        return CertificateInputModel(
            country=root_cert.subject.get_attributes_for_oid(x509.NameOID.COUNTRY_NAME)[
                0
            ].value,
            state=root_cert.subject.get_attributes_for_oid(
                x509.NameOID.STATE_OR_PROVINCE_NAME
            )[0].value,
            locality=root_cert.subject.get_attributes_for_oid(
                x509.NameOID.LOCALITY_NAME
            )[0].value,
            organization=root_cert.subject.get_attributes_for_oid(
                x509.NameOID.ORGANIZATION_NAME
            )[0].value,
            organizationalUnit=root_cert.subject.get_attributes_for_oid(
                x509.NameOID.ORGANIZATIONAL_UNIT_NAME
            )[0].value,
            commonName=root_cert.subject.get_attributes_for_oid(
                x509.NameOID.COMMON_NAME
            )[0].value,
        )
    except Exception as exc:
        ic("Error creating CertificateInputModel from root CA certificate", exc)
        raise pki_exceptions.PKIRootImportException()

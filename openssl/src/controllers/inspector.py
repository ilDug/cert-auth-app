from functools import lru_cache
from core.config import Settings
from core.paths import PkiPaths
import models.pki_exceptions as pki_exceptions
from cryptography import x509
from cryptography.exceptions import InvalidSignature, UnsupportedAlgorithm
import datetime
import subprocess



class Inspector:
    def __init__(self, cnf: Settings, paths: PkiPaths):
        self.cnf = cnf
        self.paths = paths

    def clear_cache(self):
        self.scan.cache_clear()

    @lru_cache()
    def scan(self):
        # Check if the root CA  folder exists
        if not self.paths.ROOT_CA.exists():
            raise pki_exceptions.PKIRootNotFoundException()

        # Check if the root CA certificate  exists
        if not self.paths.ROOT_CRT.exists():
            raise pki_exceptions.PKIRootCrtNotFoundException()

        # Check if the root CA certificate is valid and not expired
        with open(self.paths.ROOT_CRT, "rb") as f:
            root_cert = x509.load_pem_x509_certificate(f.read())
        now = datetime.datetime.now(datetime.timezone.utc)
        if root_cert.not_valid_after_utc < now:
            raise pki_exceptions.PKIRootCrtExpiredException()

        # Check if the intermediate CA folder exists
        if not self.paths.INTERMEDIATE_CA.exists():
            raise pki_exceptions.PKIIntermediateNotFoundException()

        # Check if the intermediate CA certificate exists
        if not self.paths.INTERMEDIATE_CRT.exists():
            raise pki_exceptions.PKIIntermediateCrtNotFoundException()

        try:
            with open(self.paths.INTERMEDIATE_CRT, "rb") as f:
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

        if cert.not_valid_after_utc < now:
            raise pki_exceptions.PKIIntermediateCrtExpiredException()

        try:
            subprocess.run(
                [
                    "openssl",
                    "verify",
                    "-check_ss_sig",
                    "-trusted",
                    str(self.paths.ROOT_CRT),
                    str(self.paths.INTERMEDIATE_CRT),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
        except subprocess.CalledProcessError as exc:
            raise pki_exceptions.PKIIntermediateCrtNotVerifiedException() from exc

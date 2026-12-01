from pydantic import (
    BaseModel,
    Field,
    computed_field,
    ConfigDict,
    field_validator,
    model_validator,
    ValidationInfo,
)
from typing import Annotated
from pydantic.alias_generators import to_camel
from datetime import datetime
from pathlib import Path
import core.openssl as cmds
import subprocess

class CertificateDBRecord(BaseModel):
    """Database record for a certificate. it captures the essential details of a certificate stored in the database `index.txt`"""

    status: str
    exp_date: datetime | None
    revocation_date: datetime | None
    serial: str
    distinguished_name: str
    common_name: str

    @computed_field
    def is_expired(self) -> bool:
        """Check if the certificate is expired based on the current date and the expiration date."""
        if self.exp_date is None:
            return False
        return datetime.now() > self.exp_date


class CertificateInfo(BaseModel):
    """Represents a certificate with its essential details."""

    common_name: str
    serial: int
    fingerprint: str
    exp_date: datetime | None
    subject: str
    alt_names: list[str] = []
    is_expired: bool = False

    model_config = ConfigDict(
        serialize_by_alias=False,
        validate_by_name=True,
        alias_generator=to_camel,
    )

    def camel_dump(self) -> dict:
        return self.model_dump(by_alias=True)


# def get_cert_PEM(v: str | None, info: ValidationInfo) -> str | None:
#     if v is None:
#         print(info)
#         return f"--- BEGIN CERTIFICATE ---\n{v}\n--- END CERTIFICATE ---"


class Certificate(CertificateInfo):
    """Represents a certificate including PEM-encoded full chain,  keys and full detail representation."""

    path: Annotated[
        Path, Field(description="Path to the certificate folder", exclude=True)
    ]

    crt_PEM: Annotated[str | None, Field(description="PEM-encoded certificate")] = None

    fullchain_PEM: Annotated[
        str | None, Field(description="PEM-encoded full certificate chain")
    ] = None

    key_PEM: Annotated[str | None, Field(description="PEM-encoded private key")] = None

    pub_PEM: Annotated[str | None, Field(description="PEM-encoded public key")] = None

    crt: Annotated[
        str | None,
        Field(
            description="full detail representation of the certificate as OpenSSL formatted output"
        ),
    ] = None
    key: Annotated[
        str | None,
        Field(
            description="full detail representation of the private key as OpenSSL formatted output"
        ),
    ] = None

    @model_validator(mode="after")
    def compile_openssl_values(self):
        if self.crt_PEM is None:
            self.crt_PEM = (self.path / f"{self.common_name}.crt").read_text()
        if self.fullchain_PEM is None:
            self.fullchain_PEM = (
                self.path / f"{self.common_name}.fullchain.crt"
            ).read_text()
        if self.key_PEM is None:
            self.key_PEM = (self.path / f"{self.common_name}.key").read_text()

        if self.crt is None:
            cmd = cmds.parse_cmd(
                cmds.CRT_SHOW, {"crtpath": str(self.path / f"{self.common_name}.crt")}
            )
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.crt = result.stdout if result.returncode == 0 else None
        if self.key is None:
            cmd = cmds.parse_cmd(
                cmds.KEY_SHOW, {"keypath": str(self.path / f"{self.common_name}.key")}
            )
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.key = result.stdout if result.returncode == 0 else None
        if self.pub_PEM is None:
            cmd = cmds.parse_cmd(
                cmds.PUBLICKEY_FROM_CRT_SHOW,
                {"crtpath": str(self.path / f"{self.common_name}.crt")},
            )
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.pub_PEM = result.stdout if result.returncode == 0 else None
        return self

from pydantic import BaseModel, computed_field, ConfigDict
from pydantic.alias_generators import to_camel
from datetime import datetime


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


class Certificate(BaseModel):
    """Represents a certificate with its essential details."""

    common_name: str
    serial: int
    fingerprint: str
    exp_date: datetime | None
    subject: str
    alt_names: list[str] = []
    is_expired: bool = False

    model_config = ConfigDict(
        serialize_by_alias=True,
        validate_by_name=True,
        alias_generator=to_camel,
    )

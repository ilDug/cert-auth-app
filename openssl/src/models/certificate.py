from pydantic import BaseModel
from datetime import datetime

class CertificateDBRecord(BaseModel):
    status: str
    exp_date: datetime | None
    revocation_date: datetime | None
    serial: str
    distinguished_name: str


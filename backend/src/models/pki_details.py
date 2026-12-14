from datetime import datetime

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class PkiDetails(BaseModel):
    subject: str
    issuer: str
    subject_exp: datetime
    root_exp: datetime
    info: str | None = None

    model_config = ConfigDict(
        alias_generator=to_camel, validate_by_name=True, serialize_by_alias=True
    )

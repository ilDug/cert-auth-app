from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


class RootPackage(BaseModel):
    model_config = ConfigDict(validate_by_name=True, serialize_by_alias=True)

    crt: Annotated[str, Field(..., description="Certificate file")]
    key: Annotated[str, Field(..., description="Key file")]
    pph: Annotated[
        str,
        Field(
            ...,
            description="Passphrase",
            min_length=24,
            alias="passphrase",
        ),
    ]

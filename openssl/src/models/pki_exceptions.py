from fastapi import HTTPException


class PKIException(HTTPException):
    def __init__(self, *, detail: str = "PKI error"):
        super().__init__(status_code=503, detail=detail)


class PKIRootNotFoundException(PKIException):
    def __init__(self, *, detail: str = "PKI root not found"):
        super().__init__(detail=detail)


class PKIIntermediateNotFoundException(PKIException):
    def __init__(self, *, detail: str = "PKI intermediate not found"):
        super().__init__(detail=detail)


class PKIRootCrtNotFoundException(PKIException):
    def __init__(self, *, detail: str = "PKI root certificate not found"):
        super().__init__(detail=detail)


class PKIIntermediateCrtNotFoundException(PKIException):
    def __init__(self, *, detail: str = "PKI intermediate certificate not found"):
        super().__init__(detail=detail)


class PKIRootCrtExpiredException(PKIException):
    def __init__(self, *, detail: str = "PKI root certificate expired"):
        super().__init__(detail=detail)


class PKIIntermediateCrtExpiredException(PKIException):
    def __init__(self, *, detail: str = "PKI intermediate certificate expired"):
        super().__init__(detail=detail)

class PKIIntermediateCrtNotVerifiedException(PKIException):
    def __init__(self, *, detail: str = "PKI intermediate certificate not verified"):
        super().__init__(detail=detail)
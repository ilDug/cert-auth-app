from fastapi import HTTPException


class PKIException(HTTPException):
    def __init__(self, *, detail: str = "PKI error"):
        super().__init__(status_code=503, detail=detail)
        self.headers: dict[str, str] = {
            "X-PKI-Error": detail,
            "X-PKI-Error-Code": "1000",
        }


class PKIRootNotFoundException(PKIException):
    def __init__(self, *, detail: str = "PKI root not found"):
        super().__init__(detail=detail)
        self.headers["X-PKI-Error-Code"] = "1001"


class PKIIntermediateNotFoundException(PKIException):
    def __init__(self, *, detail: str = "PKI intermediate not found"):
        super().__init__(detail=detail)
        self.headers["X-PKI-Error-Code"] = "1002"


class PKIRootCrtNotFoundException(PKIException):
    def __init__(self, *, detail: str = "PKI root certificate not found"):
        super().__init__(detail=detail)
        self.headers["X-PKI-Error-Code"] = "1003"


class PKIIntermediateCrtNotFoundException(PKIException):
    def __init__(self, *, detail: str = "PKI intermediate certificate not found"):
        super().__init__(detail=detail)
        self.headers["X-PKI-Error-Code"] = "1004"


class PKIRootCrtExpiredException(PKIException):
    def __init__(self, *, detail: str = "PKI root certificate expired"):
        super().__init__(detail=detail)
        self.headers["X-PKI-Error-Code"] = "1005"


class PKIIntermediateCrtExpiredException(PKIException):
    def __init__(self, *, detail: str = "PKI intermediate certificate expired"):
        super().__init__(detail=detail)
        self.headers["X-PKI-Error-Code"] = "1006"


class PKIIntermediateCrtNotVerifiedException(PKIException):
    def __init__(self, *, detail: str = "PKI intermediate certificate not verified"):
        super().__init__(detail=detail)
        self.headers["X-PKI-Error-Code"] = "1007"


class PKIImportingException(PKIException):
    def __init__(self, *, detail: str = "PKI errors during import"):
        super().__init__(detail=detail)
        self.headers["X-PKI-Error-Code"] = "1008"


class PKIRootImportException(PKIException):
    def __init__(self, *, detail: str = "PKI root import error"):
        super().__init__(detail=detail)
        self.headers["X-PKI-Error-Code"] = "1009"


class PKIBuilderGenerateKeyException(PKIException):
    def __init__(self, *, detail: str = "PKI builder generate key error"):
        super().__init__(detail=detail)
        self.headers["X-PKI-Error-Code"] = "1010"


class PKIBuilderPassphraseException(PKIException):
    def __init__(self, *, detail: str = "PKI builder passphrase error"):
        super().__init__(detail=detail)
        self.headers["X-PKI-Error-Code"] = "1011"


class PKIBuilderCertificateIssueException(PKIException):
    def __init__(self, *, detail: str = "PKI builder certificate issue error"):
        super().__init__(detail=detail)
        self.headers["X-PKI-Error-Code"] = "1012"


class PKIBuilderCSRException(PKIException):
    def __init__(self, *, detail: str = "PKI Builder CSR error"):
        super().__init__(detail=detail)
        self.headers["X-PKI-Error-Code"] = "1013"


class PKIHandlerException(PKIException):
    def __init__(
        self, *, detail: str = "PKI handler error - Unable to process certificate"
    ):
        super().__init__(detail=detail)
        self.headers["X-PKI-Error-Code"] = "1014"


class PKIIssuerKeyException(PKIException):
    def __init__(self, *, detail: str = "PKI issuer key error"):
        super().__init__(detail=detail)
        self.headers["X-PKI-Error-Code"] = "1015"


class PKIIssuerCSRException(PKIException):
    def __init__(self, *, detail: str = "PKI issuer CSR error"):
        super().__init__(detail=detail)
        self.headers["X-PKI-Error-Code"] = "1016"


class PKIIssuerSignException(PKIException):
    def __init__(self, *, detail: str = "PKI issuer sign error"):
        super().__init__(detail=detail)
        self.headers["X-PKI-Error-Code"] = "1017"


class PKIIssuerChainException(PKIException):
    def __init__(self, *, detail: str = "PKI issuer chain error"):
        super().__init__(detail=detail)
        self.headers["X-PKI-Error-Code"] = "1018"

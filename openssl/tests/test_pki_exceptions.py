import unittest

from models.pki_exceptions import PKIException, PKIRootNotFoundException


class PKIExceptionTests(unittest.TestCase):
    def test_base_exception_sets_headers(self):
        exc = PKIException(detail="custom error")

        self.assertEqual(exc.status_code, 503)
        self.assertEqual(exc.detail, "custom error")
        self.assertEqual(
            exc.headers, {"X-PKI-Error": "custom error", "X-PKI-Error-Code": "1000"}
        )

    def test_subclass_sets_code_without_sharing_headers(self):
        first = PKIRootNotFoundException(detail="missing root")
        second = PKIException()

        self.assertEqual(first.headers["X-PKI-Error"], "missing root")
        self.assertEqual(first.headers["X-PKI-Error-Code"], "1001")
        self.assertEqual(second.headers["X-PKI-Error-Code"], "1000")


if __name__ == "__main__":
    unittest.main()

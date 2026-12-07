import shutil
import subprocess
from datetime import datetime
from enum import IntEnum
from pathlib import Path

from fastapi import HTTPException

import core.openssl as cmds
from models import Certificate, CertificateInfo, PKIHandlerException


class ROWS(IntEnum):
    """Identifica le righe dell'output OpenSSL usate per leggere il certificato."""

    SERIAL = 0
    FINGERPRINT = 1
    NOTAFTER = 2
    SUBJECT = 3
    ALTNAME_HEADER = 4
    ALTNAME_LIST = 5


class CertHandler:
    """Legge ed elimina i file associati a un certificato identificato dal common name."""

    def __init__(self, common_name: str, wd: Path):
        """Inizializza i percorsi del certificato e verifica che i file necessari esistano."""
        self.common_name = common_name
        self.dir = wd / common_name
        self.crt_path = self.dir / f"{self.common_name}.crt"
        self.key_path = self.dir / f"{self.common_name}.key"
        self.chain_path = self.dir / f"{self.common_name}.fullchain.crt"

        if any(
            not x.exists()
            for x in [self.dir, self.crt_path, self.key_path, self.chain_path]
        ):
            raise HTTPException(
                status_code=404,
                detail=f"Certificate files for {self.common_name} not found.",
            )

    def get_certificate(
        self, with_pem_output: bool = False
    ) -> CertificateInfo | Certificate:
        """Restituisce i dettagli del certificato, eventualmente includendo i dati PEM."""
        try:
            cmd = cmds.parse_cmd(cmds.CRT_DETAILS, {"crtpath": str(self.crt_path)})
            result = subprocess.run(cmd, check=True, capture_output=True, text=True)
            lines = result.stdout.splitlines()
            exp_date = self._parse_notafter(lines[ROWS.NOTAFTER])
            info = CertificateInfo(
                common_name=self.common_name,
                serial=self._parse_serial(lines[ROWS.SERIAL]),
                fingerprint=self._parse_fingerprint(lines[ROWS.FINGERPRINT]),
                exp_date=exp_date,
                is_expired=self._is_expired(exp_date),
                subject=self._parse_subject(lines[ROWS.SUBJECT]),
                alt_names=self._parse_altnames(lines[ROWS.ALTNAME_LIST]),
            )
            return (
                info
                if not with_pem_output
                else Certificate(**info.model_dump(), path=self.dir)
            )
        except subprocess.CalledProcessError:
            raise PKIHandlerException()
        except ValueError:
            raise

    def _parse_serial(self, line: str) -> int:
        """Estrae il numero seriale dalla riga OpenSSL."""
        return int(line.strip().split("=").pop())

    def _parse_fingerprint(self, line: str) -> str:
        """Estrae l'impronta dalla riga OpenSSL."""
        return line.strip().split("=").pop()

    def _parse_notafter(self, line: str) -> datetime:
        """Converte la data di scadenza OpenSSL in un datetime."""
        date_str = line.strip().split("=").pop()
        for date_format in ("%Y-%m-%d %H:%M:%SZ", "%b %d %H:%M:%S %Y GMT"):
            try:
                return datetime.strptime(date_str, date_format)
            except ValueError:
                pass
        raise ValueError(f"Unsupported certificate expiration date: {date_str}")

    def _parse_subject(self, line: str) -> str:
        """Estrae il soggetto dalla riga OpenSSL."""
        return line.strip().split("=").pop()

    def _parse_altnames(self, line: str) -> list[str]:
        """Estrae i nomi alternativi DNS dalla riga OpenSSL."""
        line = line.strip().replace("DNS:", "")
        return [item.strip() for item in line.split(",")]

    def _is_expired(self, exp_date: datetime) -> bool:
        """Indica se la data di scadenza precede l'ora corrente."""
        return datetime.now() > exp_date

    def delete(self) -> None:
        """Elimina la directory del certificato e tutto il suo contenuto."""
        try:
            # rimuove i files del certificato e la directory associata
            if self.dir.exists():
                shutil.rmtree(self.dir)
        except Exception as e:
            raise PKIHandlerException() from e

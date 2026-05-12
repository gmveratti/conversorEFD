import logging
from typing import Generator

from .models import SpedRecord

logger = logging.getLogger(__name__)


class SpedParser:
    """
    Parser para arquivos SPED (EFD Contribuições).
    Lê o arquivo TXT e gera objetos SpedRecord via generator.
    """

    def __init__(self, file_path: str, encoding: str = 'latin-1'):
        self.file_path = file_path
        self.encoding = encoding

    def parse(self) -> Generator[SpedRecord, None, None]:
        """
        Reads the SPED file line by line, yielding SpedRecord objects.
        Skips blank lines and lines that don't start with '|'.
        """
        with open(self.file_path, 'r', encoding=self.encoding) as f:
            for line_no, line in enumerate(f, 1):
                stripped = line.strip()
                if not stripped or not stripped.startswith('|'):
                    continue

                # Split line by pipe, preserving spaces in fields
                fields = stripped.split('|')

                # SPED lines start and end with |, so split results in:
                # ['', 'REG', 'FIELD1', ..., '']
                reg = fields[1] if len(fields) > 1 else ""

                if not reg:
                    logger.warning("Empty REG at line %d, skipping", line_no)
                    continue

                yield SpedRecord(
                    reg=reg,
                    fields=fields,
                    line_number=line_no
                )

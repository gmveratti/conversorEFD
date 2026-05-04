from typing import Generator, List
from .models import SpedRecord

class SpedParser:
    """
    Parser para arquivos SPED (EFD Contribuições).
    Lê o arquivo TXT e gera objetos SpedRecord.
    """
    def __init__(self, file_path: str, encoding: str = 'latin-1'):
        self.file_path = file_path
        self.encoding = encoding

    def parse(self) -> Generator[SpedRecord, None, None]:
        with open(self.file_path, 'r', encoding=self.encoding) as f:
            for line_no, line in enumerate(f, 1):
                if not line.strip() or not line.startswith('|'):
                    continue
                
                # Split line by pipe, stripping whitespace from each field
                fields = [field.strip() for field in line.split('|')]
                
                # SPED lines start and end with |, so split results in:
                # ['', 'REG', 'FIELD1', ..., '']
                # We normalize to keep indices predictable
                reg = fields[1] if len(fields) > 1 else ""
                
                yield SpedRecord(
                    reg=reg,
                    fields=fields,
                    line_number=line_no
                )

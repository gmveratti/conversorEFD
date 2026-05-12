import logging
from dataclasses import dataclass
from typing import List, Optional

logger = logging.getLogger(__name__)


@dataclass
class SpedRecord:
    reg: str
    fields: List[str]
    line_number: int
    parent: Optional['SpedRecord'] = None
    has_exported_children: bool = False

    def get_field(self, index: int) -> str:
        """
        Returns the field value at the given index.
        SPED lines split by '|' yield: ['', 'REG', 'FIELD1', ..., '']
        So index 1 = REG, index 2 = first field, etc.
        """
        try:
            return self.fields[index]
        except IndexError:
            logger.warning(
                "Field index %d out of range for %s (has %d fields)",
                index, self, len(self.fields)
            )
            return ""

    def __repr__(self) -> str:
        return f"Record({self.reg}, Line: {self.line_number})"
